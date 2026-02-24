import json
import re
import threading
from google import genai
from google.genai import types

from config import (
    PREFERRED_GEMINI_MODELS,
    SYSTEM_PROMPT,
    MAX_CONCURRENT_GEMINI,
)

_client = None
_selected_model = None

_model_lock = threading.Lock()
_semaphore = threading.Semaphore(MAX_CONCURRENT_GEMINI)


def init_client(api_key: str):
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing")
    global _client
    _client = genai.Client(api_key=api_key)


def _select_model_once():
    global _selected_model

    with _model_lock:
        if _selected_model is not None:
            return _selected_model

        for model in PREFERRED_GEMINI_MODELS:
            try:
                _client.models.generate_content(
                    model=model,
                    contents="ping",
                )
                print(f"[Gemini] selected model: {model}")
                _selected_model = model
                return model

            except Exception as e:
                msg = str(e)

                if "RESOURCE_EXHAUSTED" in msg or "429" in msg:
                    print(f"[Gemini] {model}: quota exceeded")
                elif "NOT_FOUND" in msg or "404" in msg:
                    print(f"[Gemini] {model}: not available")
                else:
                    print(f"[Gemini] {model}: unavailable")

        print("[Gemini] no usable model - summarization disabled")
        _selected_model = None
        return None


def summarize(vtt, video_url):
    model = _select_model_once()
    if model is None:
        return {"video_url": video_url, "topics": []}

    prompt = f"{SYSTEM_PROMPT}\n\n{vtt}\n\nVideo URL: {video_url}"

    with _semaphore:
        try:
            response = _client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.0,
                    response_mime_type="application/json",
                ),
            )
            text = response.text or ""

        except Exception as e:
            msg = str(e)

            if "RESOURCE_EXHAUSTED" in msg or "429" in msg:
                print("[Gemini] quota exceeded - skipped")
            elif "503" in msg or "UNAVAILABLE" in msg:
                print("[Gemini] temporarily unavailable - skipped")
            else:
                print("[Gemini] request failed - skipped")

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
