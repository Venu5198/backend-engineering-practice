from fastapi import FastAPI
from pydantic import BaseModel
from venu_calculator import add, subtract, multiply

app = FastAPI(title="Backend API - 8001")


class Calculation(BaseModel):
    a: float
    b: float
    operation: str


@app.get("/health")
def health():
    return {"status": "healthy", "port": 8001}


@app.post("/calculate")
def calculate(data: Calculation):
    operations = {
        "add": add,
        "subtract": subtract,
        "multiply": multiply,
    }

    if data.operation not in operations:
        return {"error": "Unsupported operation"}

    result = operations[data.operation](data.a, data.b)
    return {"port": 8001, "result": result}
