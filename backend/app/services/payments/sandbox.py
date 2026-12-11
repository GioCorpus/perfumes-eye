"""Sandbox payment provider."""

import uuid
from datetime import UTC, datetime
from typing import Any
from urllib.parse import urlencode

from app.models.order import PaymentProvider
from app.services.payments.base import (
    BasePaymentProvider,
    CheckoutSession,
    PaymentStatusResult,
    WebhookEvent,
)


class SandboxPaymentProvider(BasePaymentProvider):
    def __init__(self) -> None:
        self._payments: dict[str, dict[str, Any]] = {}
        self._webhook_events: list[dict[str, Any]] = []

    @property
    def provider(self) -> PaymentProvider:
        return PaymentProvider.SANDBOX

    def create_checkout(
        self,
        order_id,
        amount_mxn,
        currency,
        success_url,
        failure_url,
        pending_url,
        items,
        customer_email,
        customer_name,
        metadata=None,
    ):
        self._validate_amount(amount_mxn, currency)
        external_payment_id = f"sandbox_{uuid.uuid4().hex[:16]}"
        base_url = "http://localhost:5173/checkout/sandbox"
        params = {
            "payment_id": external_payment_id,
            "order_id": str(order_id),
            "amount": str(amount_mxn),
            "currency": currency,
            "success_url": success_url,
            "failure_url": failure_url,
            "pending_url": pending_url,
        }
        checkout_url = f"{base_url}?{urlencode(params)}"
        now = datetime.now(UTC).isoformat()
        expires_at = datetime.fromtimestamp(
            datetime.now(UTC).timestamp() + 3600, tz=UTC
        ).isoformat()
        self._payments[external_payment_id] = {
            "order_id": order_id,
            "amount_mxn": amount_mxn,
            "currency": currency,
            "status": "pending",
            "external_payment_id": external_payment_id,
            "created_at": now,
            "updated_at": now,
            "paid_at": None,
            "failure_reason": None,
            "payment_method": None,
            "metadata": metadata or {},
            "items": items,
            "customer_email": customer_email,
            "customer_name": customer_name,
            "expires_at": expires_at,
        }
        return CheckoutSession(
            checkout_url=checkout_url,
            external_payment_id=external_payment_id,
            expires_at=expires_at,
            metadata={"sandbox": True, "order_id": order_id},
        )

    def get_payment_status(self, external_payment_id):
        payment = self._payments.get(external_payment_id)
        if not payment:
            raise ValueError(f"Payment not found: {external_payment_id}")
        return PaymentStatusResult(
            status=payment["status"],
            external_payment_id=external_payment_id,
            amount_mxn=payment["amount_mxn"],
            currency=payment["currency"],
            payment_method=payment["payment_method"],
            paid_at=payment["paid_at"],
            failure_reason=payment["failure_reason"],
            raw_data=payment,
        )

    def parse_webhook(self, payload, headers=None):
        event_type = payload.get("event_type", "payment.unknown")
        payment_id = payload.get("payment_id")
        order_id = payload.get("order_id")
        amount_mxn = payload.get("amount_mxn", 0)
        currency = payload.get("currency", "MXN")
        status = payload.get("status", "pending")
        external_event_id = payload.get("external_event_id", f"evt_{uuid.uuid4().hex[:16]}")
        return WebhookEvent(
            external_event_id=external_event_id,
            event_type=event_type,
            payment_id=payment_id,
            order_id=order_id,
            amount_mxn=amount_mxn,
            currency=currency,
            status=status,
            raw_payload=payload,
        )

    def verify_webhook_signature(self, payload, headers):
        return True

    def simulate_payment_approved(self, external_payment_id, payment_method="card"):
        payment = self._payments.get(external_payment_id)
        if not payment:
            raise ValueError(f"Payment not found: {external_payment_id}")
        now = datetime.now(UTC).isoformat()
        payment["status"] = "succeeded"
        payment["paid_at"] = now
        payment["payment_method"] = payment_method
        payment["updated_at"] = now
        self._webhook_events.append(
            {
                "external_event_id": f"evt_{uuid.uuid4().hex[:16]}",
                "event_type": "payment.approved",
                "payment_id": external_payment_id,
                "order_id": payment["order_id"],
                "amount_mxn": payment["amount_mxn"],
                "currency": payment["currency"],
                "status": "succeeded",
                "raw_payload": {**payment, "status": "succeeded"},
            }
        )

    def simulate_payment_rejected(self, external_payment_id, reason="card_declined"):
        payment = self._payments.get(external_payment_id)
        if not payment:
            raise ValueError(f"Payment not found: {external_payment_id}")
        now = datetime.now(UTC).isoformat()
        payment["status"] = "failed"
        payment["failure_reason"] = reason
        payment["updated_at"] = now
        self._webhook_events.append(
            {
                "external_event_id": f"evt_{uuid.uuid4().hex[:16]}",
                "event_type": "payment.rejected",
                "payment_id": external_payment_id,
                "order_id": payment["order_id"],
                "amount_mxn": payment["amount_mxn"],
                "currency": payment["currency"],
                "status": "failed",
                "raw_payload": {**payment, "status": "failed", "failure_reason": reason},
            }
        )

    def simulate_payment_pending(self, external_payment_id):
        payment = self._payments.get(external_payment_id)
        if not payment:
            raise ValueError(f"Payment not found: {external_payment_id}")
        now = datetime.now(UTC).isoformat()
        payment["status"] = "pending"
        payment["updated_at"] = now
        self._webhook_events.append(
            {
                "external_event_id": f"evt_{uuid.uuid4().hex[:16]}",
                "event_type": "payment.pending",
                "payment_id": external_payment_id,
                "order_id": payment["order_id"],
                "amount_mxn": payment["amount_mxn"],
                "currency": payment["currency"],
                "status": "pending",
                "raw_payload": {**payment, "status": "pending"},
            }
        )

    def get_webhook_events(self):
        return self._webhook_events.copy()

    def clear(self):
        self._payments.clear()
        self._webhook_events.clear()

    def get_payment(self, external_payment_id):
        return self._payments.get(external_payment_id)
