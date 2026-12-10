from pydantic import BaseModel, Field

from app.models.calculation_run import CalculationRunStatus


class CalculationRunCreate(BaseModel):
    project_id: int = Field(gt=0, description="Ссылка на проект")
    user_id: int = Field(gt=0, description="Ссылка на пользователя")
    status: CalculationRunStatus = Field(description="Статус прогона")

    model_config = {
        "json_schema_extra": {
            "example": {
                "project_id": 1,
                "user_id": 1,
                "status": CalculationRunStatus.PENDING,
            }
        }
    }
