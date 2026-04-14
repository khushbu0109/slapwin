from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status

from backend.models.schemas import CreateOrderRequest, CreateOrderResponse, GenericMessage, VerifyPaymentRequest
from backend.routes.user import get_current_user
from backend.services.airtable_service import AirtableService
from backend.services.auth_service import create_checkout_token, decode_access_token, decode_checkout_token
from backend.services.email_service import EmailService
from backend.services.payment_service import PaymentService


router = APIRouter()
airtable = AirtableService()
payments = PaymentService()
email_service = EmailService()


@router.post("/create-order", response_model=CreateOrderResponse)
def create_order(payload: CreateOrderRequest, user_email: str = Depends(get_current_user)) -> CreateOrderResponse:
    if payload.email.lower() != user_email.lower():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Email mismatch")
    existing_user = airtable.get_user(payload.email)
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    order = payments.create_order(payload.email, payload.phone)
    checkout_token = create_checkout_token(payload.email, order["id"])
    airtable.track_event("create_order", payload.email, {"order_id": order["id"]})
    return CreateOrderResponse(
        order_id=order["id"],
        amount=order["amount"],
        currency=order["currency"],
        key_id=payments.settings.razorpay_key_id or "mock_key_id",
        checkout_url=order["checkout_url"],
        checkout_token=checkout_token,
        mock_mode=order["mock_mode"],
    )


@router.post("/verify-payment", response_model=GenericMessage)
def verify_payment(
    payload: VerifyPaymentRequest,
    authorization: Annotated[str | None, Header()] = None,
) -> GenericMessage:
    user_email = None
    if authorization and authorization.lower().startswith("bearer "):
        user_email = decode_access_token(authorization.split(" ", 1)[1])
    if not user_email and payload.checkout_token:
        checkout_payload = decode_checkout_token(payload.checkout_token)
        if checkout_payload and checkout_payload.get("order_id") == payload.razorpay_order_id:
            user_email = checkout_payload.get("sub")
    if not user_email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid token")
    if payload.email.lower() != user_email.lower():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Email mismatch")
    is_valid = payments.verify_signature(
        payload.razorpay_order_id,
        payload.razorpay_payment_id,
        payload.razorpay_signature,
    )
    if not is_valid:
        airtable.create_payment(
            payload.email,
            payments.settings.razorpay_plan_amount,
            "failed",
            payload.razorpay_payment_id,
            payload.razorpay_order_id,
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment verification failed")
    airtable.create_payment(
        payload.email,
        payments.settings.razorpay_plan_amount,
        payload.payment_status,
        payload.razorpay_payment_id,
        payload.razorpay_order_id,
    )
    airtable.update_user_premium(payload.email, True, "lifetime")
    airtable.track_event("premium_upgrade", payload.email, {"payment_id": payload.razorpay_payment_id})
    email_service.send_payment_confirmation(payload.email, payload.razorpay_payment_id)
    return GenericMessage(message="Payment verified and premium unlocked")
