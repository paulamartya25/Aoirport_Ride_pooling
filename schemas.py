from pydantic import BaseModel
from typing import Optional

# Input schema: This is the 'mold' your data must fit into
class BookingCreate(BaseModel):
    passenger_name: str
    dest_x: float
    dest_y: float
    luggage_count: int
    seat_count: int

# Output schema: What the server sends back to you
class BookingResponse(BaseModel):
    id: int
    status: str
    price: float
    message: str
    assigned_cab_id: Optional[int] = None

    class Config:
        from_attributes = True # Updated for modern Pydantic/FastAPI