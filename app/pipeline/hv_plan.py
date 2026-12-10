"""HTML-video scene planning.

proj["hv"] = {
  cast:  {id: character spec}          (see app/hv/chars.js)
  sets:  {id: {name, template, params:{time, props}, svg?: "hv/sets/<id>.svg", use_svg}}
  shots: {"<shot id>": {set, actors:[{cast, slot, expr, action, pose, arms}], camera:{preset, focus}, fx:[]}}
  source: "ai" | "auto"
}
build_plan() turns that + the narration timeline into the JSON the browser player renders.
"""
from __future__ import annotations

import json
import re
import time
import unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from ..core import TaskCtx
from .voice import warp

# ---------------------------------------------------------------- vocab (mirrors app/hv/*.js)
TEMPLATES = ["room", "ward", "road", "village", "field", "river", "forest", "graveyard", "temple", "stage",
             "kitchen", "bedroom", "street", "sky", "plain", "image"]
PROPS = ["door", "window", "clock", "altar", "bench", "table", "lamp", "calendar", "portrait", "bed", "tv",
         "plant", "board", "chairs", "shelf"]
TIMES = ["day", "dawn", "dusk", "night", "storm"]
GENDERS = ["male", "female"]
AGES = ["child", "teen", "adult", "middle", "elderly"]
HAIRS = ["short", "spiky", "side", "bun", "long", "braid", "bob", "bald", "khan", "non", "topknot"]
TOPS = ["shirt", "ao_ba_ba", "ao_dai", "robe", "dress", "tshirt", "sweater", "plaid", "vest"]
EXTRAS = ["beard", "long_beard", "mustache", "glasses", "stubble", "wrinkles", "blush", "freckles", "scar", "earrings", "ghost"]
EXPRS = ["neutral", "happy", "sad", "angry", "scared", "surprised", "worried", "crying", "sleepy", "smirk"]
ACTIONS = ["idle", "nod", "tremble", "jump", "bow", "sway", "float", "walk_in_left", "walk_in_right", "walk_out_left", "walk_out_right"]
POSES = ["stand", "sit"]
ARMS = ["auto", "down", "hold", "face", "up", "point", "akimbo", "pray", "wave"]
CAMERAS = ["push_in", "pull_out", "pan_left", "pan_right", "wide", "medium", "close", "tilt_up", "static", "shake"]
FX = ["night", "lamp", "red", "cold", "sepia", "dark", "fog", "rain", "smoke", "dust", "flicker", "lightning", "rays", "glow", "vignette", "grain", "shake"]
SLOTS = {"far_left": (0.12, 0), "left": (0.22, 0), "center_left": (0.37, 0), "center": (0.5, 0), "center_right": (0.63, 0),
         "right": (0.78, 0), "far_right": (0.88, 0), "back_left": (0.3, 0.55), "back_center": (0.5, 0.55), "back_right": (0.7, 0.55)}
VOCAB = {"templates": TEMPLATES, "props": PROPS, "times": TIMES, "genders": GENDERS, "ages": AGES, "hairs": HAIRS,
         "tops": TOPS, "extras": EXTRAS, "exprs": EXPRS, "actions": ACTIONS, "poses": POSES, "arms": ARMS,
         "cameras": CAMERAS, "fx": FX, "slots": list(SLOTS)}

PALETTE = ["#9fb4c8", "#c98d8d", "#7d8fa6", "#b7c9d6", "#d9b26f", "#8fae8b", "#c4a7d6", "#e0c08a", "#a3b8a0",
           "#d68f6c", "#6f8fb0", "#b5a48a"]


def fold(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower().replace("đ", "d"))
    return re.sub(r"[̀-ͯ]", "", s)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", fold(s)).strip("_")[:24] or "x"


# ================================================================ automatic (no AI) planner
def low(s: str) -> str:
    return unicodedata.normalize("NFC", (s or "").lower())


def vtext(g: dict) -> str:
    """Narration in the source language: Vietnamese keyword rules keep working after translation."""
    return g.get("src_text") or g.get("text") or g.get("orig_text") or ""


