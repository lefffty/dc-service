from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from app.models.criterion import CriterionType


class ProjectResponse(BaseModel):
    id: int     = Field(description="Идентификатор проекта")
    name: str   = Field(description="Название проекта")
    created_at: datetime = Field(description="Дата создания проекта")

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "example": {
                "id": 1,
                "name": "Название проекта",
                "created_at": "2026-01-01T10:00:00",
            }
        }
    }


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


class MatrixItem(BaseModel):
    alternative_id: int = Field(description="Идентификатор альтернативы")
    criterion_id: int   = Field(description="Идентификатор критерия")
    evaluation_id: int  = Field(description="Идентификатор оценки")

    model_config = {
        "json_schema_extra": {
            "example": {
                "alternative_id": 1,
                "criterion_id": 1,
                "evaluation_id": 1,
            }
        }
    }


class MatrixUpdate(BaseModel):
    items: List[MatrixItem] = Field(description="Список троек(альтернативы-критерия-оценки)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "items": [
                    {
                        "alternative_id": 1,
                        "criterion_id": 1,
                        "evaluation_id": 1,
                    },
                    {
                        "alternative_id": 1,
                        "criterion_id": 1,
                        "evaluation_id": 1,
                    },
                ]
            }
        }
    }


class WeightItem(BaseModel):
    criterion_id: int   = Field(description="Идентификатор критеря")
    weight_id: int      = Field(description="Идентификатор веса")
    criterion_type: Optional[CriterionType] = Field(
        default=None,
        description="Тип критерия в рамках проекта",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "criterion_id": 1,
                "weight_id": 1,
                "criterion_type": CriterionType.COST.value,
            }
        }
    }


class WeightsUpdate(BaseModel):
    items: List[WeightItem] = Field(description="Список двоек(критерий-вес)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "items": [
                    {
                        "criterion_id": 1,
                        "weight_id": 1,
                    }
                ]
            }
        }
    }


class ProjectCriterionSettingResponse(BaseModel):
    criterion_id: int
    name: str
    description: Optional[str] = None
    criterion_type: CriterionType
    weight_id: Optional[int] = None
    weight_name: Optional[str] = None
