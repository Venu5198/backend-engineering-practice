
import os
import logging

from logging.handlers import (
    RotatingFileHandler,
    TimedRotatingFileHandler
)

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# ==================================================
# 1. CREATE LOG DIRECTORY
# ==================================================

os.makedirs("logs", exist_ok=True)


# ==================================================
# 2. LOG FORMATTER
# ==================================================

formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)


# ==================================================
# 3. CREATE LOGGER
# ==================================================

logger = logging.getLogger("PaymentAPI")

logger.setLevel(logging.DEBUG)

logger.propagate = False


# ==================================================
# 4. FILE HANDLER
# ==================================================

file_handler = logging.FileHandler(
    "logs/payment.log",
    encoding="utf-8"
)

file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)


# ==================================================
# 5. ROTATING FILE HANDLER
# ==================================================

rotating_handler = RotatingFileHandler(
    "logs/payment_size.log",
    maxBytes=1024 * 1024,
    backupCount=3,
    encoding="utf-8"
)

rotating_handler.setLevel(logging.INFO)
rotating_handler.setFormatter(formatter)


# ==================================================
# 6. TIMED ROTATING FILE HANDLER
# ==================================================

timed_handler = TimedRotatingFileHandler(
    "logs/payment_daily.log",
    when="midnight",
    interval=1,
    backupCount=7,
    encoding="utf-8"
)

timed_handler.setLevel(logging.INFO)
timed_handler.setFormatter(formatter)


# ==================================================
# 7. ATTACH HANDLERS TO LOGGER
# ==================================================

if not logger.handlers:

    logger.addHandler(file_handler)
    logger.addHandler(rotating_handler)
    logger.addHandler(timed_handler)


# ==================================================
# 8. FASTAPI APPLICATION
# ==================================================

app = FastAPI(title="Payment API")


# ==================================================
# 9. REQUEST MODEL
# ==================================================

class PaymentRequest(BaseModel):

    customer_name: str

    phone: str

    amount: float = Field(gt=0)

    simulate_failure: bool = False


# ==================================================
# 10. PAYMENT PROCESSING
# ==================================================

@app.post("/payment")
def payment_processing(payment: PaymentRequest):

    masked_phone = "******" + payment.phone[-4:]

    logger.info(
        "Customer payment started | Customer=%s | Phone=%s | Amount=%.2f",
        payment.customer_name,
        masked_phone,
        payment.amount
    )

    try:

        # DEBUG
        logger.debug("Starting payment validation")

        # INFO
        logger.info("Payment validation successful")

        # WARNING
        if payment.amount > 50000:
            logger.warning("High value payment detected")

        # Simulate payment failure
        if payment.simulate_failure:
            raise ValueError("Payment gateway unavailable")

        logger.info("Payment successful")

        # Data pack activation
        logger.info("Data pack activation started")

        logger.info("Data pack activated successfully")

        return {
            "customer": payment.customer_name,
            "amount": payment.amount,
            "status": "success"
        }

    except ValueError:

        logger.exception("Payment processing failed")

        raise HTTPException(
            status_code=500,
            detail="Payment processing failed"
        )

    except Exception:

        logger.exception("Unexpected payment error")

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# ==================================================
# 11. ADDITIONAL LOGGING LEVEL DEMONSTRATION
# ==================================================

@app.get("/logging-demo")
def logging_demo():

    logger.debug("This is a DEBUG message")

    logger.info("This is an INFO message")

    logger.warning("This is a WARNING message")

    logger.error("This is an ERROR message")

    logger.critical("This is a CRITICAL message")

    return {
        "message": "All logging levels demonstrated"
    }


# ==================================================
# 12. HOME ENDPOINT
# ==================================================

@app.get("/")
def home():

    logger.info("Payment API home endpoint accessed")

    return {
        "message": "Payment API is running"
    }