# Vietnamese keyword rules – matched on lower-cased text WITH diacritics (folding merges chùa/chưa, sông/sống…)
KIN = [  # regex → spec
    (r"\bthầy (cúng|pháp|bùa|tư|đồ|bói)\b|\bông thầy\b", {"name": "Thầy", "gender": "male", "age": "elderly", "hair": "khan", "top": "robe", "top_color": "#25242c", "bottom_color": "#e8e2d0", "extras": ["mustache", "long_beard"], "hair_color": "#3a3530"}),
    (r"\bbà (nội|ngoại|cụ|lão)\b", {"name": "Bà", "gender": "female", "age": "elderly", "hair": "bun", "top": "ao_ba_ba", "top_color": "#7d8fa6", "bottom_color": "#2e2b2a"}),
    (r"\bông (nội|ngoại|cụ|lão)\b", {"name": "Ông", "gender": "male", "age": "elderly", "hair": "bald", "top": "ao_ba_ba", "top_color": "#a89c86", "bottom_color": "#3d3a35", "extras": ["mustache"]}),
    (r"\bmẹ\b|\bmá\b", {"name": "Mẹ", "gender": "female", "age": "adult", "hair": "long", "top": "ao_ba_ba", "top_color": "#c98d8d", "bottom_color": "#2f2a28"}),
    (r"\bcha\b|\bbố\b|\btía\b", {"name": "Cha", "gender": "male", "age": "middle", "hair": "short", "top": "shirt", "top_color": "#9fb4c8", "bottom_color": "#3b3f48", "extras": ["stubble"]}),
    (r"\bchú\b|\bcậu\b|\bdượng\b", {"name": "Chú", "gender": "male", "age": "middle", "hair": "side", "top": "plaid", "top_color": "#b7c9d6", "bottom_color": "#3b3f48"}),
    (r"\bdì\b|\bthím\b|\bmợ\b", {"name": "Dì", "gender": "female", "age": "adult", "hair": "bob", "top": "ao_ba_ba", "top_color": "#d9b26f", "bottom_color": "#2f2a28"}),
    (r"\bthằng bé\b|\bđứa (bé|trẻ|nhỏ)\b|\bcon bé\b|\bthằng nhỏ\b|\bcháu\b", {"name": "Đứa bé", "gender": "male", "age": "child", "hair": "spiky", "top": "tshirt", "top_color": "#f2c230", "bottom_color": "#4a6fa5"}),
    (r"\bcô gái\b|\bnàng\b", {"name": "Cô gái", "gender": "female", "age": "teen", "hair": "braid", "top": "ao_dai", "top_color": "#e7b9c2", "bottom_color": "#f4efe6"}),
    (r"\bhồn ma\b|\bvong hồn\b|\bcô hồn\b|\bbóng ma\b|\bcon ma\b", {"name": "Hồn ma", "gender": "female", "age": "adult", "hair": "long", "top": "dress", "top_color": "#e9eef2", "extras": ["ghost"]}),
]
SET_KEYS = [  # (regex, set id, template, params)
    (r"bàn thờ|bát hương|\bnhang\b|di ảnh|thờ cúng|gian nhà|nhà trên|bộ ván", "nha", "room", {"props": ["door", "window", "clock", "altar", "bench"]}),
    (r"con đường|đường làng|đường quê|trên đường|đi xa", "duong", "road", {"time": "dusk"}),
    (r"sân khấu|gánh hát|cải lương|hát bội|đình làng", "san_khau", "stage", {}),
    (r"\bchùa\b|\bmiếu\b|đền thờ", "chua", "temple", {}),
    (r"nghĩa địa|mồ mả|ngôi mộ|nấm mộ|bãi tha ma", "nghia_dia", "graveyard", {"time": "night"}),
    (r"\bbếp\b|nấu cơm|\bchái\b", "bep", "kitchen", {}),
    (r"ruộng|đồng lúa|cánh đồng", "ruong", "field", {}),
    (r"\bsông\b|bến đò|con đò|\bghe\b|xuồng", "song", "river", {}),
    (r"\brừng\b|\bnúi\b", "rung", "forest", {"time": "night"}),
    (r"bệnh viện|viện dưỡng lão|trạm xá|phòng khám", "vien", "ward", {}),
    (r"thành phố|thị xã|\bchợ\b|phố xá", "pho", "street", {}),
    (r"giường|\bmùng\b|phòng ngủ", "phong_ngu", "bedroom", {"time": "night"}),
    (r"\blàng\b|\bxóm\b|\bngõ\b", "lang", "village", {}),
]
SET_NAMES = {"nha": "Nhà (bàn thờ)", "duong": "Con đường", "san_khau": "Sân khấu", "chua": "Chùa / miếu", "nghia_dia": "Nghĩa địa",
             "bep": "Bếp", "ruong": "Ruộng", "song": "Bến sông", "rung": "Rừng", "vien": "Viện / phòng khám", "pho": "Phố",
             "phong_ngu": "Phòng ngủ", "lang": "Làng"}
EXPR_KEYS = [(r"khóc|nước mắt|nức nở", "crying"), (r"\bsợ|hoảng|\brun\b|rợn|kinh hãi|tái mặt", "scared"),
             (r"giận|\btức\b|quát|chửi", "angry"), (r"\bcười|\bvui\b|mừng", "happy"), (r"\bbuồn|xót|đau lòng", "sad"),
             (r"ngạc nhiên|sững sờ|bàng hoàng|giật mình", "surprised"), (r"\blo\b|bồn chồn|thấp thỏm", "worried"),
             (r"\bngủ|mệt|thiu thiu", "sleepy")]
FX_KEYS = [(r"\bđêm|\bkhuya\b|trời tối", "night"), (r"\bnhang\b|hương khói|\bkhói\b", "smoke"), (r"\bmưa\b", "rain"),
           (r"sương|mù mịt", "fog"), (r"\bma\b|\bquỷ\b|\bhồn\b|âm khí|lạnh gáy|rợn", "flicker"),
           (r"đèn dầu|ngọn đèn|thắp đèn", "lamp"), (r"ngày xưa|hồi đó|năm ấy|ký ức|nhớ lại|kiếp trước", "sepia"),
           (r"\bsấm\b|\bchớp\b", "lightning")]


