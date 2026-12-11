from pydantic import BaseModel, Field


class CalculationResultResponse(BaseModel):
    id: int             = Field(gt=0, description="Идентификатор результата вычисления")
    run_id: int         = Field(gt=0, description="Идентификатор прогона")
    alternative_id: int = Field(gt=0, description="Идентификатор альтернативы")
    cc_score: float     = Field(description="CC-оценка альтернативы")
    d_minus: float      = Field(description="Расстояние до антиидеального решения")
    d_plus: float       = Field(description="Расстояние до идеального решения")
    rank: int           = Field(gt=0, description="Ранг альтернативы")

    model_config = {
        "json_schema_extra": {
            "example": {
                "run_id":           1,
                "alternative_id":   1,
                "cc_score":         0.75,
                "d_minus":          0.50,
                "d_plus":           0.25,
                "rank":             1,
            }
        }
    }


class CalculationResultCreate(BaseModel):
    run_id: int         = Field(gt=0, description="Идентификатор прогона")
    alternative_id: int = Field(gt=0, description="Идентификатор альтернативы")
    cc_score: float     = Field(description="CC-оценка альтернативы")
    d_minus: float      = Field(description="Расстояние до антиидеального решения")
    d_plus: float       = Field(description="Расстояние до идеального решения")
    rank: int           = Field(gt=0, description="Ранг альтернативы")

    model_config = {
        "json_schema_extra": {
            "example": {
                "run_id":           1,
                "alternative_id":   1,
                "cc_score":         0.75,
                "d_minus":          0.50,
                "d_plus":           0.25,
                "rank":             1,
            }
        }
    }
