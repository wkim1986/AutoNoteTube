from typing import Any, Dict, List
import re
import os
import json
import shutil
from datetime import date
import requests
from pathlib import Path
from difflib import SequenceMatcher
import dotenv

from youtube_transcript_api import YouTubeTranscriptApi
import yt_dlp
import whisper
from faster_whisper import WhisperModel
from webvtt import WebVTT, Caption
from google import genai
from google.genai import types


# ===============================
# Config
# ===============================

MAX_TRANSCRIPT_CHARS = 60_000

PREFERRED_GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash-001",
    "gemini-1.5-flash-001",
    "gemini-1.5-flash",
    "gemini-flash-latest",
]

SYSTEM_PROMPT = """
You are a system that summarizes a YouTube transcript.

Return ONLY valid JSON that strictly follows this schema.
Do not include markdown, comments, or explanations.

JSON Schema:
{
  "video_url": "string",
  "topics": [
    {
      "start": "HH:MM:SS.mmm",
      "title": "string",
      "summary": "string",
      "key_points": ["string"]
    }
  ]
}

Rules:
- Merge consecutive transcript segments that belong to the same topic
- Record only the start timestamp of each topic
- The value of "video_url" must be exactly the provided video URL
- If no meaningful topics are found, return an empty "topics" array
- Output must be written in Korean
- Output MUST be valid JSON and nothing else
"""

TEMP_DIR = os.path.join(os.getcwd(), "temp")

dotenv.load_dotenv()

_api_key = os.getenv("GEMINI_API_KEY")
if not _api_key:
    raise RuntimeError("GEMINI_API_KEY not set")

client = genai.Client(api_key=_api_key)

_selected_gemini_model = None


# ===============================
# Utils
# ===============================

def delete_file(path: str) -> None:
    p = Path(path)
    if p.exists() and p.is_file():
        p.unlink()


def extract_video_id(url: str):
    m = re.search(r"(?:v=|/)([0-9A-Za-z_-]{11})", url)
    return m.group(1) if m else None


def get_youtube_title(url: str):
    res = requests.get(
        "https://www.youtube.com/oembed",
        params={"url": url, "format": "json"},
    )
    res.raise_for_status()
    data = res.json()
    return data["title"], data["author_name"]


# ===============================
# Transcript
# ===============================

def extract_transcripts(video_id: str, language: str = "ko"):
    try:
        items = YouTubeTranscriptApi().fetch(video_id, languages=[language])
        return [
            {"start": i.start, "end": i.start + i.duration, "text": i.text}
            for i in items
        ]
    except Exception:
        return []


def merge_similar_adjacent_segments(
    segments: List[Dict[str, Any]],
    similarity_threshold: float = 0.9,
) -> List[Dict[str, Any]]:
    if not segments:
        return []

    merged = []
    for seg in segments:
        if merged:
            prev = merged[-1]
            sim = SequenceMatcher(None, prev["text"], seg["text"]).ratio()

            if sim >= similarity_threshold and abs(prev["end"] - seg["start"]) <= 1.0:
                prev["end"] = seg["end"]
                prev["text"] += " " + seg["text"]
                continue

        merged.append(seg.copy())

    return merged


# ===============================
# Whisper
# ===============================

def transcribe_webm_with_openai_whisper(
    webm_path: str,
    language: str = "ko",
    model_size: str = "base",
    fp16=False,
):
    try:
        model = whisper.load_model(model_size)
        result = model.transcribe(webm_path, language=language, fp16=fp16)
        return result.get("segments", [])
    except Exception:
        return []


def transcribe_webm_with_faster_whisper(
    webm_path: str,
    language: str = "ko",
    model_size: str = "base",
    device: str = "cpu",
    compute_type: str = "int8",
):
    try:
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
        segments, _ = model.transcribe(webm_path, language=language)
        return [
            {"start": s.start, "end": s.end, "text": s.text}
            for s in segments
        ]
    except Exception:
        return []


# ===============================
# Audio Download
# ===============================

def _has_aria2c():
    return shutil.which("aria2c") is not None


