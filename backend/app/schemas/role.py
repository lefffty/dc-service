from typing import Optional

from pydantic import BaseModel, Field

from app.core.constants import RoleConsts


class RoleResponse(BaseModel):
    id: int =   Field(gt=0, description="Идентификатор роли")
    name: str = Field(description="Название роли")
    slug: str = Field(description="Метка роли")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "name": "Администратор",
                "slug": "admin",
            }
        }
    }


class RoleCreate(BaseModel):
    name: str = Field(description="Название роли")
    slug: str = Field(
        min_length=1,
        max_length=RoleConsts.SLUG_LENGTH,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
        description="Уникальная метка роли",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Администратор",
                "slug": "admin",
            }
        }
    }


class RoleUpdate(BaseModel):
    name: Optional[str] = Field(default=None, description="Название роли")
    slug: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=RoleConsts.SLUG_LENGTH,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
        description="Уникальная метка роли",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Администратор",
                "slug": "admin",
            }
        }
    }
