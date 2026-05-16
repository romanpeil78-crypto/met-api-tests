"""Модели для эндпоинта `/departments`."""
from pydantic import BaseModel, ConfigDict

class Department(BaseModel):
    model_config = ConfigDict(extra="forbid")

    departmentId: int
    displayName: str

class DepartmentsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    departments: list[Department]
