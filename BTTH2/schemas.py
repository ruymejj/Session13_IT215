from pydantic import BaseModel, Field
from typing import Optional, Literal

#class thêm mới
class BoardingSlotCreate(BaseModel):
    slot_number: str
    room_size: Literal["Small", "Medium", "Large"]
    price_per_day: float = Field(gt=0)
    status: Literal ["Vacant", "Occupied"] = "Vacant"

#Class cập nhật
class BoardingSlotUpdate(BaseModel):
    slot_number: Optional[str] = None
    room_size: Optional [
        Literal ["Small", "Medium", "Large"]
    ] = None
    price_per_day: Optional[float] = Field(default=None, gt=0)
    status: Optional[Literal["Vacant", "Occupied"]] = None

#class trả về
class BoardingSlotResponse(BaseModel):
    id: int
    slot_number: str
    room_size: str
    price_per_day: float
    status: str

    class Config: 
        from_attributes=True