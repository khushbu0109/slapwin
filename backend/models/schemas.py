from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    email: EmailStr
    phone: str = Field(min_length=8, max_length=20)
    password: str = Field(min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserResponse(BaseModel):
    email: EmailStr
    phone: str
    is_premium: bool = False
    premium_expires_at: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class CreateOrderRequest(BaseModel):
    email: EmailStr
    phone: str = Field(min_length=8, max_length=20)


class CreateOrderResponse(BaseModel):
    order_id: str
    amount: int
    currency: str
    key_id: str
    checkout_url: str
    checkout_token: str
    mock_mode: bool = False


class VerifyPaymentRequest(BaseModel):
    email: EmailStr
    phone: str
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: Optional[str] = None
    checkout_token: Optional[str] = None
    payment_status: str = "paid"


class GenericMessage(BaseModel):
    message: str


class PaymentRecord(BaseModel):
    user_email: EmailStr
    amount: int
    status: str
    payment_id: str
    order_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AnalyticsEvent(BaseModel):
    event_name: str
    user_email: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    status: str
    app: str
    mock_payment: bool
    airtable_enabled: bool
