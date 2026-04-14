from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from backend.config import get_settings
from backend.models.schemas import HealthResponse
from backend.routes.auth import router as auth_router
from backend.routes.payment import router as payment_router
from backend.routes.user import router as user_router
from backend.services.airtable_service import AirtableService


settings = get_settings()
app = FastAPI(title="SlapWin Backend", version="1.0.0")
airtable = AirtableService()


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(payment_router)

static_dir = Path(__file__).resolve().parent / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        mock_payment=settings.enable_mock_payment,
        airtable_enabled=settings.airtable_enabled,
    )


@app.get("/checkout/{order_id}", response_class=HTMLResponse)
def checkout_page(order_id: str, email: str, phone: str, checkout_token: str = "", mock: str = "false") -> str:
    key_id = settings.razorpay_key_id or "mock_key_id"
    amount = settings.razorpay_plan_amount
    is_mock = mock.lower() == "true" or settings.enable_mock_payment or not settings.razorpay_enabled
    if is_mock:
        return f"""
        <html>
            <head><title>SlapWin Mock Payment</title></head>
            <body style="font-family: Arial; padding: 40px; background: #fff8ef;">
                <h2>SlapWin Premium Mock Payment</h2>
                <p>Email: {email}</p>
                <p>Phone: {phone}</p>
                <p>Amount: Rs. {amount / 100:.2f}</p>
                <form method="post" action="/static/mock_success.html" onsubmit="handlePayment(event)">
                    <button style="padding: 14px 22px; background: #FF7A00; color: white; border: none; border-radius: 8px; cursor: pointer;">
                        Simulate Successful Payment
                    </button>
                </form>
                <script>
                    async function handlePayment(event) {{
                        event.preventDefault();
                        const response = await fetch("/verify-payment", {{
                            method: "POST",
                            headers: {{
                                "Content-Type": "application/json"
                            }},
                            body: JSON.stringify({{
                                email: "{email}",
                                phone: "{phone}",
                                razorpay_order_id: "{order_id}",
                                razorpay_payment_id: "mock_payment_" + Date.now(),
                                razorpay_signature: "mock_signature",
                                checkout_token: "{checkout_token}",
                                payment_status: "paid"
                            }})
                        }});
                        const data = await response.json();
                        document.body.innerHTML = "<h2>" + (data.message || data.detail) + "</h2><p>You can now return to SlapWin.</p>";
                    }}
                </script>
            </body>
        </html>
        """
    return f"""
    <html>
        <head>
            <title>SlapWin Checkout</title>
            <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
        </head>
        <body style="font-family: Arial; padding: 40px; background: #fff8ef;">
            <h2>SlapWin Premium Checkout</h2>
            <button id="pay-button" style="padding: 14px 22px; background: #FF7A00; color: white; border: none; border-radius: 8px; cursor: pointer;">
                Pay Rs. {amount / 100:.2f}
            </button>
            <script>
                const options = {{
                    key: "{key_id}",
                    amount: "{amount}",
                    currency: "{settings.razorpay_currency}",
                    name: "SlapWin",
                    description: "SlapWin Premium Upgrade",
                    order_id: "{order_id}",
                    prefill: {{
                        email: "{email}",
                        contact: "{phone}"
                    }},
                    theme: {{
                        color: "#FF7A00"
                    }},
                    handler: async function (response) {{
                        const verifyResponse = await fetch("/verify-payment", {{
                            method: "POST",
                            headers: {{
                                "Content-Type": "application/json"
                            }},
                            body: JSON.stringify({{
                                email: "{email}",
                                phone: "{phone}",
                                razorpay_order_id: response.razorpay_order_id,
                                razorpay_payment_id: response.razorpay_payment_id,
                                razorpay_signature: response.razorpay_signature,
                                checkout_token: "{checkout_token}",
                                payment_status: "paid"
                            }})
                        }});
                        const data = await verifyResponse.json();
                        document.body.innerHTML = "<h2>" + (data.message || data.detail) + "</h2><p>You can now return to SlapWin.</p>";
                    }}
                }};
                const rzp = new Razorpay(options);
                document.getElementById("pay-button").onclick = function () {{
                    rzp.open();
                }};
            </script>
        </body>
    </html>
    """
