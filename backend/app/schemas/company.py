from typing import Optional

from pydantic import BaseModel, Field


class CompanyResponse(BaseModel):
    id: int =   Field(gt=0, description="Идентификатор компании")
    name: str = Field(description="Название компании")


class CompanyCreate(BaseModel):
    name: str = Field(description="Название компании")


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(default=None, description="Название компании")
