
# Event Management Backend API

A backend application built using Python and FastAPI.

## Features

- Create events
- Validate event information
- Generate unique event IDs
- Store events temporarily
- Retrieve all events
- Automatic API documentation

## Technology Stack

- Python
- FastAPI
- Pydantic
- Uvicorn

## Project Architecture

- Routes: HTTP endpoints
- Schemas: Request validation
- Services: Business logic
- Storage: Temporary data storage

## Setup

Create virtual environment:

python -m venv venv

Activate on Windows:

venv\Scripts\Activate.ps1

Install dependencies:

pip install -r requirements.txt

## Run Application

uvicorn app.main:app --reload

## API Endpoints

| Method | Endpoint | Description |
| POST | /api/v1/events | Create event |
| GET | /api/v1/events | Get all events |

## API Documentation

http://127.0.0.1:8000/docs

## Current Limitations

- Uses in-memory storage.
- Data disappears after application restart.
- No authentication yet.
- No database integration yet.

## Future Improvements

- MongoDB integration
- User authentication
- Event registration
- Seat availability management
- Unit and integration testing
- Docker support
- CI/CD automation
