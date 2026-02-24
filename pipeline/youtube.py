import re
import requests
from pathlib import Path
import shutil
import yt_dlp

def extract_video_id(url: str):
    m = re.search(r"(?:v=|/)([0-9A-Za-z_-]{11})", url)
    return m.group(1) if m else None

def get_youtube_title(url: str):
    res = requests.get(
        "https://www.youtube.com/oembed",
        params={"url": url, "format": "json"}
    )
    res.raise_for_status()
    data = res.json()
    return data["title"], data["author_name"]

def _has_aria2c():
    return shutil.which("aria2c") is not None

def download_audio(url: str, output_dir: Path):
    video_id = extract_video_id(url)
    opts = {
        "outtmpl": f"{output_dir}/{video_id}.%(ext)s",
        "format": "bestaudio[ext=webm]/bestaudio/best",
        "noplaylist": True,
        "quiet": False,
        "no_warnings": True,
        "retries": 5,
    }

    if _has_aria2c():
        opts["external_downloader"] = "aria2c"

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            return ydl.prepare_filename(info)
    except Exception:
        return None
