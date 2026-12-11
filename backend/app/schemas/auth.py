from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.schemas.company import CompanyShortResponse
from app.schemas.role import RoleResponse


class UserRegister(BaseModel):
    first_name: str     = Field(description="Имя")
    middle_name: str    = Field(description="Отчество")
    last_name: str      = Field(description="Фамилия")
    email: EmailStr     = Field(description="Электронная почта пользователя")
    password: str       = Field(description="Пароль пользователя")
    role_id: int        = Field(gt=0, description="Роль пользователя")
    company_id: int     = Field(gt=0, description="Компания пользователя")

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "pablo@example.com",
                "first_name": "Pavel",
                "middle_name": "Andreevich",
                "last_name": "Sherepa",
                "password": "pavel_sh2004",
                "role_id": 1,
                "company_id": 1,
            }
        }
    }


class UserResponse(BaseModel):
    id: int             = Field(gt=0, description="Идентификатор")
    email: EmailStr     = Field(description="Электронная почта пользователя")
    first_name: str     = Field(description="Имя")
    middle_name: str    = Field(description="Отчество")
    last_name: str      = Field(description="Фамилия")

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "pablo@example.com",
                "first_name": "Pavel",
                "middle_name": "Andreevich",
                "last_name": "Sherepa",
            }
        }
    }


class UserMe(BaseModel):
    id: int             = Field(gt=0, description="Идентификатор")
    first_name: str     = Field(description="Имя")
    middle_name: str    = Field(description="Отчество")
    last_name: str      = Field(description="Фамилия")
    email: EmailStr     = Field(description="Электронная почта пользователя")
    role: RoleResponse
    company: CompanyShortResponse

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "email": "pablo@example.com",
            "first_name": "Pavel",
            "middle_name": "Andreevich",
            "last_name": "Sherepa",
            "role": {
                "id": 1,
                "name": "role_name",
            },
            "company": {
                "id": 1,
                "name": "company_name",
            }
        }
    }


class UserUpdate(BaseModel):
    first_name: Optional[str]   = Field(default=None, description="Имя")
    middle_name: Optional[str]  = Field(default=None, description="Отчество")
    last_name: Optional[str]    = Field(default=None, description="Фамилия")
    email: Optional[EmailStr]   = Field(default=None, description="Электронная почта пользователя")

    model_config = {
        "json_schema_extra": {
            "email": "pablo@example.com",
            "first_name": "Pavel",
            "middle_name": "Andreevich",
            "last_name": "Sherepa",
        }
    }
