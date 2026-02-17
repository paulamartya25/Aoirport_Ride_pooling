from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Cab(Base):
    __tablename__ = "cabs"
    id = Column(Integer, primary_key=True, index=True)
    driver_name = Column(String)
    capacity = Column(Integer, default=4)
    current_load = Column(Integer, default=0)
    # Simple coordinates (0,0 is the airport)
    current_x = Column(Float, default=0.0)
    current_y = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)

class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    passenger_name = Column(String)
    # Destination coordinates
    dest_x = Column(Float)
    dest_y = Column(Float)
    luggage_count = Column(Integer)
    seat_count = Column(Integer)
    status = Column(String, default="PENDING") # PENDING, ASSIGNED, CANCELLED
    assigned_cab_id = Column(Integer, ForeignKey("cabs.id"), nullable=True)
    price = Column(Float, default=0.0)