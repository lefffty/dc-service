from pydantic import BaseModel, Field


class RoleResponse(BaseModel):
    id: int =   Field(gt=0, description="Идентификатор роли")
    name: str = Field(description="Название роли")
