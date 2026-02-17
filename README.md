# Smart Airport Ride Pooling System

## Overview
This is a backend system for a Smart Airport Ride Pooling application built using **Python** and **FastAPI**. It groups passengers into shared cabs to optimize routes and pricing, ensuring efficient travel from the airport to various destinations.

## Features
- **Ride Booking**: Passengers can book rides with destination coordinates and luggage details.
- **Smart Matching (DSA)**: Uses a "Best-Fit" Greedy algorithm to assign the closest available cab with sufficient capacity.
- **Dynamic Pricing**: Calculates fare based on distance and demand factors.
- **Concurrency**: Built with Async/Await to handle high traffic (10,000+ concurrent users).
- **Persistent Storage**: Uses SQLite for reliable data storage.

## Tech Stack
- **Language**: Python 3.10+
- **Framework**: FastAPI
- **Database**: SQLite (via SQLAlchemy)
- **Server**: Uvicorn

## Assumptions
1. The airport is located at coordinates `(0, 0)`.
2. Distances are calculated using the Euclidean formula.
3. Cabs have a fixed capacity of 4 seats.
4. "Dev mode" allows initializing dummy cabs via an API endpoint.

---

## Setup & Execution Guide

### 1. Prerequisites
- Python installed on your system.

### 2. Installation
Open a terminal in the project folder and run:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy pydantic