def _guess_spec(name: str, role: str = "", gender: str = "", age: str = "", seed: int = 0) -> dict:
    blob = low(f"{name} {role} {gender} {age}")
    for rx, spec in KIN:
        if re.search(rx, low(f"{name} {role}")):
            return {**spec, "name": name}
    g = "female" if re.search(r"\b(female|woman|girl|grandmother|mother|wife|bà|cô|chị|mẹ|má|vợ|nàng|thị|dì|thím|nữ)\b", blob) else "male"
    if re.search(r"\b(child|kid|boy|toddler|bé|trẻ|cháu|[2-9] tuổi)\b", blob):
        a = "child"
    elif re.search(r"(elderly|\bold\b|grandmother|grandfather|già|\bcụ\b|\blão\b|[6-9]\d tuổi)", blob):
        a = "elderly"
    elif re.search(r"(teen|thiếu niên|1[3-9] tuổi)", blob):
        a = "teen"
    elif re.search(r"(middle|trung niên|[4-5]\d tuổi)", blob):
        a = "middle"
    else:
        a = "adult"
    spec = {"name": name, "gender": g, "age": a, "top_color": PALETTE[seed % len(PALETTE)]}
    if re.search(r"(shaman|monk|thầy|sư)", blob):
        spec.update(top="robe", top_color="#25242c", hair="khan" if a in ("elderly", "middle") else "bald")
    return spec


def _set_from_location(loc: dict) -> tuple[str, dict]:
    blob = low(f"{loc.get('name', '')} {loc.get('description', '')}")
    en = (loc.get("look_en") or "").lower()
    for rx, _sid, tpl, params in SET_KEYS:
        if re.search(rx, blob):
            return tpl, dict(params)
    for word, tpl in (("altar", "room"), ("house", "room"), ("road", "road"), ("stage", "stage"), ("temple", "temple"),
                      ("grave", "graveyard"), ("kitchen", "kitchen"), ("field", "field"), ("river", "river"),
                      ("forest", "forest"), ("hospital", "ward"), ("nursing", "ward"), ("street", "street"), ("village", "village")):
        if word in en:
            return tpl, ({"props": ["door", "window", "clock", "altar", "bench"]} if word == "altar" else {})
    return "room", {"props": ["door", "window", "clock", "table"]}


def auto_design(proj: dict) -> tuple[dict, dict]:
    """Cast + sets without AI: from the AI story analysis if present, else from kinship words in the transcript."""
    story = (proj.get("ai") or {}).get("story") or {}
    cast, sets = {}, {}
    if story.get("characters"):
        for i, c in enumerate(story["characters"][:12]):
            cid = slug(c.get("name", f"nv{i}"))
            spec = _guess_spec(c.get("name", ""), c.get("role", "") + " " + c.get("look_en", ""), c.get("gender", ""), c.get("age", ""), i)
            spec["keys"] = [low(c.get("name", ""))]
            cast[cid] = spec
    else:
        text = low(" ".join(vtext(s) for s in proj["segments"]))
        counts = []
        for i, (rx, spec) in enumerate(KIN):
            n = len(re.findall(rx, text))
            if n >= 3:
                counts.append((n, i, spec, rx))
        for n, i, spec, rx in sorted(counts, reverse=True)[:6]:
            cid = slug(spec["name"])
            cast[cid] = {**spec, "keys_rx": rx}
    if story.get("locations"):
        for loc in story["locations"][:10]:
            tpl, params = _set_from_location(loc)
            sets[slug(loc.get("name", tpl))] = {"name": loc.get("name", tpl), "template": tpl, "params": params,
                                                "keys": [low(loc.get("name", ""))]}
    for rx, sid, tpl, params in SET_KEYS:
        if not any(v["template"] == tpl for v in sets.values()):
            sets[sid] = {"name": SET_NAMES.get(sid, sid), "template": tpl, "params": dict(params), "keys_rx": rx}
    return cast, sets


def _cast_hits(cast: dict, text_f: str) -> list[str]:
    hits = []
    for cid, c in cast.items():
        if c.get("keys_rx") and re.search(c["keys_rx"], text_f):
            hits.append(cid)
        elif any(k and len(k) > 1 and re.search(r"\b" + re.escape(k) + r"\b", text_f) for k in c.get("keys", [])):
            hits.append(cid)
    return hits


