from __future__ import annotations

import hmac
import secrets
from hashlib import sha256
from urllib.parse import urlencode

import razorpay

from backend.config import get_settings


class PaymentService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = None
        if self.settings.razorpay_enabled:
            self.client = razorpay.Client(
                auth=(self.settings.razorpay_key_id, self.settings.razorpay_key_secret)
            )

    def create_order(self, email: str, phone: str) -> dict:
        amount = self.settings.razorpay_plan_amount
        currency = self.settings.razorpay_currency
        if self.settings.enable_mock_payment or not self.client:
            order_id = f"mock_order_{secrets.token_hex(8)}"
            query = urlencode({"email": email, "phone": phone, "mock": "true"})
            checkout_url = f"{self.settings.app_base_url}/checkout/{order_id}?{query}"
            return {
                "id": order_id,
                "amount": amount,
                "currency": currency,
                "checkout_url": checkout_url,
                "mock_mode": True,
            }
        order = self.client.order.create(
            {
                "amount": amount,
                "currency": currency,
                "payment_capture": 1,
                "notes": {"email": email, "phone": phone, "product": "SlapWin Premium"},
            }
        )
        query = urlencode({"email": email, "phone": phone})
        checkout_url = f"{self.settings.app_base_url}/checkout/{order['id']}?{query}"
        return {
            "id": order["id"],
            "amount": order["amount"],
            "currency": order["currency"],
            "checkout_url": checkout_url,
            "mock_mode": False,
        }

    def verify_signature(self, order_id: str, payment_id: str, signature: str | None) -> bool:
        if self.settings.enable_mock_payment or not self.client:
            return True
        if not signature:
            return False
        payload = f"{order_id}|{payment_id}".encode("utf-8")
        generated_signature = hmac.new(
            self.settings.razorpay_key_secret.encode("utf-8"),
            payload,
            sha256,
        ).hexdigest()
        return hmac.compare_digest(generated_signature, signature)
