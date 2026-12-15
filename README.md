# Event Management Backend API

A RESTful backend application built with **Python, FastAPI, and MongoDB**. This project implements event management, user authentication, role-based access control, event registration, seat availability management, and automated API testing.

## Features

### Event Management
- Create, retrieve, update, and delete events.
- Validate event information using Pydantic.
- Generate unique event IDs.
- Track total seats and confirmed registrations.
- Prevent event capacity from being reduced below confirmed registrations.

### Authentication and Authorization
- User registration and login.
- Password hashing using Argon2.
- JWT access and refresh tokens.
- Refresh token rotation.
- Logout and refresh token revocation.
- Role-based access control (RBAC).
- Protected user and admin endpoints.

### Event Registration
- Authenticated users can register for events.
- Users can view their registrations.
- Users can cancel active registrations.
- Prevent duplicate registrations.
- Reject registrations when an event is full.
- Release a seat when a registration is cancelled.
- Use atomic MongoDB updates to prevent concurrent registrations from exceeding event capacity.
- Enforce unique user-event registration records using a compound MongoDB index.

### Automated Testing
- Unit and integration tests using pytest.
- FastAPI TestClient for API testing.
- Isolated MongoDB test database.
- Tests for authentication, authorization, event CRUD, registration, cancellation, and capacity management.
- Concurrent registration testing.

**Latest test result:** 39 passed.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| API Framework | FastAPI |
| Database | MongoDB |
| Database Driver | PyMongo Async |
| Data Validation | Pydantic |
| Authentication | JWT |
| Password Hashing | Argon2 |
| ASGI Server | Uvicorn |
| Testing | Pytest |
| API Documentation | Swagger UI / OpenAPI |
| Version Control | Git and GitHub |

## Project Structure

```text
event-management-api/
│
├── app/
│   ├── database/
│   │   └── mongodb.py
│   │
│   ├── routes/
│   │   ├── event_routes.py
│   │   ├── registration_routes.py
│   │   ├── auth_routes.py
│   │   ├── user_routes.py
│   │   └── admin_routes.py
│   │
│   ├── schemas/
│   │   ├── event_schema.py
│   │   └── registration_schema.py
│   │
│   ├── services/
│   │   ├── event_service.py
│   │   ├── registration_service.py
│   │   └── auth_dependency.py
│   │
│   ├── storage/
│   │   ├── event_storage.py
│   │   └── registration_storage.py
│   │
│   ├── config.py
│   └── main.py
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_events.py
│   └── test_registrations.py
│
├── pytest.ini
├── requirements.txt
└── README.md
```

## Architecture

The application follows a layered architecture:

| Layer | Responsibility |
|---|---|
| Routes | Handle HTTP requests and responses |
| Schemas | Validate request and response data |
| Services | Implement application business logic |
| Storage | Execute database operations |
| Database | Manage MongoDB connections and collections |

Request flow:

```text
Client
  |
  v
FastAPI Routes
  |
  v
Pydantic Validation
  |
  v
Service Layer
  |
  v
Storage Layer
  |
  v
MongoDB
```

## Prerequisites

- Python 3.12 or later
- MongoDB running locally or an accessible MongoDB instance
- Git
- PowerShell, terminal, or command prompt

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/Venu5198/backend-engineering-practice.git
```

### 2. Navigate to the project

```powershell
cd backend-engineering-practice/02-backend-development/event-management-api
```

### 3. Create a virtual environment

```powershell
python -m venv venv
```

### 4. Activate the virtual environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 6. Configure MongoDB

Configure the MongoDB settings expected by `app/config.py`:

- `MONGODB_URI`
- `MONGODB_DATABASE`
- `MONGODB_TEST_DATABASE`
- `MONGODB_COLLECTION`

Use a separate database for automated tests. Do not commit database credentials or secret keys.

### 7. Start the application

```powershell
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## API Documentation

FastAPI automatically generates interactive API documentation.

| Documentation | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |

## API Endpoints

### Events

Base path: `/api/v1/events`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/events` | Create an event |
| GET | `/api/v1/events` | Retrieve all events |
| GET | `/api/v1/events/{event_id}` | Retrieve an event |
| PUT | `/api/v1/events/{event_id}` | Replace an event |
| PATCH | `/api/v1/events/{event_id}` | Partially update an event |
| DELETE | `/api/v1/events/{event_id}` | Delete an event |

### Authentication

Base path: `/api/v1/auth`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Register a user |
| POST | `/api/v1/auth/login` | Authenticate a user |

Refresh token and logout operations are also implemented. Refer to Swagger UI for their exact paths and request formats.

### Event Registrations

Base path: `/api/v1/registrations`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/registrations` | Register for an event |
| GET | `/api/v1/registrations/me` | List current user's registrations |
| DELETE | `/api/v1/registrations/{event_id}` | Cancel a registration |

Registration endpoints require a valid access token.

## Event Registration Logic

The registration system maintains:

- `total_seats`: Maximum event capacity.
- `registered_count`: Number of confirmed registrations.

Seat reservation uses an atomic MongoDB conditional update. This prevents multiple concurrent requests from reserving more seats than the event allows.

A unique compound index on `user_id` and `event_id` prevents duplicate registration records.

**Current behavior:** A cancelled registration remains in the database. The same user cannot register again for that event under the current unique-index policy.

**Transaction limitation:** Registration status changes and seat-count updates during cancellation are separate database operations. Full transactional consistency across those operations requires MongoDB transactions on a replica set.

## Running Tests

Run the complete test suite:

```powershell
python -m pytest -v
```

Run individual test modules:

```powershell
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_events.py -v
python -m pytest tests/test_registrations.py -v
```

Run the concurrent registration test:

```powershell
python -m pytest tests/test_registrations.py::test_concurrent_registrations_do_not_exceed_capacity -v
```

### Test Coverage

| Area | Coverage |
|---|---|
| Authentication | Registration, login, token validation, refresh, logout |
| Authorization | User and admin access control |
| Events | CRUD operations and input validation |
| Registrations | Registration, duplicate prevention, listing and cancellation |
| Capacity | Full-event rejection and capacity update validation |
| Concurrency | Simultaneous registration requests |

Latest verified result: **39 passed**.

## Current Limitations

- Cancellation does not yet use a MongoDB transaction.
- Re-registration after cancellation is not supported.
- Automated tests require a running MongoDB instance.
- Docker packaging and CI/CD automation are not yet documented as part of this project.

## Future Improvements

- MongoDB transaction support for registration and cancellation.
- Safe re-registration after cancellation.
- Docker and Docker Compose setup.
- Automated CI pipeline with GitHub Actions.
- API integration and security testing.
- Structured logging and monitoring.
- Deployment and production configuration.

## Learning Objectives

This project is part of a hands-on backend engineering practice roadmap.

It covers:

- Python backend development.
- REST API design.
- FastAPI application architecture.
- MongoDB integration and asynchronous database operations.
- Authentication and authorization.
- Database indexes and atomic updates.
- Concurrency handling.
- Automated testing and Git workflows.

## Repository

[GitHub: backend-engineering-practice](https://github.com/Venu5198/backend-engineering-practice)

---

**Author:** K. Venu  
**Focus:** Backend Development | Python | FastAPI | MongoDB