def auto_direct(proj: dict, cast: dict, sets: dict) -> dict:
    shots = proj["shots"]
    segs = proj["segments"]
    cams = ["push_in", "pan_right", "wide", "pull_out", "pan_left", "medium"]
    out, prev_set, prev_actors = {}, None, []
    first_set = next(iter(sets))
    for i, s in enumerate(shots):
        over = [g for g in segs if g["end"] > s["start"] + 0.15 and g["start"] < s["end"] - 0.15]
        text = " ".join(vtext(g) for g in over)
        tf = low(text)
        set_id = None
        for sid, st in sets.items():
            if (st.get("keys_rx") and re.search(st["keys_rx"], tf)) or any(k and k in tf for k in st.get("keys", [])):
                set_id = sid
                break
        set_id = set_id or prev_set or first_set
        hits = _cast_hits(cast, tf)
        speakers = [fold(g.get("speaker") or "") for g in over if g.get("speaker") not in (None, "", "narrator", "mixed")]
        for cid, c in cast.items():
            if any(sp and (sp in fold(c.get("name", "")) or fold(c.get("name", "")) in sp) for sp in speakers) and cid not in hits:
                hits.insert(0, cid)
        if not hits and set_id == prev_set:
            hits = prev_actors[:2]
        hits = hits[:3]
        expr = next((e for rx, e in EXPR_KEYS if re.search(rx, tf)), "neutral")
        slots = {1: ["center"], 2: ["center_left", "right"], 3: ["left", "center", "right"]}.get(len(hits), [])
        actors = []
        for k, cid in enumerate(hits):
            a = {"cast": cid, "slot": slots[k], "expr": expr if k == 0 else "neutral", "action": "idle", "pose": "stand"}
            if i > 0 and cid not in prev_actors and k == len(hits) - 1 and len(hits) > 1:
                a["action"] = "walk_in_right"
            actors.append(a)
        fx = [f for rx, f in FX_KEYS if re.search(rx, tf)]
        if sets.get(set_id, {}).get("params", {}).get("time") == "night" and "night" not in fx:
            fx.append("night")
        if "altar" in sets.get(set_id, {}).get("params", {}).get("props", []) and "smoke" not in fx:
            fx.append("smoke")
        cam = cams[i % len(cams)]
        out[str(s["id"])] = {"set": set_id, "actors": actors, "camera": {"preset": cam, "focus": hits[0] if hits and cam == "medium" else None},
                             "fx": fx[:4]}
        prev_set, prev_actors = set_id, hits
    return out


# ================================================================ AI planner
CAST_SCHEMA = {
    "type": "object",
    "properties": {
        "cast": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "string"}, "name": {"type": "string"},
            "gender": {"type": "string", "enum": GENDERS}, "age": {"type": "string", "enum": AGES},
            "skin": {"type": "string"}, "hair": {"type": "string", "enum": HAIRS}, "hair_color": {"type": "string"},
            "top": {"type": "string", "enum": TOPS}, "top_color": {"type": "string"}, "bottom_color": {"type": "string"},
            "extras": {"type": "array", "items": {"type": "string", "enum": EXTRAS}}},
            "required": ["id", "name", "gender", "age", "hair", "top", "top_color"]}},
        "sets": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "string"}, "name": {"type": "string"}, "template": {"type": "string", "enum": TEMPLATES[:-1]},
            "time": {"type": "string", "enum": TIMES}, "props": {"type": "array", "items": {"type": "string", "enum": PROPS}},
            "wall": {"type": "string"}, "floor": {"type": "string"}, "look_en": {"type": "string"}},
            "required": ["id", "name", "template", "time"]}},
    },
    "required": ["cast", "sets"],
}
SHOT_SCHEMA = {
    "type": "object",
    "properties": {"shots": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "integer"}, "set": {"type": "string"},
        "actors": {"type": "array", "items": {"type": "object", "properties": {
            "cast": {"type": "string"}, "slot": {"type": "string", "enum": list(SLOTS)},
            "expr": {"type": "string", "enum": EXPRS}, "action": {"type": "string", "enum": ACTIONS},
            "pose": {"type": "string", "enum": POSES}, "arms": {"type": "string", "enum": ARMS}},
            "required": ["cast", "slot", "expr"]}},
        "camera": {"type": "string", "enum": CAMERAS}, "focus": {"type": "string"},
        "fx": {"type": "array", "items": {"type": "string", "enum": FX}}},
        "required": ["id", "set", "actors", "camera"]}}},
    "required": ["shots"],
}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def ai_design(llm, proj: dict, ctx: TaskCtx, fresh: bool = False) -> tuple[dict, dict]:
    story = (proj.get("ai") or {}).get("story") or {}
    chars = "\n".join(f"- {c['name']} ({c.get('role', '')}; {c.get('gender', '')}; {c.get('age', '')}): {c.get('look_en', '')}" for c in story.get("characters", []))
    locs = "\n".join(f"- {l['name']}: {l.get('description', '')} / {l.get('look_en', '')}" for l in story.get("locations", []))
    system = ("You are the art director of a flat 2D cartoon YouTube channel (Vietnamese folk/ghost stories). Scenes are "
              "drawn by code from a fixed library, so you must express every character and location with the given enums "
              "and hex colours. Use muted, natural colours; keep each character visually distinct (silhouette, hair, clothes "
              "colour). Vietnamese rural clothing: ao_ba_ba, ao_dai for women at ceremonies, robe + khan for elders/shamans.")
    user = f"""STORY: {story.get('logline', '')}
{story.get('summary', '')}

CHARACTERS:
{chars or '(none listed – infer from the story)'}

LOCATIONS:
{locs or '(none listed – infer)'}

Return:
- cast: one entry per character (id = short ascii slug, name = exact Vietnamese name as written above). Add 'ghost' to extras for spirits.
- sets: one entry per location. template from the enum (room = traditional house interior; ward = modern hospital/nursing room;
  stage = theatre stage; temple = pagoda/communal house). For room/ward/bedroom choose props (altar for ancestor altars, bench for the
  wooden plank bed 'bộ ván', lamp for oil lamp ...). time = time of day the location mostly appears in. wall/floor hex colours optional."""
    if fresh:
        user += ("\n\nThere is NO reference picture: design every character and place yourself from the story alone — your own "
                 "hair styles, clothes and colours, your own choice of template and props — so the result is an original look.")
    ctx.log("AI: thiết kế nhân vật và bối cảnh…")
    res = llm.structured([{"role": "system", "content": system}, {"role": "user", "content": user}],
                         "submit_art_direction", CAST_SCHEMA, "Cast and sets", effort="high", temperature=0.4,
                         check=lambda o: None if o.get("cast") is not None and o.get("sets") else (_ for _ in ()).throw(ValueError("thiếu sets")))
    cast, sets = {}, {}
    for c in res.get("cast", []):
        cid = slug(c.get("id") or c.get("name", ""))
        spec = {k: c.get(k) for k in ("name", "gender", "age", "skin", "hair", "hair_color", "top", "top_color", "bottom_color")}
        spec = {k: v for k, v in spec.items() if v and (not k.endswith("color") and k != "skin" or HEX.match(str(v)))}
        spec["extras"] = [x for x in c.get("extras") or [] if x in EXTRAS]
        spec["keys"] = [low(c.get("name", ""))]
        cast[cid] = spec
    for s in res.get("sets", []):
        sid = slug(s.get("id") or s.get("name", ""))
        tpl = s.get("template") if s.get("template") in TEMPLATES else "room"
        params = {"time": s.get("time") if s.get("time") in TIMES else "day"}
        props = [p for p in s.get("props") or [] if p in PROPS]
        if props:
            params["props"] = props
        for k in ("wall", "floor"):
            if HEX.match(str(s.get(k) or "")):
                params[k] = s[k]
        sets[sid] = {"name": s.get("name", sid), "template": tpl, "params": params, "look_en": s.get("look_en", ""),
                     "keys": [low(s.get("name", ""))]}
    if not sets:
        raise ValueError("AI không trả bối cảnh")
    return cast, sets


