"""Pydantic API contracts."""
from pydantic import BaseModel, Field

class CalculatorInput(BaseModel):
    monthly_rent: float = Field(gt=0, le=10_000_000)
    monthly_contribution: float = Field(ge=0, le=1_000_000)
    duration_months: int = Field(gt=0, le=120)
    refund_rate: float = Field(default=0.5, ge=0, le=1)

class PropertyInput(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    location: str = Field(min_length=2, max_length=160)
    bedrooms: int = Field(ge=0, le=20)
    rent: float = Field(gt=0)
    property_type: str = "Apartment"
    amenities: str = ""
    description: str
    image_url: str = ""
    available: bool = True

class PropertyOut(PropertyInput):
    id: int
    class Config:
        from_attributes = True

class MoveOutInput(BaseModel):
    agreement_id: int
    requested_date: str

class DamageInput(BaseModel):
    move_out_id: int
    description: str = Field(min_length=3)
    estimated_cost: float = Field(ge=0)
