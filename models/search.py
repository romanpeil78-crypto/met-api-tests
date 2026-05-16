"""Модели для эндпоинтов `/search` и `/objects`."""
from typing import Optional

from pydantic import BaseModel, ConfigDict

class SearchResponse(BaseModel):
    """Ответ `/search`. При отсутствии результатов API возвращает
    objectIDs=null, поэтому поле помечено как Optional."""

    model_config = ConfigDict(extra="forbid")

    total: int
    objectIDs: Optional[list[int]] = None

class ObjectsListResponse(BaseModel):
    """Ответ `/objects` — список всех публично доступных ID."""

    model_config = ConfigDict(extra="forbid")

    total: int
    objectIDs: Optional[list[int]] = None
