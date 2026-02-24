from pydantic import BaseModel, HttpUrl

class SummaryRequest(BaseModel):
    video_url: HttpUrl


class SummaryResponse(BaseModel):
    video_id: str
    channel: str
    topics: list[dict]
    date: str
    