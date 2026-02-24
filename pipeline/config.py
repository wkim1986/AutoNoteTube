from pathlib import Path

TEMP_DIR = Path(__file__).parent.parent / "temp"

THREAD_WORKERS = 8
WHISPER_PROCESS_WORKERS = 2
MAX_CONCURRENT_GEMINI = 3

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
