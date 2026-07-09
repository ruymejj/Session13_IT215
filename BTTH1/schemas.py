from pydantic import BaseModel, Field, field_validator
from typing import Optional, Any
from enum import Enum

class StatusEnum(str, Enum):
    AVAILABLE = "AVAILABLE"
    OUT_OF_STOCK = "OUT_OF_STOCK"

class MenuItemBase(BaseModel):
    dish_code: str = Field(..., max_length=50, description="Mã món ăn không được trùng lặp")
    dish_name: str = Field(..., max_length=100)
    calorie_count: int = Field(..., gt=0, description="Hàm lượng calo phải lớn hơn 0")
    price: float = Field(..., gt=0.0, description="Đơn giá món phải lớn hơn 0")
    status: StatusEnum = Field(default=StatusEnum.AVAILABLE)

    @field_validator('dish_name')
    def validate_dish_name(cls, v):
        if not v or v.strip() == "":
            raise ValueError("Tên món ăn không được để rỗng")
        return v.strip()

class MenuItemCreate(MenuItemBase):
    pass

class MenuItemUpdate(BaseModel):
    dish_code: Optional[str] = Field(None, max_length=50)
    dish_name: Optional[str] = Field(None, max_length=100)
    calorie_count: Optional[int] = Field(None, gt=0)
    price: Optional[float] = Field(None, gt=0.0)
    status: Optional[StatusEnum] = None

    @field_validator('dish_name')
    def validate_dish_name(cls, v):
        if v is not None and (not v or v.strip() == ""):
            raise ValueError("Tên món ăn không được để rỗng")
        return v

class MenuItemResponse(MenuItemBase):
    id: int

    class Config:
        from_attributes = True