def download_youtube_audio(url: str, output_dir: str):
    video_id = extract_video_id(url)
    opts = {
        "outtmpl": f"{output_dir}/{video_id}.%(ext)s",
        "format": "bestaudio[ext=webm]/bestaudio/best",
        "noplaylist": True,
        "quiet": False,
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


# ===============================
# WebVTT
# ===============================

def format_seconds_to_timestamp(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}"


def generate_webvtt_from_segments(segments: List[Dict[str, Any]]):
    vtt = WebVTT()
    for seg in segments:
        vtt.captions.append(
            Caption(
                format_seconds_to_timestamp(seg["start"]),
                format_seconds_to_timestamp(seg["end"]),
                seg["text"],
            )
        )
    return vtt


# ===============================
# Gemini
# ===============================

def select_best_gemini_model():
    global _selected_gemini_model

    if _selected_gemini_model is not None:
        return _selected_gemini_model

    for model in PREFERRED_GEMINI_MODELS:
        try:
            client.models.generate_content(model=model, contents="ping")
            print(f"[Gemini] selected model: {model}")
            _selected_gemini_model = model
            return model
        except Exception as e:
            msg = str(e)
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                print(f"[Gemini] {model}: quota exceeded")
            elif "404" in msg or "NOT_FOUND" in msg:
                print(f"[Gemini] {model}: not available")
            else:
                print(f"[Gemini] {model}: unavailable")

    print("[Gemini] no usable model – summarization skipped")
    _selected_gemini_model = None
    return None


def summarize_webvtt_with_gemini(webvtt: WebVTT, video_url: str):
    model = select_best_gemini_model()
    if model is None:
        return {"video_url": video_url, "topics": []}

    prompt = f"{SYSTEM_PROMPT}\n\n{webvtt}\n\nVideo URL: {video_url}"

    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.0,
                response_mime_type="application/json",
            ),
        )
        text = response.text or ""
    except Exception:
        return {"video_url": video_url, "topics": []}

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.S)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

    return {"video_url": video_url, "topics": []}


# ===============================
# Algorithm
# ===============================

def do_algorithm(
    video_url: str,
    is_youtube_transcript_api_enabled: bool = True,
    is_faster_whisper_enabled: bool = False,
    debug_enabled: bool = True,
):
    os.makedirs(TEMP_DIR, exist_ok=True)

    video_id = extract_video_id(video_url)

    print("INFO: [1/5] Extracting transcripts")

    transcripts = []
    audio_path = None

    if not is_youtube_transcript_api_enabled:
        audio_path = download_youtube_audio(video_url, TEMP_DIR)
        if audio_path:
            if is_faster_whisper_enabled:
                transcripts = transcribe_webm_with_faster_whisper(audio_path)
            else:
                transcripts = transcribe_webm_with_openai_whisper(audio_path)

    if not transcripts:
        transcripts = extract_transcripts(video_id)

    print("INFO: [2/5] Merging segments")
    merged = merge_similar_adjacent_segments(transcripts)

    print("INFO: [3/5] Generating WebVTT")
    webvtt = generate_webvtt_from_segments(merged)

    print("INFO: [4/5] Summarizing with Gemini")
    summary = summarize_webvtt_with_gemini(webvtt, video_url)

    print("INFO: [5/5] Fetching metadata")
    title, channel = get_youtube_title(video_url)

    result = {
        "video_id": video_id,
        "video_title": title,
        "channel": channel,
        "date": date.today().strftime("%Y-%m-%d"),
    }
    result.update(summary)

    if debug_enabled:
        webvtt.save(os.path.join(TEMP_DIR, f"{video_id}.vtt"))
        with open(
            os.path.join(TEMP_DIR, f"{video_id}.json"),
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    if audio_path:
        delete_file(audio_path)

    return result


if __name__ == "__main__":
    DEBUG_INPUT_URL = "https://www.youtube.com/watch?v=IZb_PCbEnZw"
    do_algorithm(DEBUG_INPUT_URL, debug_enabled=True)
