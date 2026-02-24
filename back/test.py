from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from schemas import SummaryResponse
from algorithm import do_algorithm

app = FastAPI(
    title="AutoSumm",
    version="1.0.0",
)

# http://127.0.0.1:8000/test?video_url=https://www.youtube.com/shorts/PN7uRecKgIM
@app.get("/test", response_model=SummaryResponse)
def test_summary(video_url: str):
    try:
        result = do_algorithm(
            video_url=video_url,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    print(result)
    
    return SummaryResponse(
        video_id=result['video_id'],
        channel=result['channel'],
        topics=result['topics'],
        date=result['date']
    )
