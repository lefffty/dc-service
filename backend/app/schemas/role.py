from typing import Optional

from pydantic import BaseModel, Field


class RoleResponse(BaseModel):
    id: int =   Field(gt=0, description="Идентификатор роли")
    name: str = Field(description="Название роли")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "name": "admin",
            }
        }
    }


class RoleCreate(BaseModel):
    name: str = Field(description="Название модели")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "admin",
            }
        }
    }


class RoleUpdate(BaseModel):
    name: Optional[str] = Field(default=None, description="Название модели")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "admin",
            }
        }
    }
