"""Kiểm thử "Cảnh HTML · chỉ từ lời kể" trên một dự án video giả (không cần YouTube, API key hay GPU).

Chạy từ thư mục gốc repo:
    python -X utf8 .claude/skills/videommo-app-dev/scripts/e2e_fresh.py [--keep]

Kiểm tra:
- AI không nhận một khung hình, bảng màu hay mô tả ngoại hình nào của video gốc;
- video được chia thành cảnh mới, điểm cắt nằm giữa hai câu, mỗi cảnh có ảnh HTML mới;
- người nói có mặt trong cảnh của họ;
- vẽ lại vài cảnh không chia lại cảnh;
- chọn "Bố cục video gốc" thì trả lại cách chia cảnh gốc;
- lỗi giữa chừng thì không để lại dự án dở dang.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
import app.server as srv  # noqa: E402
from app.core import WORK, Job, TaskCtx  # noqa: E402

KEEP = "--keep" in sys.argv
SOURCE_MARKS = ("SOURCE-LOOK", "YELLOW-SHIRT", "ORIGINAL frame", "ORIGINAL LIGHT", "image_url")

LINES = [  # (start, end, speaker or None, text)
    (1.0, 5.2, None, "Ngày xưa, ở làng Đông có một bà cụ sống cùng đứa cháu tên Tèo."),
    (5.8, 9.6, None, "Mỗi tối, bà đều thắp nhang trên bàn thờ rồi ngồi nhìn ra đồng."),
    (10.1, 13.0, "Tèo", "Bà ơi, sao tối nào bà cũng nhìn ra đồng vậy?"),
    (13.6, 17.4, "Bà nội", "Con nhớ lời bà, đừng bao giờ ra đồng lúc trời tối nhé."),
    (18.0, 22.5, None, "Đêm ấy, Tèo nghe tiếng ai gọi tên mình từ phía cánh đồng."),
    (23.0, 27.0, None, "Sương phủ trắng mặt ruộng, ánh trăng lạnh lẽo."),
    (27.6, 31.0, "Tèo", "Ai đó? Ai gọi tôi vậy?"),
    (31.8, 36.0, None, "Sáng hôm sau, cánh đồng vắng lặng lạ thường."),
    (36.5, 41.0, None, "Từ đó, cả làng không ai dám ra đồng ban đêm nữa."),
]


def make_project() -> Job:
    jid = f"ytfake-{int(time.time())}"
    d = WORK / jid
    for sub in ("frames", "clean", "thumbs"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    shots = []
    cuts = [0.0, 7.0, 14.0, 21.0, 28.0, 35.0, 44.0]
    for i in range(len(cuts) - 1):
        img = np.full((720, 1280, 3), (40 * i, 60, 200), np.uint8)  # the "source" pictures: flat red-ish frames
        for sub in ("frames", "clean", "thumbs"):
            cv2.imwrite(str(d / sub / f"shot_{i:04d}.jpg"), img)
        shots.append({"id": i, "start": cuts[i], "end": cuts[i + 1], "group": i // 2, "frame": f"frames/shot_{i:04d}.jpg",
                      "clean": f"clean/shot_{i:04d}.jpg", "thumb": f"thumbs/shot_{i:04d}.jpg",
                      "ai_prompt": "SOURCE-LOOK red wooden house, boy in YELLOW-SHIRT", "look": {"light": "night"}})
    segs = [{"id": k, "start": a, "end": b, "text": t, "orig_text": t, **({"speaker": sp} if sp else {"speaker": "narrator"})}
            for k, (a, b, sp, t) in enumerate(LINES)]
    story = {"logline": "Bà giữ cháu khỏi cánh đồng đêm.", "summary": "…",
             "characters": [{"name": "Tèo", "role": "cháu", "gender": "male", "age": "child", "look_en": "boy in YELLOW-SHIRT"},
                            {"name": "Bà nội", "role": "bà", "gender": "female", "age": "elderly", "look_en": "SOURCE-LOOK grey bun"}],
             "locations": [{"name": "Nhà bà nội", "look_en": "SOURCE-LOOK red wooden house"}, {"name": "Cánh đồng", "look_en": "SOURCE-LOOK"}],
             "beats": [{"start": 0, "title": "Mở đầu"}], "visual_style_en": "SOURCE-LOOK flat red", "narrator": {"gender": "male"}}
    proj = {"id": jid, "url": "https://youtu.be/xxxxxxxxxxx", "stage": "analyzed", "created": time.time(),
            "meta": {"title": "Tiếng gọi", "duration": 44.0, "video_id": "xxxxxxxxxxx"}, "source": {},
            "segments": segs, "shots": shots, "ai": {"story": story}, "voice": {"language": "vi"}, "render": {}}
    (d / "project.json").write_text(json.dumps(proj, ensure_ascii=False), encoding="utf-8")
    return Job(jid)


SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080"><rect width="1920" height="1080" fill="#1d2b4a"/>
<circle cx="1500" cy="200" r="80" fill="#f1e9c6"/><g class="mv-drift"><ellipse cx="600" cy="220" rx="260" ry="40" fill="#fff" opacity=".3"/></g>
<path d="M0 640 Q960 560 1920 640 V1080 H0 Z" fill="#2f4a33"/><rect x="0" y="900" width="1920" height="180" fill="#3b3326"/>
<rect x="100" y="420" width="360" height="260" fill="#6b4a33"/><polygon points="80,430 280,300 480,430" fill="#4a3324"/></svg>"""


