import os
from functools import lru_cache

from dotenv import load_dotenv


load_dotenv()


class Settings:
    app_name: str = os.getenv("DESKTOP_APP_NAME", "SlapWin")
    jwt_secret: str = os.getenv("JWT_SECRET", "change-me")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "43200"))
    desktop_api_url: str = os.getenv("DESKTOP_API_URL", "http://127.0.0.1:8000")
    airtable_token: str = os.getenv("AIRTABLE_TOKEN", "")
    airtable_base_id: str = os.getenv("AIRTABLE_BASE_ID", "")
    airtable_users_table: str = os.getenv("AIRTABLE_USERS_TABLE", "Users")
    airtable_payments_table: str = os.getenv("AIRTABLE_PAYMENTS_TABLE", "Payments")
    airtable_analytics_table: str = os.getenv("AIRTABLE_ANALYTICS_TABLE", "Analytics")
    razorpay_key_id: str = os.getenv("RAZORPAY_KEY_ID", "")
    razorpay_key_secret: str = os.getenv("RAZORPAY_KEY_SECRET", "")
    razorpay_plan_amount: int = int(os.getenv("RAZORPAY_PLAN_AMOUNT", "35000"))
    razorpay_currency: str = os.getenv("RAZORPAY_CURRENCY", "INR")
    app_base_url: str = os.getenv("APP_BASE_URL", "http://127.0.0.1:8000")
    enable_mock_payment: bool = os.getenv("ENABLE_MOCK_PAYMENT", "true").lower() == "true"
    enable_mock_email: bool = os.getenv("ENABLE_MOCK_EMAIL", "true").lower() == "true"
    email_from: str = os.getenv("EMAIL_FROM", "no-reply@slapwin.local")
    smtp_host: str = os.getenv("SMTP_HOST", "")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_username: str = os.getenv("SMTP_USERNAME", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    smtp_use_tls: bool = os.getenv("SMTP_USE_TLS", "true").lower() == "true"

    @staticmethod
    def _is_real_value(value: str) -> bool:
        cleaned = (value or "").strip()
        if not cleaned:
            return False
        placeholder_markers = [
            "your_",
            "_here",
            "change-this",
            "change-me",
            "example.com",
            "pat_",
            "app_",
            "rzp_test_your",
        ]
        lowered = cleaned.lower()
        return not any(marker in lowered for marker in placeholder_markers)

    @property
    def airtable_enabled(self) -> bool:
        return self._is_real_value(self.airtable_token) and self._is_real_value(self.airtable_base_id)

    @property
    def razorpay_enabled(self) -> bool:
        return self._is_real_value(self.razorpay_key_id) and self._is_real_value(self.razorpay_key_secret)

    @property
    def smtp_enabled(self) -> bool:
        return (
            self._is_real_value(self.smtp_host)
            and self._is_real_value(self.smtp_username)
            and self._is_real_value(self.smtp_password)
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
