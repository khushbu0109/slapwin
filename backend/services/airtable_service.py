from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import requests

from backend.config import get_settings


class AirtableService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.local_store = Path(__file__).resolve().parents[2] / "backend" / "local_store"
        self.local_store.mkdir(parents=True, exist_ok=True)
        self.users_file = self.local_store / "users.json"
        self.payments_file = self.local_store / "payments.json"
        self.analytics_file = self.local_store / "analytics.json"

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.settings.airtable_token}",
            "Content-Type": "application/json",
        }

    def _table_url(self, table_name: str) -> str:
        return f"https://api.airtable.com/v0/{self.settings.airtable_base_id}/{table_name}"

    def _append_local(self, file_path: Path, record: Dict[str, Any]) -> None:
        rows = []
        if file_path.exists():
            rows = json.loads(file_path.read_text(encoding="utf-8"))
        rows.append(record)
        file_path.write_text(json.dumps(rows, indent=2), encoding="utf-8")

    def _load_local(self, file_path: Path) -> list[Dict[str, Any]]:
        if not file_path.exists():
            return []
        return json.loads(file_path.read_text(encoding="utf-8"))

    @staticmethod
    def _safe_formula_value(value: str) -> str:
        return value.replace("'", "\\'")

    def create_user(self, email: str, phone: str, password_hash: str, is_premium: bool = False) -> None:
        record = {
            "email": email,
            "phone": phone,
            "password_hash": password_hash,
            "is_premium": is_premium,
            "premium_expires_at": "",
            "created_at": datetime.utcnow().isoformat(),
        }
        if self.settings.airtable_enabled:
            response = requests.post(
                self._table_url(self.settings.airtable_users_table),
                headers=self._headers(),
                json={"records": [{"fields": record}]},
                timeout=20,
            )
            response.raise_for_status()
        else:
            self._append_local(self.users_file, record)

    def get_user(self, email: str) -> Optional[Dict[str, Any]]:
        if self.settings.airtable_enabled:
            formula = f"{{email}}='{self._safe_formula_value(email)}'"
            response = requests.get(
                self._table_url(self.settings.airtable_users_table),
                headers=self._headers(),
                params={"filterByFormula": formula, "maxRecords": 1},
                timeout=20,
            )
            response.raise_for_status()
            records = response.json().get("records", [])
            if not records:
                return None
            return records[0]
        for row in self._load_local(self.users_file):
            if row["email"].lower() == email.lower():
                return {"id": row["email"], "fields": row}
        return None

    def update_user_premium(self, email: str, is_premium: bool, premium_expires_at: str = "") -> None:
        user = self.get_user(email)
        if not user:
            raise ValueError("User not found")
        if self.settings.airtable_enabled:
            record_id = user["id"]
            response = requests.patch(
                f"{self._table_url(self.settings.airtable_users_table)}/{record_id}",
                headers=self._headers(),
                json={"fields": {"is_premium": is_premium, "premium_expires_at": premium_expires_at}},
                timeout=20,
            )
            response.raise_for_status()
            return
        rows = self._load_local(self.users_file)
        for row in rows:
            if row["email"].lower() == email.lower():
                row["is_premium"] = is_premium
                row["premium_expires_at"] = premium_expires_at
        self.users_file.write_text(json.dumps(rows, indent=2), encoding="utf-8")

    def create_payment(self, user_email: str, amount: int, status: str, payment_id: str, order_id: str) -> None:
        record = {
            "user_email": user_email,
            "amount": amount,
            "status": status,
            "payment_id": payment_id,
            "order_id": order_id,
            "created_at": datetime.utcnow().isoformat(),
        }
        if self.settings.airtable_enabled:
            response = requests.post(
                self._table_url(self.settings.airtable_payments_table),
                headers=self._headers(),
                json={"records": [{"fields": record}]},
                timeout=20,
            )
            response.raise_for_status()
        else:
            self._append_local(self.payments_file, record)

    def track_event(self, event_name: str, user_email: Optional[str] = None, metadata: Optional[dict] = None) -> None:
        record = {
            "event_name": event_name,
            "user_email": user_email or "",
            "metadata": json.dumps(metadata or {}),
            "created_at": datetime.utcnow().isoformat(),
        }
        if self.settings.airtable_enabled:
            response = requests.post(
                self._table_url(self.settings.airtable_analytics_table),
                headers=self._headers(),
                json={"records": [{"fields": record}]},
                timeout=20,
            )
            response.raise_for_status()
        else:
            self._append_local(self.analytics_file, record)
