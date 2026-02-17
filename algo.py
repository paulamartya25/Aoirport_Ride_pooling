import math

# Calculate distance (Euclidean for simplicity)
def calculate_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def find_best_cab(db, dest_x, dest_y, seats_needed):
    """
    DSA Approach:
    1. Filter cabs with enough capacity.
    2. Sort by proximity to the destination (minimizing deviation [cite: 8]).
    """
    # 1. Get all active cabs
    from models import Cab
    active_cabs = db.query(Cab).filter(Cab.is_active == True).all()
    
    best_cab = None
    min_deviation = float('inf')

    for cab in active_cabs:
        # Constraint Check: Seats [cite: 7]
        if (cab.capacity - cab.current_load) >= seats_needed:
            # Deviation Logic: Distance from Cab's current location to User's Dest
            dist = calculate_distance(cab.current_x, cab.current_y, dest_x, dest_y)
            
            # We want the cab that is closest to this user's destination
            if dist < min_deviation:
                min_deviation = dist
                best_cab = cab
                
    return best_cab

def calculate_dynamic_price(distance, demand_factor=1.0):
    """
    Dynamic Pricing Formula [cite: 20]
    Base Rate + (Distance * Rate) * Demand Multiplier
    """
    BASE_RATE = 50
    PER_KM_RATE = 10
    return (BASE_RATE + (distance * PER_KM_RATE)) * demand_factor