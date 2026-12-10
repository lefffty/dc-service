from typing import Optional

from pydantic import BaseModel, Field


class LinguisticEvaluationResponse(BaseModel):
    id: int               = Field(description="Идентификатор оценки")
    name: str             = Field(description="Название оценки")
    lower_value: float    = Field(description="Нижняя граница оценка")
    median_value: float   = Field(description="Наиболее вероятное значение")
    upper_value: float    = Field(description="Верхняя граница оценки")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "name": "Хорошо",
                "lower_value": 0.2,
                "median_value": 0.3,
                "upper_value": 0.4,
            }
        }
    }


class LinguisticEvaluationCreate(BaseModel):
    name: str             = Field(description="Название оценки")
    lower_value: float    = Field(description="Нижняя граница оценка")
    median_value: float   = Field(description="Наиболее вероятное значение")
    upper_value: float    = Field(description="Верхняя граница оценки")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Хорошо",
                "lower_value": 0.2,
                "median_value": 0.3,
                "upper_value": 0.4,
            }
        }
    }


class LinguisticEvaluationUpdate(BaseModel):
    name: Optional[str]             = Field(default=None, description="Название оценки")
    lower_value: Optional[float]    = Field(default=None, description="Нижняя граница оценка")
    median_value: Optional[float]   = Field(default=None, description="Наиболее вероятное значение")
    upper_value: Optional[float]    = Field(default=None, description="Верхняя граница оценки")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Хорошо",
                "lower_value": 0.2,
                "median_value": 0.3,
                "upper_value": 0.4,
            }
        }
    }
