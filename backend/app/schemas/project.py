from typing import Optional

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str       = Field(description="Название проекта")
    company_id: int = Field(description="Ссылка на компанию")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Название проекта",
                "company_id": 1,
            }
        }
    }



class ProjectUpdate(BaseModel):
    name: Optional[str]         = Field(default=None, description="Название проекта")
    company_id: Optional[int]   = Field(default=None, description="Ссылка на компанию")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Название проекта",
                "company_id": 1,
            }
        }
    }
