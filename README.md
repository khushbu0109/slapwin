<<<<<<< HEAD
# slapwin
=======
# SlapWin

SlapWin is a Windows desktop app that listens to your microphone and plays a funny sound when you clap, tap, or lightly slap your laptop desk area. It includes a FastAPI backend, Airtable storage, and Razorpay premium upgrade support.

This project is beginner-friendly. You can run it in mock mode first, which means you can test the full app flow on your own computer before connecting Airtable or real Razorpay payments.

## 1. What You Are Building

SlapWin has two parts:

1. `desktop_app/` is the Windows app made with PyQt5.
2. `backend/` is the FastAPI server that handles login, payment orders, payment verification, and Airtable saving.

## 2. Folder Structure

```text
SlapWin/
|-- desktop_app/
|   |-- main.py
|   |-- config.py
|   |-- ui/
|   |   |-- main_window.py
|   |   `-- styles.py
|   |-- utils/
|   |   |-- api_client.py
|   |   |-- app_state.py
|   |   |-- audio_detector.py
|   |   |-- audio_player.py
|   |   |-- sound_library.py
|   |   `-- system_tray.py
|   |-- sounds/
|   |   |-- free/
|   |   |-- premium/
|   |   `-- README.md
|   |-- assets/
|   |   `-- README.md
|   `-- data/
|-- backend/
|   |-- main.py
|   |-- config.py
|   |-- models/
|   |   `-- schemas.py
|   |-- routes/
|   |   |-- auth.py
|   |   |-- payment.py
|   |   `-- user.py
|   |-- services/
|   |   |-- airtable_service.py
|   |   |-- auth_service.py
|   |   |-- email_service.py
|   |   `-- payment_service.py
|   |-- local_store/
|   `-- static/
|-- .env.example
|-- requirements.txt
`-- README.md
```

## 3. Important Features

### Desktop App

- microphone clap/slap detection
- low-latency playback
- ON/OFF listening toggle
- sound dropdown
- sensitivity slider
- volume slider
- system tray support
- background listening when window is closed
- free and premium feature gating
- custom sound upload for premium users

### Backend

- `POST /signup`
- `POST /login`
- `GET /verify-user`
- `POST /create-order`
- `POST /verify-payment`
- JWT authentication
- Airtable support
- Razorpay support
- mock payment mode for safe testing
- mock email mode for safe testing

## 4. What Each Main File Does

- `desktop_app/main.py`: starts the app window
- `desktop_app/config.py`: desktop settings and local storage paths
- `desktop_app/ui/main_window.py`: main interface, tray, upgrade flow, and sound controls
- `desktop_app/ui/styles.py`: UI colors and styles
- `desktop_app/utils/audio_detector.py`: microphone listening and threshold detection
- `desktop_app/utils/audio_player.py`: plays `.wav` sound files
- `desktop_app/utils/api_client.py`: sends requests to the backend
- `desktop_app/utils/app_state.py`: remembers settings like premium status and selected sound
- `desktop_app/utils/sound_library.py`: loads free, premium, and custom sounds
- `backend/main.py`: starts FastAPI and serves checkout page
- `backend/routes/auth.py`: signup and login
- `backend/routes/user.py`: user verification
- `backend/routes/payment.py`: payment order creation and payment verification
- `backend/services/airtable_service.py`: Airtable and local JSON storage
- `backend/services/payment_service.py`: Razorpay order creation and signature checks
- `backend/services/email_service.py`: mock or real email confirmation

## 5. Install Python

1. Open [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)
2. Download Python 3.11 or newer
3. Run the installer
4. Tick the box that says **Add Python to PATH**
5. Click **Install Now**

Test Python:

```powershell
python --version
```

## 6. Install Project Dependencies

```powershell
cd C:\slap_win
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## 7. Create the `.env` File

```powershell
Copy-Item .env.example .env
```

For your first test, keep these values:

```env
ENABLE_MOCK_PAYMENT=true
ENABLE_MOCK_EMAIL=true
DESKTOP_API_URL=http://127.0.0.1:8000
APP_BASE_URL=http://127.0.0.1:8000
```

This lets you test everything without connecting live services yet.

## 8. Run the Backend

```powershell
uvicorn backend.main:app --reload
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000). You should see a small JSON health response.

## 9. Run the Desktop App

Open another PowerShell window:

```powershell
cd C:\slap_win
.\.venv\Scripts\activate
python -m desktop_app.main
```

When the app opens:

