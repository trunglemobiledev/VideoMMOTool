"""Kiểm thử đầu-cuối luồng "Truyện chữ → video" với AI giả lập và giọng đọc giả (không cần API key, không cần GPU).

Chạy từ thư mục gốc repo, bằng python của dự án:
    python -X utf8 .claude/skills/videommo-app-dev/scripts/e2e_story.py          # dựng, kiểm tra, rồi xóa dự án thử
    python -X utf8 .claude/skills/videommo-app-dev/scripts/e2e_story.py --keep   # giữ lại workspace/txt…-… để mở trong Studio

Kiểm tra: chia câu/thoại, phân cảnh, dàn nhân vật (người nói phải có mặt trong cảnh), cảnh HTML được chụp thành ảnh,
lồng tiếng (giả) chỉ cho lời kể, câu thoại hiện chữ vẫn nằm trên timeline, video thành phẩm đúng thời lượng,
bong bóng thoại hiện ra trong trình phát. Cần Chrome hoặc Edge (Playwright channel) và ffmpeg như khi chạy app.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
import app.server as srv  # noqa: E402
from app.core import Job, TaskCtx, jload  # noqa: E402

KEEP = "--keep" in sys.argv

STORY = """Ngày xưa, ở làng Đông có một bà cụ sống cùng đứa cháu tên Tèo. Mỗi tối, bà đều thắp nhang trên bàn thờ.

Một hôm, Tèo hỏi bà: "Bà ơi, sao tối nào bà cũng nhìn ra đồng vậy?"

Bà nội thở dài, xoa đầu cháu. "Con nhớ lời bà, đừng bao giờ ra đồng lúc trời tối nhé."

- Nhưng ngoài đó có gì đâu bà? - Tèo thắc mắc.

Đêm ấy, Tèo nghe tiếng ai gọi tên mình từ phía cánh đồng. Sương phủ trắng mặt ruộng.

Sáng hôm sau, cánh đồng vắng lặng lạ thường. Từ đó, cả làng không ai dám ra đồng ban đêm nữa."""


def svg(night: bool) -> str:
    sky = ("#0e1630", "#2a3a6a") if night else ("#8fc3ea", "#dff0fb")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient></defs>
<rect width="1920" height="1080" fill="url(#sky)"/>
<circle cx="1600" cy="180" r="70" fill="{'#f3ecc8' if night else '#ffe9a0'}"/>
<g class="mv-drift"><ellipse cx="500" cy="200" rx="220" ry="40" fill="#ffffff" opacity="0.35"/></g>
<path d="M0 640 Q480 560 960 630 T1920 610 V1080 H0 Z" fill="{'#2c3b2e' if night else '#7fb069'}"/>
<rect x="0" y="900" width="1920" height="180" fill="{'#3a3226' if night else '#a5c882'}"/>
<rect x="120" y="420" width="380" height="260" fill="#6b4a33"/>
<polygon points="100,430 310,300 520,430" fill="#4a3324"/>
<g class="mv-sway"><rect x="1700" y="520" width="26" height="200" fill="#5a3b24"/><circle cx="1713" cy="480" r="90" fill="#3f7d3a"/></g>
</svg>"""