class FakeLLM:
    model = "fake-llm"
    vision = True  # pretends it could look at pictures: fresh mode must still send none

    def __init__(self):
        self.usage = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0, "list_cost": 0.0, "allowance": 0.0}
        self.sent: list[str] = []
        self.names: list[str] = []
        self.fail_chat = False

    def chat(self, messages, effort="low", temperature=0.3, **extra):
        self.usage["calls"] += 1
        self.sent.append(json.dumps(messages, ensure_ascii=False))
        if self.fail_chat:
            raise RuntimeError("giả lập lỗi")
        return {"content": "```svg\n" + SVG + "\n```"}

    def structured(self, messages, name, schema, description="", effort="low", temperature=0.3, check=None):
        self.usage["calls"] += 1
        self.names.append(name)
        self.sent.append(json.dumps(messages, ensure_ascii=False))
        user = messages[-1]["content"]
        user = user if isinstance(user, str) else " ".join(x.get("text", "") for x in user if isinstance(x, dict))
        if name == "submit_storyboard":
            rows = re.findall(r"^#(\d+) \[(THOẠI|kể)\] (.*)$", user, re.M)
            o = {"lines": [{"id": int(i), "speaker": "narrator" if k == "kể" else ("Tèo" if "?" in t else "Bà nội")} for i, k, t in rows],
                 "shots": [{"start_id": int(i), "location": "Cánh đồng" if "đồng" in t else "Nhà bà nội",
                            "time": "night" if re.search(r"tối|Đêm|Sương", t) else "day", "characters": ["Bà nội", "Tèo"],
                            "camera": "wide", "prompt_en": "an original scene"} for n, (i, k, t) in enumerate(rows) if n % 2 == 0]}
        elif name == "submit_art_direction":
            o = {"cast": [{"id": "ba", "name": "Bà nội", "gender": "female", "age": "elderly", "hair": "bun", "top": "ao_ba_ba", "top_color": "#2f6d8c"},
                          {"id": "teo", "name": "Tèo", "gender": "male", "age": "child", "hair": "spiky", "top": "tshirt", "top_color": "#3d9a5b"}],
                 "sets": [{"id": "nha", "name": "Nhà bà nội", "template": "room", "time": "day"},
                          {"id": "dong", "name": "Cánh đồng", "template": "field", "time": "night"}]}
        elif name == "submit_shot_direction":
            ids = [int(x) for x in re.findall(r"SHOT (\d+) \(", user)]
            o = {"shots": [{"id": i, "set": "nha", "actors": [], "camera": "medium", "fx": []} for i in ids]}
        else:
            raise ValueError(f"FakeLLM chưa biết bước {name}")
        if check:
            check(o)
        return o


def run(fn, *a):
    ctx = TaskCtx("test", "restyle")
    ctx.log = lambda m: print("  [log]", m)
    ctx.progress = lambda f, m=None: None
    return fn(*a[:1], ctx, *a[1:])