1. Choose a sound
2. Clap or tap near your laptop microphone
3. Adjust sensitivity if needed
4. Close the window and notice the app stays alive in the tray

## 10. Free vs Premium

### Free Version

- 5 built-in sounds
- limited usage

### Premium Version

- premium sound library structure with 100+ sample slots
- unlimited usage
- custom sound upload
- premium status stored in backend

The free limit is controlled in `desktop_app/config.py`.

## 11. Razorpay Setup Step by Step

### Create account

1. Go to [https://razorpay.com](https://razorpay.com)
2. Create your account
3. Complete the business details Razorpay asks for

### Enable test mode

1. Sign in to Razorpay dashboard
2. Switch to **Test Mode**

### Get API keys

1. Open **Settings**
2. Open **API Keys**
3. Generate a **Test Key**
4. Copy `Key ID` and `Key Secret`

### Add to `.env`

```env
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxx
ENABLE_MOCK_PAYMENT=false
```

### Payment flow in this app

1. User clicks `Upgrade`
2. User enters email, phone, and password
3. Backend creates a Razorpay order
4. Desktop app opens payment page in browser
5. User completes payment
6. Backend verifies payment signature
7. Backend stores payment and unlocks premium

## 12. Airtable Setup Step by Step

### Create base

1. Go to [https://airtable.com](https://airtable.com)
2. Create a base named `SlapWin`

### Create table 1: `Users`

Create these columns:

- `email`
- `phone`
- `password_hash`
- `is_premium`
- `premium_expires_at`
- `created_at`

### Create table 2: `Payments`

Create these columns:

- `user_email`
- `amount`
- `status`
- `payment_id`
- `order_id`
- `created_at`

### Create table 3: `Analytics`

Create these columns:

- `event_name`
- `user_email`
- `metadata`
- `created_at`

### Get Airtable token and Base ID

1. Open Airtable developer settings
2. Create a personal access token
3. Give it record read and write access
4. Copy the token
5. Copy your Base ID from Airtable API docs

### Add to `.env`

```env
AIRTABLE_TOKEN=pat_xxxxxxxxxx
AIRTABLE_BASE_ID=app_xxxxxxxxxx
AIRTABLE_USERS_TABLE=Users
AIRTABLE_PAYMENTS_TABLE=Payments
AIRTABLE_ANALYTICS_TABLE=Analytics
```

If Airtable is not configured, the backend falls back to local JSON files in `backend/local_store/`.

## 13. Email Confirmation

### Easiest option

Leave this enabled:

```env
ENABLE_MOCK_EMAIL=true
```

Then confirmation messages are saved as text files inside `backend/local_store/outbox/`.

### Real email option

```env
ENABLE_MOCK_EMAIL=false
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@example.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=your-email@example.com
SMTP_USE_TLS=true
```

## 14. Analytics

This project tracks:

- app installs
- sound triggers
- premium upgrades

The desktop app saves local analytics in the user AppData folder. The backend can store upgrade analytics in Airtable.

## 15. Convert the App to `.exe`

```powershell
pyinstaller --noconfirm --windowed --name SlapWin --add-data "desktop_app\\sounds;desktop_app\\sounds" --add-data "desktop_app\\assets;desktop_app\\assets" desktop_app\main.py
```

Your built app will appear in `dist\SlapWin\`.

## 16. Deploy the Backend on Render or Railway

Example Render setup:

Build command:

```text
pip install -r requirements.txt
```

Start command:

```text
uvicorn backend.main:app --host 0.0.0.0 --port 10000
```

After deployment, update:

```env
DESKTOP_API_URL=https://your-backend-url.onrender.com
APP_BASE_URL=https://your-backend-url.onrender.com
```

## 17. Beginner Testing Checklist

1. Start backend
2. Start desktop app
3. Test listening ON/OFF
4. Test sound dropdown
5. Test sensitivity slider
6. Test tray behavior
7. Test mock signup
8. Test mock upgrade
9. Confirm premium unlocks
10. Upload a custom WAV file

## 18. API Summary

- `POST /signup`: creates a user and returns JWT
- `POST /login`: logs in the user and returns JWT
- `GET /verify-user`: checks premium status
- `POST /create-order`: creates Razorpay or mock order
- `POST /verify-payment`: verifies payment and unlocks premium

## 19. Safest Order for Beginners

1. Run in mock mode first
2. Make sure the app and backend work locally
3. Connect Airtable
4. Connect Razorpay test mode
5. Build the `.exe`
6. Move to live mode only after test mode works
>>>>>>> cad5789 (Initial SlapWin app)
