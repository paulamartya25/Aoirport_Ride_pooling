# Design Document: Smart Airport Ride Pooling

## 1. High Level Architecture
The system follows a layered architecture pattern:

**[Client / Postman]** <--->  **[FastAPI Server (Controller)]** <--->  **[Service Layer (Business Logic)]** <--->  **[SQLite Database]**

* **FastAPI Server**: Handles incoming HTTP requests and validation.
* **Service Layer**: Contains the `algo.py` matching logic and booking management.
* **Database**: Stores persistent data about Cabs and Bookings.

## 2. DSA Approach & Complexity Analysis
We use a **Greedy Best-Fit Algorithm** to assign cabs.

### Algorithm Steps:
1.  **Filter**: Identify all active cabs with `capacity >= requested_seats`.
2.  **Calculate Deviation**: For every eligible cab, calculate the Euclidean distance between the Cab's current location and the User's destination.
3.  **Select**: Pick the cab with the minimum distance (smallest deviation).

### Complexity:
* **Time Complexity**: `O(N)` where N is the number of active cabs. We iterate through the list of cabs once to find the best match.
* **Space Complexity**: `O(1)` as we only store variables for the best candidate found so far.

## 3. Low Level Design (Class Diagram)

### Core Classes (Models)

**1. Cab**
* `id`: Integer (PK)
* `driver_name`: String
* `capacity`: Integer (Default: 4)
* `current_x`: Float
* `current_y`: Float
* `is_active`: Boolean

**2. Booking**
* `id`: Integer (PK)
* `passenger_name`: String
* `dest_x`: Float
* `dest_y`: Float
* `status`: String (Enum: PENDING, ASSIGNED, COMPLETED)
* `price`: Float

### Relationships
* **One-to-Many**: A `Cab` can have multiple `Bookings` (conceptually, though currently we assign one booking at a time for simplicity in this MVP).

## 4. Database Schema & Indexing
**Table: Cabs**
* `id` (Primary Key, Indexed): Fast lookups for assignment.
* `is_active` (Indexed): Optimizes the filtering step during matching.

**Table: Bookings**
* `id` (Primary Key, Indexed): Unique identifier.
* `assigned_cab_id` (Foreign Key): Links to the Cab table.

## 5. Concurrency Handling Strategy
* **Async/Await**: The system uses Python's `asyncio` via FastAPI. This allows the server to handle thousands of waiting connections (I/O bound) without blocking the main thread.
* **Database Locking**: SQLite handles atomic writes. In a production environment (PostgreSQL), we would use `SELECT FOR UPDATE` to prevent two users from grabbing the last seat in the same cab simultaneously.

## 6. Dynamic Pricing Formula
The price is calculated to balance base costs with distance and demand.

$$Price = (BaseRate + (Distance \times RatePerKm)) \times DemandMultiplier$$

* **Base Rate**: Fixed cost for booking (e.g., 50 units).
* **Distance**: Calculated using Euclidean formula: $\sqrt{(x_2-x_1)^2 + (y_2-y_1)^2}$
* **Multiplier**: Can be adjusted based on traffic or time of day (currently set to 1.0).