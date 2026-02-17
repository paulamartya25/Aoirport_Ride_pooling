from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import models, schemas, database, algo

# Initialize Database Tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Smart Airport Ride Pooling")

# Dependency to get DB session
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 1. Initialize Dummy Cabs (Setup for testing)
@app.post("/init_cabs")
def initialize_cabs(db: Session = Depends(get_db)):
    """
    Creates 5 dummy cabs at the airport (0,0) with capacity 4.
    Run this ONCE before booking to have available drivers.
    """
    # Check if cabs already exist to avoid duplicates
    existing = db.query(models.Cab).first()
    if existing:
        return {"message": "Cabs already initialized."}

    for i in range(5):
        # Create a cab with Driver name and initial location (0,0)
        db.add(models.Cab(driver_name=f"Driver_{i+1}", current_x=0.0, current_y=0.0))
    
    db.commit()
    return {"message": "5 Cabs Initialized and ready at Airport (0,0)"}

# 2. Book a Ride (Core Logic)
@app.post("/book", response_model=schemas.BookingResponse)
async def book_ride(booking: schemas.BookingCreate, db: Session = Depends(get_db)):
    """
    Handles the booking request:
    1. Calculates Dynamic Price.
    2. Uses DSA Algorithm (Best-Fit) to find a cab.
    3. Assigns cab or puts user on waitlist.
    """
    
    # A. Pricing Logic
    distance = algo.calculate_distance(0, 0, booking.dest_x, booking.dest_y)
    price = algo.calculate_dynamic_price(distance)

    # B. DSA Logic: Find a cab using Greedy Best-Fit
    best_cab = algo.find_best_cab(db, booking.dest_x, booking.dest_y, booking.seat_count)

    # C. Create Booking Record
    new_booking = models.Booking(
        passenger_name=booking.passenger_name,
        dest_x=booking.dest_x,
        dest_y=booking.dest_y,
        luggage_count=booking.luggage_count,
        seat_count=booking.seat_count,
        price=price
    )

    if best_cab:
        # Assign the cab
        new_booking.assigned_cab_id = best_cab.id
        new_booking.status = "ASSIGNED"
        
        # Update Cab State (Concurrency / Capacity check)
        best_cab.current_load += booking.seat_count
        # Simulate cab moving to destination (updating location)
        best_cab.current_x = booking.dest_x
        best_cab.current_y = booking.dest_y
        
        msg = f"Ride confirmed! Driver {best_cab.driver_name} assigned."
    else:
        # No cab found
        new_booking.status = "PENDING"
        msg = "No cabs available with sufficient capacity. Added to waitlist."

    # Save to Database
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)
    
    return {
        "id": new_booking.id,
        "status": new_booking.status,
        "price": new_booking.price,
        "message": msg,
        "assigned_cab_id": new_booking.assigned_cab_id
    }

# 3. Get Booking Status
@app.get("/status/{booking_id}")
def get_status(booking_id: int, db: Session = Depends(get_db)):
    """
    Check the current status of a specific booking ID.
    """
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking

# 4. Cancel a Booking (Requirement: Handle real-time cancellations)
@app.post("/cancel/{booking_id}")
def cancel_ride(booking_id: int, db: Session = Depends(get_db)):
    """
    Cancels a ride and frees up the seat in the assigned cab.
    """
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if booking.status == "CANCELLED":
        return {"message": "Booking is already cancelled."}

    # Logic: Release the seat in the cab if it was assigned
    if booking.assigned_cab_id:
        cab = db.query(models.Cab).filter(models.Cab.id == booking.assigned_cab_id).first()
        if cab:
            # Decrease the load on the cab
            cab.current_load -= booking.seat_count
            # Ensure load doesn't go below 0 (safety check)
            if cab.current_load < 0:
                cab.current_load = 0
            
    booking.status = "CANCELLED"
    db.commit()
    
    return {"message": "Booking cancelled successfully", "status": "CANCELLED"}