class FakeLLM:
    """Trả lời đúng schema mà mỗi bước AI yêu cầu, đủ để chạy hết luồng."""
    model = "fake-llm"
    vision = False

    def __init__(self):
        self.usage = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0, "list_cost": 0.0, "allowance": 0.0}
        self.names: list[str] = []

    def chat(self, messages, effort="low", temperature=0.3, **extra):
        self.usage["calls"] += 1
        user = messages[-1]["content"]
        user = user if isinstance(user, str) else user[0]["text"]
        return {"content": "```svg\n" + svg("TIME OF DAY: night" in user) + "\n```"}

    def structured(self, messages, name, schema, description="", effort="low", temperature=0.3, check=None):
        self.usage["calls"] += 1
        self.names.append(name)
        user = messages[-1]["content"]
        user = user if isinstance(user, str) else json.dumps(user, ensure_ascii=False)
        if name == "submit_story_analysis":
            n = len(re.findall(r"^#\d+ ", user, re.M))
            o = {"logline": "Bà nội giữ cháu khỏi cánh đồng đêm.", "summary": "…", "genre": "ma", "tone": "u ám", "themes": [],
                 "narrator": {"gender": "male", "age": "middle-aged", "pitch": "low pitch", "speed": 0.95},
                 "characters": [{"name": "Bà nội", "role": "bà", "gender": "female", "age": "elderly", "look_en": "old woman, bun"},
                                {"name": "Tèo", "role": "cháu", "gender": "male", "age": "child", "look_en": "boy, yellow shirt"}],
                 "locations": [{"name": "Nhà bà nội", "look_en": "wooden house"}, {"name": "Cánh đồng", "look_en": "rice field"}],
                 "beats": [{"start": 0, "title": "Lời dặn", "function": "hook"}, {"start": n // 2, "title": "Tiếng gọi", "function": "climax"}],
                 "hook": "", "visual_style_en": "flat", "title_ideas": ["Tiếng gọi ngoài đồng"], "description": "Truyện hư cấu.",
                 "tags": ["truyện ma"], "suggestions": []}
        elif name == "submit_storyboard":
            rows = re.findall(r"^#(\d+) \[(THOẠI|kể)\] (.*)$", user, re.M)
            lines, shots = [], []
            for k, (i, kind, text) in enumerate(rows):
                sp = "narrator" if kind == "kể" else ("Tèo" if re.search(r"Bà ơi|có gì đâu bà", text) else "Bà nội")
                lines.append({"id": int(i), "speaker": sp})
                if k % 2 == 0:
                    night = bool(re.search(r"tối|Đêm|đêm|Sương", text))
                    shots.append({"start_id": int(i), "location": "Cánh đồng" if "đồng" in text else "Nhà bà nội",
                                  "time": "night" if night else "day", "characters": ["Bà nội", "Tèo"], "prompt_en": "scene"})
            o = {"lines": lines, "shots": shots}
        elif name == "submit_art_direction":
            o = {"cast": [{"id": "ba", "name": "Bà nội", "gender": "female", "age": "elderly", "hair": "bun", "top": "ao_ba_ba", "top_color": "#7d5a44"},
                          {"id": "teo", "name": "Tèo", "gender": "male", "age": "child", "hair": "spiky", "top": "tshirt", "top_color": "#f2c230"}],
                 "sets": [{"id": "nha", "name": "Nhà bà nội", "template": "room", "time": "night"},
                          {"id": "dong", "name": "Cánh đồng", "template": "field", "time": "night"}]}
        elif name == "submit_shot_direction":  # only grandma on screen: Tèo must be added where he talks
            ids = [int(x) for x in re.findall(r"SHOT (\d+) \(", user)]
            o = {"shots": [{"id": i, "set": "nha", "actors": [{"cast": "ba", "slot": "center_left"}], "camera": "medium", "fx": []} for i in ids]}
        else:
            raise ValueError(f"FakeLLM chưa biết bước {name}")
        if check:
            check(o)
        return o


class FakeVoice:
    def tts(self, text, duration=None, **kw):
        return np.zeros(int(24000 * max(1.0, len(text) / 16)), np.float32)


def main() -> None:
    fake = FakeLLM()
    srv.ai_client = lambda job, ctx=None, model=None: fake
    real_settings = srv.load_settings
    srv.load_settings = lambda: {**real_settings(), "llm_api_key": "test"}
    srv.vc.get_engine = lambda settings, log=print: FakeVoice()

    def run_now(jid, name, fn):  # tasks run in this thread instead of the background runner
        ctx = TaskCtx(jid, name)
        ctx.log = lambda m: print("  [log]", m)
        ctx.progress = lambda f, m=None: None
        fn(ctx)
        return {}

    srv._start = run_now
    t0 = time.time()
    jid = srv.create_text_job({"text": STORY, "voice_mode": "narration", "dialog_style": "bubble", "resolution": "720"})["id"]
    job = Job(jid)
    try:
        p = job.load()
        segs, shots, tl = p["segments"], p["shots"], p["timeline"]
        dialog = [g for g in segs if g["kind"] == "dialog"]
        print(f"\n{jid}: {len(segs)} câu ({len(dialog)} thoại), {len(shots)} cảnh, video {tl['total']:.1f}s, AI {fake.names}")
        assert p["stage"] == "rendered", p["stage"]
        assert dialog and all(g["mute"] for g in dialog), "thoại phải hiện chữ (mute) ở chế độ narration"
        assert all(g.get("tts") for g in segs if not g["mute"]), "lời kể phải được lồng tiếng"
        assert len(tl["segments"]) == len(segs), "câu chỉ hiện chữ vẫn phải nằm trên timeline"
        assert all(s.get("styled") and job.p(s["styled"]).exists() for s in shots), "mỗi cảnh phải có ảnh HTML"
        for s in shots:  # every speaker stands in the shots where they talk
            acts = {a["cast"] for a in p["hv"]["shots"][str(s["id"])]["actors"]}
            for g in dialog:
                if s["start"] <= g["start"] < s["end"]:
                    cid = {"Bà nội": "ba", "Tèo": "teo"}[g["speaker"]]
                    assert cid in acts, f"cảnh {s['id']}: thiếu {g['speaker']}"
        out = p["render"]["output"]
        assert job.p(out["file"]).exists() and abs(out["duration"] - tl["total"]) < 1.0, out

        # bubbles really show in the player
        from playwright.sync_api import sync_playwright

        from app.pipeline.hv_plan import build_plan
        from app.pipeline.hv_render import launch
        plan = build_plan(job.dir, jload(job.file), {**p["render"], "studio": True}, lambda rel: (job.dir / rel).resolve().as_uri())
        cue = next(c for c in plan["cues"] if c.get("dialog"))
        with sync_playwright() as pw:
            page = launch(pw).new_page(viewport={"width": 1280, "height": 720})
            page.goto((ROOT / "app" / "hv" / "render.html").as_uri())
            page.evaluate("([p,w,h]) => window.__load(p,w,h)", [plan, 1280, 720])
            for t in (cue["start"] + 0.02, (cue["start"] + cue["end"]) / 2):
                page.evaluate("t => HV.seek(t)", t)
            box = page.evaluate("() => { const r = document.querySelector('#hvbub').getBoundingClientRect(); return [r.width, r.height] }")
            assert box[0] > 50 and box[1] > 20, f"bong bóng không hiện: {box}"
        print(f"OK sau {time.time() - t0:.0f}s · video {out['file']} · bong bóng {box[0]:.0f}×{box[1]:.0f}px")
    finally:
        if KEEP:
            print("Giữ dự án thử:", job.dir)
        else:
            shutil.rmtree(job.dir, ignore_errors=True)


if __name__ == "__main__":
    main()
