from typing import Optional

from pydantic import BaseModel, Field

from app.models.criterion import CriterionType


class CriterionResponse(BaseModel):
    id: int             = Field(description="Идентификатор критерия")
    name: str           = Field(description="Название критерия")
    description: str    = Field(description="Описание критерия")
    type: str           = Field(description="Тип критерия")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "name": "Хорошо",
                "description": "Описание",
                "type": CriterionType.COST.value,
            }
        }
    }


class CriterionCreate(BaseModel):
    name: str           = Field(description="Название критерия")
    description: str    = Field(description="Описание критерия")
    type: CriterionType = Field(description="Тип критерия: benefit или cost")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Хорошо",
                "description": "Описание",
                "type": CriterionType.COST.value,
            }
        }
    }


class CriterionUpdate(BaseModel):
    name: Optional[str]           = Field(default=None, description="Название критерия")
    description: Optional[str]    = Field(default=None, description="Описание критерия")
    type: Optional[CriterionType] = Field(default=None, description="Тип критерия: benefit или cost")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Хорошо",
                "description": "Описание",
                "type": CriterionType.COST.value,
            }
        }
    }
