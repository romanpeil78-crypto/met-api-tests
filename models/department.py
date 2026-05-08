"""Модели для эндпоинта `/departments`."""
from pydantic import BaseModel, ConfigDict

class Department(BaseModel):
    model_config = ConfigDict(extra="allow")

    departmentId: int
    displayName: str

class DepartmentsResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    departments: list[Department]