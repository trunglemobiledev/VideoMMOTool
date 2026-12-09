"""Step 1 – download a YouTube video, its metadata, subtitles and thumbnail."""
from __future__ import annotations

import time
from pathlib import Path

import requests
import yt_dlp

from ..core import FFMPEG, Job, TaskCtx, jdump, run

BASE_OPTS = {"quiet": True, "no_warnings": True, "noprogress": True, "noplaylist": True}


def _pick_subtitle(info: dict, want: str) -> tuple[str, str] | None:
    """Return (kind, lang_key). kind = 'manual' | 'auto'."""
    manual = info.get("subtitles") or {}
    auto = info.get("automatic_captions") or {}
    orig = (info.get("language") or "").split("-")[0]
    cands = [want] if want and want != "auto" else []
    cands += [c for c in (orig, "vi", "en") if c and c not in cands]
    for lang in cands:
        for key in manual:
            if key == lang or key.startswith(lang + "-"):
                return "manual", key
    for lang in cands:
        for key in (f"{lang}-orig", lang):
            if key in auto:
                return "auto", key
    return None


def _meta(info: dict) -> dict:
    chapters = [
        {"start": c.get("start_time", 0), "end": c.get("end_time", 0), "title": c.get("title", "")}
        for c in (info.get("chapters") or [])
    ]
    return {
        "video_id": info.get("id"),
        "title": info.get("title"),
        "channel": info.get("channel") or info.get("uploader"),
        "channel_url": info.get("channel_url"),
        "duration": info.get("duration"),
        "view_count": info.get("view_count"),
        "like_count": info.get("like_count"),
        "upload_date": info.get("upload_date"),
        "description": info.get("description"),
        "tags": info.get("tags") or [],
        "language": info.get("language"),
        "chapters": chapters,
        "width": info.get("width"),
        "height": info.get("height"),
        "fps": info.get("fps"),
        "thumbnail": info.get("thumbnail"),
        "webpage_url": info.get("webpage_url"),
    }


def fetch(job: Job, url: str, sub_lang: str, max_height: int, ctx: TaskCtx, on_meta=None) -> dict:
    src = job.p("source")
    src.mkdir(parents=True, exist_ok=True)

    ctx.progress(0.01, "Đọc thông tin video…")
    with yt_dlp.YoutubeDL(BASE_OPTS) as y:
        info = y.extract_info(url, download=False)
    meta = _meta(info)
    jdump(src / "meta.json", meta)
    if on_meta:
        on_meta(meta)
    ctx.log(f"Video: {meta['title']} ({meta['duration']} s)")

    # thumbnail
    if meta.get("thumbnail"):
        try:
            r = requests.get(meta["thumbnail"], timeout=30)
            if r.ok:
                (src / "thumb.jpg").write_bytes(r.content)
        except requests.RequestException:
            pass

    # subtitles (never fatal)
    subs_path, sub_kind = None, None
    pick = _pick_subtitle(info, sub_lang)
    if pick:
        sub_kind, key = pick
        opts = {
            **BASE_OPTS,
            "skip_download": True,
            "writesubtitles": sub_kind == "manual",
            "writeautomaticsub": sub_kind == "auto",
            "subtitleslangs": [key],
            "subtitlesformat": "vtt",
            "outtmpl": str(src / "subs"),
        }
        for attempt in range(4):
            try:
                ctx.progress(0.03, f"Tải phụ đề {key} ({sub_kind})…")
                with yt_dlp.YoutubeDL(opts) as y:
                    y.download([url])
                found = sorted(src.glob("subs*.vtt"))
                if found:
                    subs_path = found[0].rename(src / "subs.vtt")
                    break
            except yt_dlp.utils.DownloadError as e:
                ctx.log(f"Phụ đề lỗi (lần {attempt + 1}): {e}")
                time.sleep(4 * (attempt + 1))
        if subs_path:
            ctx.log(f"Đã có phụ đề {key} ({'tự động' if sub_kind == 'auto' else 'thủ công'})")
    if not subs_path:
        ctx.log("Không lấy được phụ đề → sẽ nhận dạng giọng nói bằng Whisper")

    # video + audio
    def hook(d):
        if d.get("status") == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            done = d.get("downloaded_bytes") or 0
            if total:
                ctx.progress(0.05 + 0.55 * done / total, f"Tải video {done / 1e6:.0f}/{total / 1e6:.0f} MB")
        elif d.get("status") == "finished":
            ctx.log(f"Tải xong {Path(d.get('filename', '')).name}")

    h = int(max_height or 720)
    opts = {
        **BASE_OPTS,
        # prefer H.264: much faster to decode for shot detection than AV1/VP9
        "format": (f"bv*[height<={h}][vcodec^=avc1]+ba[ext=m4a]/bv*[height<={h}][ext=mp4]+ba[ext=m4a]/"
                   f"bv*[height<={h}]+ba/b[height<={h}]/b"),
        "merge_output_format": "mp4",
        "outtmpl": str(src / "video.%(ext)s"),
        "progress_hooks": [hook],
        "ffmpeg_location": FFMPEG,
    }
    with yt_dlp.YoutubeDL(opts) as y:
        y.download([url])
    video = next((p for p in src.glob("video.*") if p.suffix in (".mp4", ".mkv", ".webm")), None)
    if not video:
        raise RuntimeError("Không tải được video")

    ctx.progress(0.62, "Tách âm thanh…")
    audio = src / "audio.wav"
    run([FFMPEG, "-y", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(audio)])

    return {
        "meta": meta,
        "source": {
            "video": job.rel(video),
            "audio": job.rel(audio),
            "subs": job.rel(subs_path) if subs_path else None,
            "subs_kind": sub_kind,
        },
    }
