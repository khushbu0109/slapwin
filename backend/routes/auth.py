from fastapi import APIRouter, HTTPException, status

from backend.models.schemas import LoginRequest, SignupRequest, TokenResponse, UserResponse
from backend.services.airtable_service import AirtableService
from backend.services.auth_service import create_access_token, hash_password, verify_password


router = APIRouter()
airtable = AirtableService()


@router.post("/signup", response_model=TokenResponse)
def signup(payload: SignupRequest) -> TokenResponse:
    existing_user = airtable.get_user(payload.email)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    password_hash = hash_password(payload.password)
    airtable.create_user(payload.email, payload.phone, password_hash)
    airtable.track_event("signup", payload.email, {"source": "desktop_app"})
    token = create_access_token(payload.email)
    user = UserResponse(email=payload.email, phone=payload.phone, is_premium=False)
    return TokenResponse(access_token=token, user=user)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    user = airtable.get_user(payload.email)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    fields = user["fields"]
    if not verify_password(payload.password, fields["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    token = create_access_token(payload.email)
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            email=fields["email"],
            phone=fields["phone"],
            is_premium=bool(fields.get("is_premium", False)),
            premium_expires_at=fields.get("premium_expires_at"),
        ),
    )
