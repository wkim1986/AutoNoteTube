import os
import json
from datetime import date

from config import TEMP_DIR
from youtube import extract_video_id, download_audio, get_youtube_title
from transcript import extract_with_api, whisper_transcribe, merge_segments
from vtt import build_vtt
from gemini import summarize


def run_single(url: str, faster_whisper=False, debug=True):
    TEMP_DIR.mkdir(exist_ok=True)

    video_id = extract_video_id(url)
    print("INFO: [1/5] Extracting transcripts")

    audio = download_audio(url, TEMP_DIR)
    transcripts = []

    if audio:
        transcripts = whisper_transcribe(audio, faster=faster_whisper)

    if not transcripts:
        transcripts = extract_with_api(video_id)

    print("INFO: [2/5] Merging segments")
    merged = merge_segments(transcripts)

    print("INFO: [3/5] Generating WebVTT")
    vtt = build_vtt(merged)

    print("INFO: [4/5] Summarizing with Gemini")
    summ = summarize(vtt, url)

    print("INFO: [5/5] Fetching metadata")
    title, channel = get_youtube_title(url)

    result = {
        "video_id": video_id,
        "video_title": title,
        "channel": channel,
        "date": date.today().strftime("%Y-%m-%d"),
    }
    result.update(summ)

    if debug:
        vtt.save(os.path.join(TEMP_DIR, f"{video_id}.vtt"))
        with open(os.path.join(TEMP_DIR, f"{video_id}.json"), "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    if audio and os.path.exists(audio):
        os.remove(audio)

    return result
