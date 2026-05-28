from fastapi import APIRouter
from app.config import settings
from app.schemas.chat import ModelInfo

router = APIRouter()


@router.get("/models", response_model=list[ModelInfo])
async def list_models():
    return [ModelInfo(**m) for m in settings.SUPPORTED_MODELS]