def ai_direct(llm, proj: dict, job_dir: Path, cast: dict, sets: dict, vision: bool, ctx: TaskCtx,
              progress=(0.3, 0.95), batch: int = 10) -> dict:
    from .llm import image_part
    shots, segs = proj["shots"], proj["segments"]
    cast_txt = "\n".join(f"- {cid}: {c.get('name')} ({c.get('gender')}, {c.get('age')})" for cid, c in cast.items())
    set_txt = "\n".join(f"- {sid}: {s['name']} [{s['template']}, {s['params'].get('time', '')}]" for sid, s in sets.items())
    system = ("You are the director of a flat 2D cartoon story video. For each shot choose which set it happens in, which "
              "characters are visible (max 4), where they stand (slot), their expression/action/pose, the camera move and "
              "a few effects. Follow the narration: the person speaking or being described should be on screen; keep "
              "continuity between consecutive shots; vary camera moves; use 'sepia' for flashbacks/memories, 'night' "
              "for night, 'smoke' near incense, 'red'/'flicker' only for frightening moments. focus = cast id the "
              "camera moves to (for medium/close/push_in). If the narration is general (no character), show the set "
              "alone or a fitting character.\n\nCAST (use these ids):\n" + cast_txt + "\n\nSETS (use these ids):\n" + set_txt)
    with_img = vision and llm.vision

    def text_for(s):
        over = [g for g in segs if g["end"] > s["start"] + 0.15 and g["start"] < s["end"] - 0.15]
        parts = []
        for g in over:
            sp = g.get("speaker")
            parts.append((f"[{sp}] " if sp and sp not in ("narrator",) else "") + vtext(g))
        return " ".join(parts) or "(no narration)"

    def run(b):
        content = [{"type": "text", "text": "Shots in order. Each has the narration heard during it" +
                    (" and the ORIGINAL frame (match its composition with our sets/cast, do not copy text/logos)" if with_img else "") + ":"}]
        first_of: dict = {}
        for s in b:
            g = s.get("group", ("s", s["id"]))
            line = f"\nSHOT {s['id']} ({s['end'] - s['start']:.1f}s): {text_for(s)}"
            if s.get("ai_prompt"):
                line += f"\n  seen: {s['ai_prompt'][:300]}"
            if with_img and g in first_of:
                line += f"\n  (same picture as SHOT {first_of[g]})"
            content.append({"type": "text", "text": line})
            if with_img and g not in first_of:
                first_of[g] = s["id"]
                content.append(image_part(job_dir / s["clean"], 320))
        ids = {s["id"] for s in b}

        def check(o):
            got = {int(x["id"]) for x in o.get("shots", []) if "id" in x}
            if len(got & ids) < len(ids) * 0.8:
                raise ValueError("thiếu shot")

        msgs = [{"role": "system", "content": system},
                {"role": "user", "content": content if with_img else "\n".join(p["text"] for p in content)}]
        return llm.structured(msgs, "submit_shot_direction", SHOT_SCHEMA, "Direction per shot", effort="low",
                              temperature=0.5, check=check)

    from .analysis import pack_batches
    batches = pack_batches(shots, with_img, max_img=8, max_shots=batch + 4, text_shots=batch + 6)
    raw, done = {}, 0
    with ThreadPoolExecutor(4) as ex:
        futs = [ex.submit(run, b) for b in batches]
        for f in as_completed(futs):
            ctx.check()
            for x in f.result().get("shots", []):
                try:
                    raw[int(x["id"])] = x
                except (KeyError, TypeError, ValueError):
                    pass
            done += 1
            a, z = progress
            ctx.progress(a + (z - a) * done / len(batches), f"AI dàn cảnh {done}/{len(batches)} lô")
    return clean_directions(raw, shots, cast, sets)


