# E-commerce Backend

A backend application built using Python, FastAPI, and MongoDB. It contains two independently running services that communicate through REST APIs.

## Architecture

| Service | Port | Responsibility |
|---|---:|---|
| Product Service | 8001 | Product CRUD and stock management |
| Order Service | 8002 | Order creation, retrieval, and cancellation |
| MongoDB | 27017 | Persistent data storage |

The Order Service communicates with the Product Service to retrieve product information, reserve stock, and release stock when an order is cancelled.

## Technology Stack

- Python 3
- FastAPI
- MongoDB
- PyMongo AsyncMongoClient
- HTTPX
- Pydantic
- Uvicorn

## Project Structure

```text
ecommerce-backend/
|
|-- product-service/
|   |-- app/
|   |   |-- models/
|   |   |   |-- __init__.py
|   |   |   |-- product.py
|   |   |-- routes/
|   |   |   |-- __init__.py
|   |   |   |-- product_routes.py
|   |   |-- services/
|   |   |   |-- __init__.py
|   |   |   |-- product_service.py
|   |   |-- __init__.py
|   |   |-- database.py
|   |   |-- main.py
|   |-- requirements.txt
|
|-- order-service/
|   |-- app/
|   |   |-- models/
|   |   |   |-- __init__.py
|   |   |   |-- order.py
|   |   |-- routes/
|   |   |   |-- __init__.py
|   |   |   |-- order_routes.py
|   |   |-- services/
|   |   |   |-- __init__.py
|   |   |   |-- order_service.py
|   |   |-- __init__.py
|   |   |-- database.py
|   |   |-- main.py
|
|-- .gitignore
|-- README.md
|-- requirements.txt
```

## Prerequisites

- Python 3.10 or later
- MongoDB 7 or later
- Docker
- Git
- PowerShell or another terminal

## Installation

Clone the repository:

```powershell
git clone https://github.com/Venu5198/backend-engineering-practice.git
```

Navigate to the project:

```powershell
cd backend-engineering-practice/02-backend-development/ecommerce-backend
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## MongoDB Setup

Start MongoDB using Docker:

```powershell
docker run -d --name ecommerce-mongodb -p 27017:27017 mongo:8.0
```

If MongoDB is already running on port 27017, reuse that instance instead of creating another container.

The application connects using:

```text
mongodb://127.0.0.1:27017
```

Databases:

- `ecommerce_products`
- `ecommerce_orders`

## Running the Application

Both services must run in separate terminals.

### 1. Start Product Service

```powershell
cd product-service
uvicorn app.main:app --reload --port 8001
```

Swagger documentation:

http://127.0.0.1:8001/docs

### 2. Start Order Service

Open another terminal, activate the virtual environment, and navigate to the project:

```powershell
cd ecommerce-backend
.\venv\Scripts\Activate.ps1
cd order-service
uvicorn app.main:app --reload --port 8002
```

Swagger documentation:

http://127.0.0.1:8002/docs

## API Endpoints

### Product Management API

Base URL: `http://127.0.0.1:8001`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/products` | Create product |
| GET | `/products` | Retrieve all products |
| GET | `/products/{product_id}` | Retrieve product by ID |
| PUT | `/products/{product_id}` | Update product |
| DELETE | `/products/{product_id}` | Delete product |
| PATCH | `/products/{product_id}/stock` | Update stock |
| GET | `/products/{product_id}/availability` | Check stock availability |
| POST | `/products/{product_id}/stock/reserve` | Reserve stock |
| POST | `/products/{product_id}/stock/release` | Release stock |

### Order Management API

Base URL: `http://127.0.0.1:8002`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/orders` | Place an order |
| GET | `/orders` | Retrieve all orders |
| GET | `/orders/{order_id}` | Retrieve order by ID |
| PATCH | `/orders/{order_id}/cancel` | Cancel an order |

## Example Product Request

```json
{
  "name": "MacBook Air",
  "description": "Apple laptop",
  "sku": "LAP-001",
  "price": 85000,
  "stock": 10
}
```

## Example Order Request

Replace `YOUR_PRODUCT_ID` with an existing product ID.

```json
{
  "customer_name": "Venu",
  "customer_email": "venu@example.com",
  "items": [
    {
      "product_id": "YOUR_PRODUCT_ID",
      "quantity": 2
    }
  ]
}
```

## Business Logic

### Order Placement

1. Order Service receives customer and product details.
2. Order Service calls Product Service through HTTP.
3. Product Service checks available stock.
4. Product Service reserves the requested quantity.
5. Order Service calculates the total amount.
6. Order Service stores the order in MongoDB.

### Order Cancellation

1. Order Service retrieves the order.
2. It checks the current order status.
3. It requests Product Service to release the reserved stock.
4. It updates the order status to `cancelled`.

## Features

- Independent Product and Order services.
- REST API communication between services.
- MongoDB persistence.
- Product CRUD operations.
- Stock availability management.
- Atomic stock reservation.
- Order creation and retrieval.
- Order cancellation and stock restoration.
- API documentation through Swagger UI.

## Testing

Use Swagger UI to test the APIs:

- Product Service: http://127.0.0.1:8001/docs
- Order Service: http://127.0.0.1:8002/docs

Verified scenarios:

- Product creation and retrieval.
- Order placement.
- Stock deduction after order placement.
- Order cancellation.
- Stock restoration after cancellation.
- Rejection of orders when requested stock is unavailable.

## Important Note

This is a backend learning project demonstrating REST-based microservice communication and MongoDB integration. It is not a production-ready distributed transaction implementation.

## Author

K Venu

GitHub: https://github.com/Venu5198