def main() -> None:
    fake = FakeLLM()
    srv.ai_client = lambda job, ctx=None, model=None: fake
    real = srv.load_settings
    srv.load_settings = lambda: {**real(), "llm_api_key": "test", "llm_vision": True}
    job = make_project()
    try:
        # 1. whole run, "from the narration only": a new cut
        run(srv.do_restyle, job, {"provider": "html", "html_source": "story", "style": "storybook"})
        p = job.load()
        shots = p["shots"]
        leaks = [m for m in SOURCE_MARKS if any(m in x for x in fake.sent)]
        print(f"\nCảnh mới: {len(shots)} (gốc 6) · AI {fake.names} · lộ hình gốc: {leaks or 'không'}")
        assert not leaks, f"AI đã nhận thông tin hình gốc: {leaks}"
        assert all(s.get("fresh") and s.get("html") for s in shots)
        assert all(s["frame"].startswith("styled/") and job.p(s["frame"]).exists() for s in shots), "ảnh cảnh mới"
        assert len(p["shots_src"]) == 6 and p["shots_src"][0]["frame"].startswith("frames/"), "phải giữ cách chia cảnh gốc"
        assert shots[0]["start"] == 0 and shots[-1]["end"] >= 44.0
        for a, b in zip(shots, shots[1:]):  # every cut falls in a pause between two sentences
            assert a["end"] == b["start"] and not any(g["start"] < b["start"] < g["end"] for g in p["segments"]), b
        teo = next(cid for cid, c in p["hv"]["cast"].items() if c.get("name") == "Tèo")
        for s in shots:
            if any(g.get("speaker") == "Tèo" and s["start"] <= g["start"] < s["end"] for g in p["segments"]):
                assert teo in {x["cast"] for x in p["hv"]["shots"][str(s["id"])]["actors"]}, f"cảnh {s['id']} thiếu Tèo"
        assert all("There is no reference picture" in x for x in fake.sent if "SETTING" in x)

        # 2. redraw two scenes: same cut, still nothing from the source
        n_before, fake.sent = len(shots), []
        run(srv.do_restyle, job, {"provider": "html", "html_source": "story", "shot_ids": [0, 1]})
        p = job.load()
        assert len(p["shots"]) == n_before and all(s.get("fresh") for s in p["shots"])
        assert not [m for m in SOURCE_MARKS if any(m in x for x in fake.sent)]

        # 3. a failure in the middle of a new cut leaves the source cut, not a half-made one
        real_cap = srv.__dict__.get("html_scene")
        from app.pipeline import html_scene
        cap = html_scene.capture_stills
        html_scene.capture_stills = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("Chrome giả lập lỗi"))
        try:
            run(srv.do_restyle, job, {"provider": "html", "html_source": "story", "recut": True})
            raise AssertionError("phải báo lỗi")
        except RuntimeError as e:
            assert "Chrome" in str(e), e
        finally:
            html_scene.capture_stills = cap
        p = job.load()
        assert len(p["shots"]) == 6 and not any(s.get("fresh") for s in p["shots"]) and "shots_src" not in p, "phải trả lại cảnh gốc"

        # 4. "follow the source layout" works on the source cut
        run(srv.do_restyle, job, {"provider": "html", "html_source": "story"})
        assert any(s.get("fresh") for s in job.load()["shots"])
        run(srv.do_restyle, job, {"provider": "html", "html_source": "frame", "vision": False})
        p = job.load()
        assert len(p["shots"]) == 6 and not any(s.get("fresh") for s in p["shots"]) and all(s.get("styled") for s in p["shots"])
        assert p["shots"][0]["frame"].startswith("frames/"), "khung gốc của cảnh gốc"
        print("OK: cảnh mới không dùng hình gốc · vẽ lại từng cảnh · lỗi thì trả lại cảnh gốc · quay lại bố cục gốc được")
    finally:
        if KEEP:
            print("Giữ dự án thử:", job.dir)
        else:
            shutil.rmtree(job.dir, ignore_errors=True)


if __name__ == "__main__":
    main()
