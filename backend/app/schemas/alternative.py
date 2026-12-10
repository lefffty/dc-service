from typing import Optional

from pydantic import BaseModel, Field


class AlternativeResponse(BaseModel):
    id: int             = Field(description="")
    name: str           = Field(description="Название альтернативы")
    city: str           = Field(description="Название города")
    region: str         = Field(description="Название региона")
    address: str        = Field(description="Адрес альтернативы")
    latitude: float     = Field(description="Широта")
    longitude: float    = Field(description="Долгота")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id":           1,
                "name":         "Логистический парк 'Ступино-1'",
                "city":         "Ступино",
                "region":       "Московская область",
                "address":      "ул. Промышленная, д. 15",
                "latitude":     54.8983,
                "longitude":    38.0765
            }
        }
    }    


class AlternativeCreate(BaseModel):
    name: str           = Field(description="Название альтернативы")
    city: str           = Field(description="Название города")
    region: str         = Field(description="Название региона")
    address: str        = Field(description="Адрес альтернативы")
    latitude: float     = Field(description="Широта")
    longitude: float    = Field(description="Долгота")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name":         "Логистический парк 'Ступино-1'",
                "city":         "Ступино",
                "region":       "Московская область",
                "address":      "ул. Промышленная, д. 15",
                "latitude":     54.8983,
                "longitude":    38.0765
            }
        }
    }


class AlternativeUpdate(BaseModel):
    name: Optional[str]           = Field(default=None, description="Название альтернативы")
    city: Optional[str]           = Field(default=None, description="Название города")
    region: Optional[str]         = Field(default=None, description="Название региона")
    address: Optional[str]        = Field(default=None, description="Адрес альтернативы")
    latitude: Optional[float]     = Field(default=None, description="Широта")
    longitude: Optional[float]    = Field(default=None, description="Долгота")

    model_config = {
        "json_schema_extra": {
            "example": {
                "name":         "Логистический парк 'Ступино-1'",
                "city":         "Ступино",
                "region":       "Московская область",
                "address":      "ул. Промышленная, д. 15",
                "latitude":     54.8983,
                "longitude":    38.0765
            }
        }
    }
