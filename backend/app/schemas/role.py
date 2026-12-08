from typing import Optional

from pydantic import BaseModel, Field


class RoleResponse(BaseModel):
    id: int =   Field(gt=0, description="Идентификатор роли")
    name: str = Field(description="Название роли")


class RoleCreate(BaseModel):
    name: str = Field(description="Название модели")


class RoleUpdate(BaseModel):
    name: Optional[str] = Field(default=None, description="Название модели")