def clean_directions(raw: dict, shots: list[dict], cast: dict, sets: dict) -> dict:
    out, prev = {}, None
    first = next(iter(sets))
    for s in shots:
        x = raw.get(s["id"]) or {}
        sid = slug(x.get("set") or "")
        if sid not in sets:
            sid = prev["set"] if prev else first
        actors, used = [], set()
        for a in x.get("actors") or []:
            cid = slug(a.get("cast") or "")
            if cid not in cast:
                cid = next((k for k, c in cast.items() if fold(c.get("name", "")) == fold(a.get("cast") or "")), None)
            if not cid or cid in used:
                continue
            used.add(cid)
            actors.append({"cast": cid, "slot": a.get("slot") if a.get("slot") in SLOTS else "center",
                           "expr": a.get("expr") if a.get("expr") in EXPRS else "neutral",
                           "action": a.get("action") if a.get("action") in ACTIONS else "idle",
                           "pose": a.get("pose") if a.get("pose") in POSES else "stand",
                           "arms": a.get("arms") if a.get("arms") in ARMS and a.get("arms") != "auto" else None})
        actors = actors[:4]
        taken = [a["slot"] for a in actors]
        if len(set(taken)) < len(taken):  # same slot twice → spread
            spread = {2: ["center_left", "right"], 3: ["left", "center", "right"], 4: ["far_left", "center_left", "center_right", "far_right"]}[len(actors)]
            for a, sl in zip(actors, spread):
                a["slot"] = sl
        focus = slug(x.get("focus") or "")
        d = {"set": sid, "actors": actors,
             "camera": {"preset": x.get("camera") if x.get("camera") in CAMERAS else "push_in", "focus": focus if focus in used else None},
             "fx": [f for f in x.get("fx") or [] if f in FX][:4]}
        out[str(s["id"])] = d
        prev = d
    return out


SVG_BAD = re.compile(r"<\s*(script|foreignObject|iframe|image|use|a|feImage)\b|\son\w+\s*=|javascript:|@import"
                     r"|href\s*=\s*['\"](?!#)|url\(\s*(?!['\"]?#)", re.I)


def ai_set_svg(llm, set_def: dict) -> str:
    """Ask the model to *code* a background as SVG; validated and sanitised."""
    tpl = set_def["template"]
    prompt = f"""Write ONE complete SVG background (viewBox="0 0 1920 1080", width 1920, height 1080) in flat 2D cartoon style
for this location of a Vietnamese folk story video: {set_def.get('name')} — {set_def.get('look_en') or tpl}. Time of day: {set_def['params'].get('time', 'day')}.
Rules: only basic shapes/paths/gradients; muted natural palette; simple geometric forms like a modern explainer cartoon;
NO people, NO text or letters, NO <image>, <script>, <use>, external references; keep the floor/ground between y=900 and y=1080
free of tall objects (characters stand there); keep it under 25 KB. Reply with the SVG only."""
    msg = llm.chat([{"role": "user", "content": prompt}], effort="low", temperature=0.6)
    txt = msg.get("content") or ""
    m = re.search(r"<svg\b.*?</svg>", txt, flags=re.S | re.I)
    if not m:
        raise ValueError("không có SVG trong câu trả lời")
    svg = m.group(0)
    if SVG_BAD.search(svg):
        raise ValueError("SVG chứa phần tử không an toàn")
    if len(svg) > 200_000:
        raise ValueError("SVG quá lớn")
    root = ET.fromstring(svg)  # raises if malformed
    if not root.tag.endswith("svg"):
        raise ValueError("không phải SVG")
    end = svg.index(">") + 1  # size attributes are normalised on the root tag only
    head = re.sub(r"""\s(width|height|preserveAspectRatio)\s*=\s*(["'])[^"']*\2""", "", svg[:end])
    if "viewBox" not in root.attrib:
        head = head.replace("<svg", '<svg viewBox="0 0 1920 1080"', 1)
    head = head.replace("<svg", '<svg width="1920" height="1080" preserveAspectRatio="xMidYMid slice"', 1)
    return head + svg[end:]


# ================================================================ player plan
def _timeline(proj: dict, job_dir: Path) -> tuple[dict, bool]:
    tl = proj.get("timeline")
    if tl and (job_dir / "voice" / "narration.wav").exists():
        return tl, True
    D = proj["meta"].get("duration") or proj["shots"][-1]["end"]
    return {"orig": [0, D], "new": [0, D], "segments": [{"id": s["id"], "start": s["start"], "end": s["end"]}
                                                       for s in proj["segments"] if (s.get("text") or "").strip()], "total": D}, False


