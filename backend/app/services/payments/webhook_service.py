"""Webhook processing service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.models.inventory_movement import InventoryMovement, InventoryMovementType
from app.models.order import (
    Order,
    OrderStatus,
    Payment,
    PaymentProvider,
    PaymentStatus,
    PaymentWebhookEvent,
)
from app.services.payments.base import WebhookEvent
from app.utils.money import validate_amount_matches


@dataclass(frozen=True)
class WebhookProcessingResult:
    success: bool
    payment_webhook_event_id: int | None = None
    order_id: int | None = None
    payment_id: int | None = None
    error_message: str | None = None
    already_processed: bool = False


class WebhookProcessingError(Exception):
    pass


def process_payment_webhook(
    db: Session,
    provider: PaymentProvider,
    webhook_event: WebhookEvent,
) -> WebhookProcessingResult:
    webhook_record = _insert_webhook_event(db, provider, webhook_event)
    if webhook_record is None:
        return WebhookProcessingResult(
            success=True,
            already_processed=True,
            payment_webhook_event_id=webhook_event_id_from_existing(
                db, provider, webhook_event.external_event_id
            ),
        )

    try:
        payment = _get_payment_by_external_id(db, webhook_event.payment_id, provider)
        if not payment:
            raise WebhookProcessingError(
                f"Payment not found for external ID: {webhook_event.payment_id}"
            )

        order = payment.order
        if not order:
            raise WebhookProcessingError(f"Order not found for payment: {payment.id}")

        if not validate_amount_matches(order.total_mxn, webhook_event.amount_mxn):
            raise WebhookProcessingError(
                f"Amount mismatch: order total={order.total_mxn}, webhook amount={webhook_event.amount_mxn}"
            )

        if webhook_event.currency != "MXN":
            raise WebhookProcessingError(f"Unsupported currency: {webhook_event.currency}")

        if webhook_event.status == "succeeded":
            _process_successful_payment(db, order, payment, webhook_event, webhook_record)
        elif webhook_event.status == "failed":
            _process_failed_payment(db, order, payment, webhook_event, webhook_record)
        elif webhook_event.status == "cancelled":
            _process_cancelled_payment(db, order, payment, webhook_event, webhook_record)
        elif webhook_event.status == "pending":
            _process_pending_payment(db, payment, webhook_event, webhook_record)
        elif webhook_event.status == "refunded":
            _process_refunded_payment(db, order, payment, webhook_event, webhook_record)
        else:
            webhook_record.error_message = f"Unknown webhook status: {webhook_event.status}"

        return WebhookProcessingResult(
            success=True,
            payment_webhook_event_id=webhook_record.id,
            order_id=order.id,
            payment_id=payment.id,
        )

    except WebhookProcessingError as e:
        webhook_record.processed = True
        webhook_record.processed_at = datetime.now(UTC).isoformat()
        webhook_record.error_message = str(e)
        return WebhookProcessingResult(
            success=False,
            payment_webhook_event_id=webhook_record.id,
            error_message=str(e),
        )
    except Exception as e:
        webhook_record.error_message = f"Processing error: {e}"
        raise


def _insert_webhook_event(
    db: Session, provider: PaymentProvider, event: WebhookEvent
) -> PaymentWebhookEvent | None:
    # Use a savepoint to isolate the webhook insert from the main transaction
    savepoint = db.begin_nested()
    try:
        webhook_record = PaymentWebhookEvent(
            provider=provider,
            external_event_id=event.external_event_id,
            event_type=event.event_type,
            payload_json=str(event.raw_payload),
            processed=False,
            received_at=datetime.now(UTC).isoformat(),
            payment_id=event.order_id,
        )
        db.add(webhook_record)
        db.flush()
        savepoint.commit()
        return webhook_record
    except IntegrityError:
        savepoint.rollback()
        return None
    except Exception:
        savepoint.rollback()
        raise


def webhook_event_id_from_existing(
    db: Session, provider: PaymentProvider, external_event_id: str
) -> int:
    stmt = select(PaymentWebhookEvent.id).where(
        PaymentWebhookEvent.provider == provider,
        PaymentWebhookEvent.external_event_id == external_event_id,
    )
    result = db.execute(stmt).scalar_one_or_none()
    return result or 0


def _get_payment_by_external_id(
    db: Session, external_payment_id: str, provider: PaymentProvider
) -> Payment | None:
    stmt = select(Payment).where(
        Payment.external_payment_id == external_payment_id,
        Payment.provider == provider,
    )
    return db.execute(stmt).scalar_one_or_none()


# Status handlers below
def _process_successful_payment(
    db: Session,
    order: Order,
    payment: Payment,
    event: WebhookEvent,
    webhook_record: PaymentWebhookEvent,
) -> None:
    payment.status = PaymentStatus.SUCCEEDED
    payment.confirmed_at = datetime.now(UTC).isoformat()
    payment.payment_method = event.raw_payload.get("payment_method")
    payment.last_webhook_event_id = event.external_event_id
    payment.last_webhook_at = datetime.now(UTC).isoformat()
    payment.updated_at = datetime.now(UTC).isoformat()

    if order.status == OrderStatus.PENDING_PAYMENT:
        order.status = OrderStatus.PAID
        order.confirmed_at = datetime.now(UTC).isoformat()
        order.updated_at = datetime.now(UTC).isoformat()
        _deduct_stock_and_create_movements(db, order)

    webhook_record.processed = True
    webhook_record.processed_at = datetime.now(UTC).isoformat()
    webhook_record.payment_id = payment.id

    db.flush()


def _process_failed_payment(
    db: Session,
    order: Order,
    payment: Payment,
    event: WebhookEvent,
    webhook_record: PaymentWebhookEvent,
) -> None:
    payment.status = PaymentStatus.FAILED
    payment.failure_reason = event.raw_payload.get("failure_reason", "payment_failed")
    payment.last_webhook_event_id = event.external_event_id
    payment.last_webhook_at = datetime.now(UTC).isoformat()
    payment.updated_at = datetime.now(UTC).isoformat()

    order.updated_at = datetime.now(UTC).isoformat()

    webhook_record.processed = True
    webhook_record.processed_at = datetime.now(UTC).isoformat()
    webhook_record.payment_id = payment.id

    db.flush()


def _process_cancelled_payment(
    db: Session,
    order: Order,
    payment: Payment,
    event: WebhookEvent,
    webhook_record: PaymentWebhookEvent,
) -> None:
    payment.status = PaymentStatus.CANCELLED
    payment.failure_reason = event.raw_payload.get("failure_reason", "cancelled_by_user")
    payment.last_webhook_event_id = event.external_event_id
    payment.last_webhook_at = datetime.now(UTC).isoformat()
    payment.updated_at = datetime.now(UTC).isoformat()

    if order.status == OrderStatus.PENDING_PAYMENT:
        order.status = OrderStatus.CANCELLED
        order.cancelled_at = datetime.now(UTC).isoformat()
        order.updated_at = datetime.now(UTC).isoformat()

    webhook_record.processed = True
    webhook_record.processed_at = datetime.now(UTC).isoformat()
    webhook_record.payment_id = payment.id

    db.flush()


def _process_pending_payment(
    db: Session,
    payment: Payment,
    event: WebhookEvent,
    webhook_record: PaymentWebhookEvent,
) -> None:
    payment.status = PaymentStatus.PENDING
    payment.last_webhook_event_id = event.external_event_id
    payment.last_webhook_at = datetime.now(UTC).isoformat()
    payment.updated_at = datetime.now(UTC).isoformat()

    webhook_record.processed = True
    webhook_record.processed_at = datetime.now(UTC).isoformat()
    webhook_record.payment_id = payment.id

    db.flush()


def _process_refunded_payment(
    db: Session,
    order: Order,
    payment: Payment,
    event: WebhookEvent,
    webhook_record: PaymentWebhookEvent,
) -> None:
    payment.status = PaymentStatus.REFUNDED
    payment.last_webhook_event_id = event.external_event_id
    payment.last_webhook_at = datetime.now(UTC).isoformat()
    payment.updated_at = datetime.now(UTC).isoformat()

    order.status = OrderStatus.REFUNDED
    order.updated_at = datetime.now(UTC).isoformat()

    webhook_record.processed = True
    webhook_record.processed_at = datetime.now(UTC).isoformat()
    webhook_record.payment_id = payment.id

    db.flush()


def _deduct_stock_and_create_movements(db: Session, order: Order) -> None:
    for item in order.items:
        if item.inventory_source != "OWN_STOCK":
            continue

        # Lock the inventory row to prevent race conditions
        inventory = db.execute(
            select(Inventory).where(Inventory.variant_id == item.variant_id).with_for_update()
        ).scalar_one_or_none()

        if not inventory:
            raise WebhookProcessingError(
                f"Inventory record not found for variant {item.variant_id}"
            )

        stock_before = inventory.stock_on_hand
        quantity_to_deduct = item.quantity

        if inventory.stock_on_hand < quantity_to_deduct:
            # Insufficient stock: mark order for review, deduct what's available (or zero), log movement
            order.needs_review = True
            order.notes = (
                f"{order.notes or ''}\n[STOCK_SHORTAGE] Variant {item.variant_id} (SKU: {item.variant.sku}): "
                f"requested {quantity_to_deduct}, available {inventory.stock_on_hand}. Manual review required."
            ).strip()

            # Deduct available stock (could be zero) to prevent overselling
            actual_deducted = min(inventory.stock_on_hand, quantity_to_deduct)
            if actual_deducted > 0:
                inventory.stock_on_hand -= actual_deducted
                inventory.available_quantity = inventory.stock_on_hand - inventory.reserved_quantity
                inventory.updated_at = datetime.now(UTC).isoformat()

                movement = InventoryMovement(
                    variant_id=item.variant_id,
                    movement_type=InventoryMovementType.OUTBOUND,
                    quantity_delta=-actual_deducted,
                    stock_before=stock_before,
                    stock_after=inventory.stock_on_hand,
                    unit_cost_mxn=item.unit_cost_mxn or 0,
                    batch_code=item.batch_code,
                    reference_number=f"ORDER-{order.order_number}",
                    notes=f"Order {order.order_number} - {actual_deducted}x {item.variant.sku} (PARTIAL - stock shortage)",
                    is_reconciled=False,  # Needs manual reconciliation
                    created_at=datetime.now(UTC).isoformat(),
                )
                db.add(movement)
            else:
                # Zero stock - create a zero-quantity movement for audit trail
                movement = InventoryMovement(
                    variant_id=item.variant_id,
                    movement_type=InventoryMovementType.OUTBOUND,
                    quantity_delta=0,
                    stock_before=stock_before,
                    stock_after=stock_before,
                    unit_cost_mxn=item.unit_cost_mxn or 0,
                    batch_code=item.batch_code,
                    reference_number=f"ORDER-{order.order_number}",
                    notes=f"Order {order.order_number} - {item.variant.sku} (NO STOCK - needs review)",
                    is_reconciled=False,
                    created_at=datetime.now(UTC).isoformat(),
                )
                db.add(movement)
            continue

        # Normal stock deduction
        inventory.stock_on_hand -= quantity_to_deduct
        inventory.available_quantity = inventory.stock_on_hand - inventory.reserved_quantity
        inventory.updated_at = datetime.now(UTC).isoformat()

        movement = InventoryMovement(
            variant_id=item.variant_id,
            movement_type=InventoryMovementType.OUTBOUND,
            quantity_delta=-quantity_to_deduct,
            stock_before=stock_before,
            stock_after=inventory.stock_on_hand,
            unit_cost_mxn=item.unit_cost_mxn or 0,
            batch_code=item.batch_code,
            reference_number=f"ORDER-{order.order_number}",
            notes=f"Order {order.order_number} - {item.quantity}x {item.variant.sku}",
            is_reconciled=True,
            created_at=datetime.now(UTC).isoformat(),
        )
        db.add(movement)
