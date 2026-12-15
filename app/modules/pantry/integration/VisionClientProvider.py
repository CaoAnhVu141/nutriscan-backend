from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.common.config import settings
from app.modules.pantry.integration.MockVisionClient import MockVisionClient
from app.modules.pantry.integration.OpenAiVisionClient import OpenAiVisionClient
from app.modules.pantry.integration.VisionClient import VisionClient


@lru_cache(maxsize=1)
def getVisionClient() -> VisionClient:
    if settings.OPENAI_API_KEY.strip():
        return OpenAiVisionClient()

    return MockVisionClient()


VisionClientDep = Annotated[VisionClient, Depends(getVisionClient)]
