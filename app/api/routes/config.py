from fastapi import APIRouter

from app.core.config import settings
from app.schemas.todo import PublicConfig

router = APIRouter(tags=["Configuration"])


@router.get("/config", response_model=PublicConfig)
def get_public_config() -> PublicConfig:
    return PublicConfig(
        auth0_domain=settings.auth0_domain,
        auth0_client_id=settings.auth0_client_id,
        auth0_api_audience=settings.auth0_api_audience,
    )
