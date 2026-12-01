from pydantic import BaseModel, Field


class CompanyResponse(BaseModel):
    id: int =   Field(gt=0, description="Идентификатор компании")
    name: str = Field(description="Название компании")
