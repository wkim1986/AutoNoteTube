from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Depends, HTTPException
from auth import get_current_user_id
from schemas import SummaryRequest, SummaryResponse
from algorithm import do_algorithm
from db import save_summary


app = FastAPI(
    title="AutoSumm",
    version="1.0.0",
)

'''
result
{
    "video_id": "...",
    "summary": {...}
}
'''
@app.post("/summary", response_model=SummaryResponse)
def create_summary(
    req: SummaryRequest,
    user_id: str = Depends(get_current_user_id),
):
    try:
        result = do_algorithm(
            video_url=req.video_url,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    saved = save_summary(
        user_id=user_id,
        video_id=result['video_id'],
        channel=result['channel'],
        topics=result['topics'],
        date=result['date']
    )

    return SummaryResponse(
        video_id=saved['video_id'],
        channel=saved['channel'],
        topics=saved['topics'],
        date=saved['date']
    )