STUDIO_CAM = {"in": "push_in", "out": "pull_out", "left": "pan_left", "right": "pan_right", "still": "static"}
ROTATE_CAM = ("push_in", "pan_right", "pull_out", "pan_left")  # same rotation as the image renderer (render.MOTIONS)


def _plan_set(job_dir: Path, d: dict) -> dict:
    svg_rel = d.get("svg")
    if d.get("use_svg") and svg_rel and (job_dir / svg_rel).exists():
        return {"svg": (job_dir / svg_rel).read_text(encoding="utf-8"), "floor": 990, "scale": 1.15}
    return {"template": d.get("template", "room"), "params": d.get("params") or {}}


def _plan_scene(job_dir: Path, s: dict, i: int, dirs: dict, cast: dict, sets_def: dict, sets: dict, url,
                studio: bool) -> dict:
    """One player scene for shot `s`; adds the sets it needs to `sets`.
    studio=True (export from the Studio): shots remade by the HTML provider play their coded scene,
    every other shot shows its picture (redrawn, uploaded or cleaned frame) like the image renderer,
    and the camera follows the motion chosen per shot in the Studio editor."""
    d = dirs.get(str(s["id"])) or {}
    set_id = d.get("set") if d.get("set") in sets_def else None
    as_image = d.get("set") == "image" or not set_id or (studio and not s.get("html"))
    if as_image:
        set_id = f"img{s['id']}"
        img = s.get("styled") or s.get("clean") or s.get("frame")
        sets[set_id] = {"image": url(img), "floor": 1000, "scale": 1.15}
    elif set_id not in sets:
        sets[set_id] = _plan_set(job_dir, sets_def[set_id])
    actors = []
    for ac in ([] if as_image and studio else d.get("actors") or []):
        if ac.get("cast") not in cast:
            continue
        x, depth = SLOTS.get(ac.get("slot") or "center", (0.5, 0))
        actors.append({"cast": ac["cast"], "x": ac.get("x", x), "depth": ac.get("depth", depth), "expr": ac.get("expr", "neutral"),
                       "action": ac.get("action", "idle"), "pose": ac.get("pose", "stand"), "arms": ac.get("arms"), "talk": []})
    camera = dict(d.get("camera") or {"preset": "push_in"})
    fx = list(d.get("fx") or [])
    if studio:
        if s.get("motion") in STUDIO_CAM:
            camera = {"preset": STUDIO_CAM[s["motion"]], "focus": camera.get("focus")}
        elif as_image:
            camera = {"preset": ROTATE_CAM[i % len(ROTATE_CAM)]}
        if as_image:
            fx = []
    return {"id": f"s{s['id']}", "shot": s["id"], "set": set_id, "actors": actors, "camera": camera, "fx": fx}


def still_plan(job_dir: Path, proj: dict, shot_ids: list[int], url, slot: float = 10.0) -> dict:
    """Player plan that lays the given shots one after another (`slot` seconds each, no cross-fade,
    no subtitles) so html → image can capture one still per shot at scene start + still_at."""
    hv = proj.get("hv") or {}
    cast, sets_def, dirs = hv.get("cast") or {}, hv.get("sets") or {}, hv.get("shots") or {}
    by = {s["id"]: (i, s) for i, s in enumerate(proj["shots"])}
    sets: dict = {}
    scenes = []
    for k, sid in enumerate(i for i in shot_ids if i in by):
        i, s = by[sid]
        sc = _plan_scene(job_dir, {**s, "html": True}, i, dirs, cast, sets_def, sets, url, studio=False)
        sc.update(start=k * slot, end=(k + 1) * slot, still_at=2.0, camera={"preset": "static"})
        scenes.append(sc)
    return {"duration": len(scenes) * slot, "fps": 25, "xfade": 0, "cast": cast, "sets": sets, "scenes": scenes,
            "cues": [], "cards": [], "watermark": "", "style": {}, "voiced": False}


