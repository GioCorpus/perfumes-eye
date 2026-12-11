"""
Base protocol/interface for payment providers.

All payment providers (Mercado Pago, Conekta, Sandbox) must implement this interface.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol

from app.models.order import PaymentProvider


@dataclass(frozen=True)
class CheckoutSession:
    checkout_url: str
    external_payment_id: str
    expires_at: str
    metadata: dict | None = None


@dataclass(frozen=True)
class PaymentStatusResult:
    status: str
    external_payment_id: str
    amount_mxn: int
    currency: str
    payment_method: str | None = None
    paid_at: str | None = None
    failure_reason: str | None = None
    raw_data: dict | None = None


@dataclass(frozen=True)
class WebhookEvent:
    external_event_id: str
    event_type: str
    payment_id: str
    order_id: int | None
    amount_mxn: int
    currency: str
    status: str
    raw_payload: dict


class PaymentProviderProtocol(Protocol):
    @property
    def provider(self) -> PaymentProvider:
        ...

    def create_checkout(
        self,
        order_id: int,
        amount_mxn: int,
        currency: str,
        success_url: str,
        failure_url: str,
        pending_url: str,
        items: list[dict],
        customer_email: str,
        customer_name: str,
        metadata: dict | None = None,
    ) -> CheckoutSession:
        ...

    def get_payment_status(self, external_payment_id: str) -> PaymentStatusResult:
        ...

    def parse_webhook(self, payload: dict, headers: dict | None = None) -> WebhookEvent:
        ...

    def verify_webhook_signature(self, payload: bytes, headers: dict) -> bool:
        ...


class BasePaymentProvider(ABC):
    @property
    @abstractmethod
    def provider(self) -> PaymentProvider:
        pass

    @abstractmethod
    def create_checkout(
        self,
        order_id: int,
        amount_mxn: int,
        currency: str,
        success_url: str,
        failure_url: str,
        pending_url: str,
        items: list[dict],
        customer_email: str,
        customer_name: str,
        metadata: dict | None = None,
    ) -> CheckoutSession:
        pass

    @abstractmethod
    def get_payment_status(self, external_payment_id: str) -> PaymentStatusResult:
        pass

    @abstractmethod
    def parse_webhook(self, payload: dict, headers: dict | None = None) -> WebhookEvent:
        pass

    @abstractmethod
    def verify_webhook_signature(self, payload: bytes, headers: dict) -> bool:
        pass

    def _validate_amount(self, amount_mxn: int, currency: str) -> None:
        if amount_mxn <= 0:
            raise ValueError("Amount must be positive")
        if currency != "MXN":
            raise ValueError(f"Unsupported currency: {currency}. Only MXN is supported.")

    def _build_items_for_provider(self, items: list[dict]) -> list[dict]:
        return items
