import os
from pathlib import Path
from uuid import uuid4

import razorpay
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from razorpay.errors import BadRequestError, GatewayError, ServerError

load_dotenv(Path(__file__).parent.parent / ".env")

key_id = os.getenv("RAZORPAY_KEY_ID", "")
key_secret = os.getenv("RAZORPAY_KEY_SECRET", "")

if not key_id.startswith("rzp_test_") or not key_secret:
    raise RuntimeError("Configure Razorpay test credentials in .env")

client = razorpay.Client(auth=(key_id, key_secret))
app = FastAPI(title="Local Delivery Payment API")

@app.get("/health")
def health():
    return {"status" : "ok"}

@app.post("/payments/orders", status_code=201)
def create_payment_order():
    # Fixed demo amount: 100 rupees = 10,000 paise
    try:
        order = client.order.create({
            "amount": 10000,
            "currency": "INR",
            "receipt": f"demo_{uuid4().hex}",
        })
    except (BadRequestError, GatewayError, ServerError, requests.RequestException) as exc:
        raise HTTPException(
            status_code=502,
            detail="Razorpay order creation failed. Check test credentials and network,",
        ) from exc

    return {
        "order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "key_id": key_id,
    }       