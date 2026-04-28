from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.url_service import URLService
from app.services.ml_service import MLService, get_ml_service
from app.core.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()

class URLRequest(BaseModel):
    url: str

@router.post("/analyze")
async def analyze_url(
    request: URLRequest,
    db: AsyncSession = Depends(get_db),
    ml_service: MLService = Depends(get_ml_service),
):
    url = request.url
    if not url.startswith(('http://', 'https://')):
        raise HTTPException(status_code=400, detail="Invalid URL. Must start with http:// or https://")

    try:
        service = URLService(db, ml_service)
        result = await service.analyze_and_save_url(url=url)
        return result
    except Exception as e:
        logger.error(f"Error in analyze_url: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An error occurred during URL analysis.")