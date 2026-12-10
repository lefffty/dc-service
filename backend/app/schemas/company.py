from typing import Optional, List

from pydantic import BaseModel, Field

from app.schemas.project import ProjectResponse


class CompanyShortResponse(BaseModel):
    id: int      = Field(gt=0, description="Идентификатор компании")
    name: str    = Field(description="Название компании")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "name": "company_name",
            }
        }
    }        


class CompanyResponse(BaseModel):
    id: int                         = Field(gt=0, description="Идентификатор компании")
    name: str                       = Field(description="Название компании")
    projects: List[ProjectResponse] = Field(default_factory=list)

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": 1,
                "name": "company_name",
                "projects": {
                    "id": 1,
                    "name": "project_name",
                }
            }
        }
    }


class CompanyCreate(BaseModel):
    name: str = Field(description="Название компании")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "company_name",
            }
        }
    }


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(default=None, description="Название компании")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "company_name",
            }
        }
    }