def build_plan(job_dir: Path, proj: dict, opts: dict, url) -> dict:
    """url(rel_path) → URL the browser can load (http /ws/... for the editor, file:// for the renderer)."""
    from .render import subtitle_cues
    hv = proj.get("hv") or {}
    cast, sets_def, dirs = hv.get("cast") or {}, hv.get("sets") or {}, hv.get("shots") or {}
    if not dirs:
        cast, sets_def = auto_design(proj)
        dirs = auto_direct(proj, cast, sets_def)
    tl, voiced = _timeline(proj, job_dir)
    total = float(tl["total"])
    if opts.get("preview"):
        total = min(total, float(opts.get("preview_seconds") or 45))

    studio = bool(opts.get("studio"))
    sets: dict = {}
    scenes = []
    for i, s in enumerate(proj["shots"]):
        a, b = warp(s["start"], tl), warp(s["end"], tl)
        if b - a < 0.04:
            continue
        sc = _plan_scene(job_dir, s, i, dirs, cast, sets_def, sets, url, studio)
        sc.update(start=round(a, 3), end=round(b, 3))
        scenes.append(sc)
    if not scenes:
        raise RuntimeError("Không có cảnh nào để dựng")
    scenes[0]["start"] = 0.0
    for i in range(len(scenes) - 1):
        scenes[i]["end"] = scenes[i + 1]["start"]
    scenes[-1]["end"] = max(scenes[-1]["end"], total)
    scenes = [s for s in scenes if s["start"] < total]

    # subtitles + who is talking
    from .translate import localized
    loc = localized(proj)
    cues = subtitle_cues(proj["segments"], tl["segments"]) if opts.get("subtitles", True) else []
    names = {cid: fold(c.get("name", "")) for cid, c in cast.items()}
    starts = [s["start"] for s in scenes]
    import bisect
    for c in cues:
        sp = c.get("speaker") or "narrator"
        c["dialog"] = sp not in ("narrator", "mixed", "")
        if not c["dialog"]:
            continue
        c["label"] = loc.get("names", {}).get(sp) or sp
        spf = fold(sp)
        i = max(0, bisect.bisect_right(starts, c["start"]) - 1)
        for sc in scenes[i:i + 3]:
            if sc["start"] >= c["end"]:
                break
            for ac in sc["actors"]:
                n = names.get(ac["cast"], "")
                if n and (n == spf or n in spf or spf in n):
                    ac["talk"].append([c["start"], c["end"]])
                    if sc is scenes[i]:
                        c["sx"] = ac["x"]
    cues = [c for c in cues if c["start"] < total]

    cards = []
    story = (proj.get("ai") or {}).get("story") or {}
    if opts.get("cards", True) and story.get("beats"):
        titles = loc.get("beats") or []
        kicker = loc.get("kicker") or "PHẦN"
        for n, bt in enumerate(story["beats"]):
            t0 = 0.0 if n == 0 else warp(bt["start"], tl)
            if t0 < total - 3:
                title = titles[n] if n < len(titles) and titles[n] else bt.get("title", "")
                cards.append({"start": round(t0, 3), "end": round(t0 + 3.2, 3), "kicker": f"{kicker} {n + 1}", "title": title})
    return {
        "duration": round(total, 3), "fps": int(opts.get("fps") or 25), "xfade": float(opts.get("xfade", 0.5) or 0),
        "cast": cast, "sets": sets, "scenes": scenes, "cues": cues, "cards": cards,
        "watermark": (opts.get("watermark") or "").strip(),
        "style": {"sub_size": float(opts.get("sub_size") or 0.046), "dialog_color": opts.get("dialog_color", True),
                  # dialogue as speech bubbles next to the speaker / visual-novel box / yellow subtitle
                  "dialog": opts.get("dialog_style") if opts.get("dialog_style") in ("bubble", "box", "sub") else "sub"},
        "voiced": voiced,
    }


def plan_stats(hv: dict) -> dict:
    shots = hv.get("shots") or {}
    return {"cast": len(hv.get("cast") or {}), "sets": len(hv.get("sets") or {}), "shots": len(shots),
            "with_actors": sum(1 for d in shots.values() if d.get("actors"))}


def direct(job, ctx: TaskCtx, opts: dict, llm=None) -> dict:
    """Fill proj['hv'] (AI if llm is given, else automatic) and optionally let the AI code SVG backgrounds."""
    proj = job.load()
    t0 = time.time()
    if llm is not None:
        if not (proj.get("ai") or {}).get("story"):
            raise RuntimeError("Cần chạy 'Phân tích AI' (bước Truyện) trước khi AI dàn cảnh")
        ctx.progress(0.05, "AI thiết kế nhân vật và bối cảnh…")
        cast, sets = ai_design(llm, proj, ctx)
        ctx.log(f"Thiết kế: {len(cast)} nhân vật, {len(sets)} bối cảnh")
        dirs = ai_direct(llm, proj, job.dir, cast, sets, bool(opts.get("vision", True)), ctx)
        src = "ai"
    else:
        cast, sets = auto_design(proj)
        dirs = auto_direct(proj, cast, sets)
        src = "auto"
    if llm is not None and opts.get("svg"):
        (job.dir / "hv" / "sets").mkdir(parents=True, exist_ok=True)
        done = 0
        with ThreadPoolExecutor(3) as ex:
            futs = {ex.submit(ai_set_svg, llm, d): sid for sid, d in sets.items()}
            for f in as_completed(futs):
                sid = futs[f]
                try:
                    svg = f.result()
                    rel = f"hv/sets/{sid}.svg"
                    (job.dir / rel).write_text(svg, encoding="utf-8")
                    sets[sid].update(svg=rel, use_svg=True)
                    done += 1
                except Exception as e:  # noqa: BLE001
                    ctx.log(f"Bối cảnh {sid}: AI vẽ SVG lỗi ({e}) → dùng mẫu có sẵn")
        ctx.log(f"AI đã code {done}/{len(sets)} bối cảnh SVG")
    hv = {"cast": cast, "sets": sets, "shots": dirs, "source": src, "updated": time.time()}
    if llm is not None:
        hv["model"] = llm.model
    job.mutate(lambda p: p.update(hv=hv))
    st = plan_stats(hv)
    ctx.log(f"Dàn cảnh xong ({src}) sau {time.time() - t0:.0f}s: {st['shots']} cảnh, {st['with_actors']} cảnh có nhân vật")
    return st
