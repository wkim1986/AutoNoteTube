import os
from supabase import create_client
from dotenv import load_dotenv
from postgrest.exceptions import APIError

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)


def save_summary(
    user_id: str,
    video_id: str,
    channel: str,
    topics: dict,
    date: str
):
    data = {
        "user_id": user_id,
        "video_id": video_id,
        "channel": channel,
        "topics": topics,
        "date": date
    }

    try:
        result = (
            supabase
            .table("summary")
            .upsert(
                data,
                on_conflict="video_id"
            )
            .execute()
        )

        return result.data[0]

    except APIError as e:
        raise RuntimeError(f"Supabase upsert failed: {e}")
    