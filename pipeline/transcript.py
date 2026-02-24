from typing import List, Dict, Any
from difflib import SequenceMatcher
from youtube_transcript_api import YouTubeTranscriptApi
import whisper
from faster_whisper import WhisperModel


def extract_with_api(video_id: str, language="ko"):
    try:
        items = YouTubeTranscriptApi().fetch(video_id, languages=[language])
        return [
            {
                "start": i.start,
                "end": i.start + i.duration,
                "text": i.text
            }
            for i in items
        ]
    except Exception:
        return []


def whisper_transcribe(path: str, faster=False):
    try:
        if faster:
            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments, _ = model.transcribe(path, language="ko")
            return [
                {
                    "start": s.start,
                    "end": s.end,
                    "text": s.text
                }
                for s in segments
            ]

        model = whisper.load_model("base")
        result = model.transcribe(path, language="ko", fp16=False)
        return result.get("segments", [])

    except Exception as e:
        print(f"WARN: Whisper failed: {e}")
        return []


def merge_segments(
    segments: List[Dict[str, Any]],
    threshold: float = 0.9
) -> List[Dict[str, Any]]:
    if not segments:
        return []

    merged = []
    for seg in segments:
        if merged:
            prev = merged[-1]
            sim = SequenceMatcher(
                None, prev["text"], seg["text"]
            ).ratio()

            if sim >= threshold and abs(prev["end"] - seg["start"]) <= 1.0:
                prev["end"] = seg["end"]
                prev["text"] += " " + seg["text"]
                continue

        merged.append(seg.copy())

    return merged
