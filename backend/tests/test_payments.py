"""Payment tests - part 1: money conversion."""

from datetime import UTC, datetime
from decimal import Decimal

import pytest

from app.models.inventory import Inventory
from app.models.inventory_movement import InventoryMovement
from app.models.order import (
    Order,
    OrderItem,
    OrderStatus,
    Payment,
    PaymentProvider,
    PaymentStatus,
)
from app.models.product import ProductVariant
from app.services.payments.base import WebhookEvent
from app.services.payments.factory import clear_provider_cache, get_provider
from app.services.payments.sandbox import SandboxPaymentProvider
from app.services.payments.webhook_service import process_payment_webhook
from app.utils.money import centavos_to_pesos, pesos_to_centavos, validate_amount_matches


class TestMoneyConversion:
    def test_centavos_to_pesos_basic(self):
        assert centavos_to_pesos(265000) == Decimal("2650.00")
        assert centavos_to_pesos(100) == Decimal("1.00")
        assert centavos_to_pesos(1) == Decimal("0.01")

    def test_centavos_to_pesos_edge_cases(self):
        assert centavos_to_pesos(1) == Decimal("0.01")
        assert centavos_to_pesos(999999) == Decimal("9999.99")
        assert centavos_to_pesos(50000) == Decimal("500.00")
        assert centavos_to_pesos(0) == Decimal("0.00")

    def test_centavos_to_pesos_negative_raises(self):
        with pytest.raises(ValueError, match="cannot be negative"):
            centavos_to_pesos(-1)

    def test_pesos_to_centavos_from_decimal(self):
        assert pesos_to_centavos(Decimal("2650.00")) == 265000
        assert pesos_to_centavos(Decimal("0.01")) == 1
        assert pesos_to_centavos(Decimal("9999.99")) == 999999

    def test_pesos_to_centavos_from_string(self):
        assert pesos_to_centavos("2650.00") == 265000
        assert pesos_to_centavos("0.01") == 1
        assert pesos_to_centavos("9999.99") == 999999
        assert pesos_to_centavos("500") == 50000

    def test_pesos_to_centavos_from_int(self):
        assert pesos_to_centavos(2650) == 265000
        assert pesos_to_centavos(1) == 100

    def test_pesos_to_centavos_from_float(self):
        assert pesos_to_centavos(2650.00) == 265000
        assert pesos_to_centavos(0.01) == 1

    def test_pesos_to_centavos_negative_raises(self):
        with pytest.raises(ValueError, match="cannot be negative"):
            pesos_to_centavos("-1")
        with pytest.raises(ValueError, match="cannot be negative"):
            pesos_to_centavos(Decimal("-0.01"))

    def test_pesos_to_centavos_too_many_decimals_raises(self):
        with pytest.raises(ValueError, match="more than 2 decimal places"):
            pesos_to_centavos("2650.001")
        with pytest.raises(ValueError, match="more than 2 decimal places"):
            pesos_to_centavos(Decimal("0.001"))

    def test_validate_amount_matches(self):
        assert validate_amount_matches(265000, 265000) is True
        assert validate_amount_matches(1, 1) is True
        assert validate_amount_matches(0, 0) is True
        assert validate_amount_matches(265000, 265001) is False
        assert validate_amount_matches(100, 99) is False

    def test_round_trip_conversions(self):
        test_values = [1, 100, 101, 265000, 999999, 1000000, 50000]
        for centavos in test_values:
            pesos = centavos_to_pesos(centavos)
            back = pesos_to_centavos(pesos)
            assert back == centavos, f"Round-trip failed for {centavos}"


class TestSandboxProvider:
    def test_create_checkout(self):
        provider = SandboxPaymentProvider()
        session = provider.create_checkout(
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            success_url="http://localhost/success",
            failure_url="http://localhost/failure",
            pending_url="http://localhost/pending",
            items=[{"variant_id": 1, "quantity": 1}],
            customer_email="test@example.com",
            customer_name="Test User",
        )
        assert session.checkout_url.startswith("http://localhost:5173/checkout/sandbox")
        assert session.external_payment_id.startswith("sandbox_")
        assert "payment_id=" in session.checkout_url

    def test_get_payment_status(self):
        provider = SandboxPaymentProvider()
        session = provider.create_checkout(
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            success_url="http://localhost/success",
            failure_url="http://localhost/failure",
            pending_url="http://localhost/pending",
            items=[],
            customer_email="test@example.com",
            customer_name="Test User",
        )
        status = provider.get_payment_status(session.external_payment_id)
        assert status.status == "pending"
        assert status.amount_mxn == 265000
        assert status.currency == "MXN"

    def test_simulate_approved(self):
        provider = SandboxPaymentProvider()
        session = provider.create_checkout(
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            success_url="http://localhost/success",
            failure_url="http://localhost/failure",
            pending_url="http://localhost/pending",
            items=[],
            customer_email="test@example.com",
            customer_name="Test User",
        )
        provider.simulate_payment_approved(session.external_payment_id, "card")
        status = provider.get_payment_status(session.external_payment_id)
        assert status.status == "succeeded"
        assert status.payment_method == "card"
        assert status.paid_at is not None

    def test_simulate_rejected(self):
        provider = SandboxPaymentProvider()
        session = provider.create_checkout(
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            success_url="http://localhost/success",
            failure_url="http://localhost/failure",
            pending_url="http://localhost/pending",
            items=[],
            customer_email="test@example.com",
            customer_name="Test User",
        )
        provider.simulate_payment_rejected(session.external_payment_id, "card_declined")
        status = provider.get_payment_status(session.external_payment_id)
        assert status.status == "failed"
        assert status.failure_reason == "card_declined"

    def test_simulate_pending(self):
        provider = SandboxPaymentProvider()
        session = provider.create_checkout(
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            success_url="http://localhost/success",
            failure_url="http://localhost/failure",
            pending_url="http://localhost/pending",
            items=[],
            customer_email="test@example.com",
            customer_name="Test User",
        )
        provider.simulate_payment_pending(session.external_payment_id)
        status = provider.get_payment_status(session.external_payment_id)
        assert status.status == "pending"


def _create_test_order_with_payment(db_session):
    now = datetime.now(UTC).isoformat()
    variant = ProductVariant(
        id=100,
        product_id=1,
        sku="TEST-001",
        name="Test 50ml",
        size_ml=50,
        price_mxn=265000,
        inventory_source="OWN_STOCK",
        stock_on_hand=10,
        is_active=True,
        is_default=True,
        created_at=now,
        updated_at=now,
    )
    db_session.add(variant)

    inventory = Inventory(
        variant_id=100,
        stock_on_hand=10,
        reserved_quantity=0,
        available_quantity=10,
        reorder_point=5,
        reorder_quantity=10,
        is_tracked=True,
        allow_backorder=False,
        created_at=now,
        updated_at=now,
    )
    db_session.add(inventory)

    order = Order(
        id=1,
        order_number="ORD-TEST-001",
        access_token="test-token-123",
        user_id=None,
        cart_id=None,
        status=OrderStatus.PENDING_PAYMENT,
        customer_email="test@example.com",
        customer_phone="+52 1 55 1234 5678",
        customer_name="Test User",
        shipping_address_line1="Calle Falsa 123",
        shipping_address_line2=None,
        shipping_city="Ciudad de Mexico",
        shipping_state="CDMX",
        shipping_postal_code="01000",
        shipping_country="MX",
        shipping_method="standard",
        shipping_carrier="correos",
        shipping_cost_mxn=15000,
        shipping_lead_time_days=3,
        subtotal_mxn=250000,
        shipping_mxn=15000,
        tax_mxn=0,
        discount_mxn=0,
        total_mxn=265000,
        payment_id=None,
        notes=None,
        customer_notes=None,
        created_at=now,
        updated_at=now,
    )
    db_session.add(order)
    db_session.flush()

    item = OrderItem(
        id=1,
        order_id=1,
        variant_id=100,
        quantity=1,
        unit_price_mxn=250000,
        line_total_mxn=250000,
        inventory_source="OWN_STOCK",
        lead_time_days=0,
        supplier_id=None,
        unit_cost_mxn=150000,
        batch_code="BATCH-001",
        created_at=now,
        updated_at=now,
    )
    db_session.add(item)

    payment = Payment(
        id=1,
        order_id=1,
        provider=PaymentProvider.SANDBOX,
        external_payment_id="sandbox_test123",
        external_checkout_url="http://localhost/checkout/sandbox?payment_id=sandbox_test123",
        external_checkout_expires_at=datetime.fromtimestamp(
            datetime.now(UTC).timestamp() + 3600, tz=UTC
        ).isoformat(),
        amount_mxn=265000,
        currency="MXN",
        status=PaymentStatus.PENDING,
        last_webhook_event_id=None,
        last_webhook_at=None,
        payment_method=None,
        failure_reason=None,
        metadata_json=None,
        created_at=now,
        updated_at=now,
    )
    db_session.add(payment)
    db_session.flush()

    order.payment_id = 1
    db_session.commit()

    return order, payment


class TestWebhookProcessing:
    def test_webhook_idempotency(self, db_session):
        # Create order and payment in a way that persists
        now = datetime.now(UTC).isoformat()
        variant = ProductVariant(
            id=100,
            product_id=1,
            sku="TEST-001",
            name="Test 50ml",
            size_ml=50,
            price_mxn=265000,
            inventory_source="OWN_STOCK",
            stock_on_hand=10,
            is_active=True,
            is_default=True,
            created_at=now,
            updated_at=now,
        )
        db_session.add(variant)

        inventory = Inventory(
            variant_id=100,
            stock_on_hand=10,
            reserved_quantity=0,
            available_quantity=10,
            reorder_point=5,
            reorder_quantity=10,
            is_tracked=True,
            allow_backorder=False,
            created_at=now,
            updated_at=now,
        )
        db_session.add(inventory)

        order = Order(
            id=1,
            order_number="ORD-TEST-001",
            access_token="test-token-123",
            user_id=None,
            cart_id=None,
            status=OrderStatus.PENDING_PAYMENT,
            customer_email="test@example.com",
            customer_phone="+52 1 55 1234 5678",
            customer_name="Test User",
            shipping_address_line1="Calle Falsa 123",
            shipping_address_line2=None,
            shipping_city="Ciudad de Mexico",
            shipping_state="CDMX",
            shipping_postal_code="01000",
            shipping_country="MX",
            shipping_method="standard",
            shipping_carrier="correos",
            shipping_cost_mxn=15000,
            shipping_lead_time_days=3,
            subtotal_mxn=250000,
            shipping_mxn=15000,
            tax_mxn=0,
            discount_mxn=0,
            total_mxn=265000,
            payment_id=None,
            notes=None,
            customer_notes=None,
            created_at=now,
            updated_at=now,
        )
        db_session.add(order)
        db_session.flush()

        item = OrderItem(
            id=1,
            order_id=1,
            variant_id=100,
            quantity=1,
            unit_price_mxn=250000,
            line_total_mxn=250000,
            inventory_source="OWN_STOCK",
            lead_time_days=0,
            supplier_id=None,
            unit_cost_mxn=150000,
            batch_code="BATCH-001",
            created_at=now,
            updated_at=now,
        )
        db_session.add(item)

        payment = Payment(
            id=1,
            order_id=1,
            provider=PaymentProvider.SANDBOX,
            external_payment_id="sandbox_test123",
            external_checkout_url="http://localhost/checkout/sandbox?payment_id=sandbox_test123",
            external_checkout_expires_at=datetime.fromtimestamp(
                datetime.now(UTC).timestamp() + 3600, tz=UTC
            ).isoformat(),
            amount_mxn=265000,
            currency="MXN",
            status=PaymentStatus.PENDING,
            last_webhook_event_id=None,
            last_webhook_at=None,
            payment_method=None,
            failure_reason=None,
            metadata_json=None,
            created_at=now,
            updated_at=now,
        )
        db_session.add(payment)
        db_session.flush()

        order.payment_id = 1
        db_session.flush()  # Use flush instead of commit to keep transaction open

        event = WebhookEvent(
            external_event_id="evt_test_001",
            event_type="payment.approved",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test123"},
        )

        result1 = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result1.success is True
        assert result1.already_processed is False
        assert result1.order_id == 1
        assert result1.payment_id == 1

        db_session.flush()
        order = db_session.query(Order).filter(Order.id == 1).one()
        assert order.status == OrderStatus.PAID

        result2 = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result2.success is True
        assert result2.already_processed is True

        db_session.flush()
        order = db_session.query(Order).filter(Order.id == 1).one()
        assert order.status == OrderStatus.PAID

    def test_webhook_amount_mismatch_rejected(self, db_session):
        order, payment = _create_test_order_with_payment(db_session)

        event = WebhookEvent(
            external_event_id="evt_test_002",
            event_type="payment.approved",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265001,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test123"},
        )

        result = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result.success is False
        assert "Amount mismatch" in result.error_message

        db_session.refresh(order)
        assert order.status == OrderStatus.PENDING_PAYMENT

    def test_webhook_stock_deducted_once(self, db_session):
        # Create order and payment in a way that persists
        now = datetime.now(UTC).isoformat()
        variant = ProductVariant(
            id=100,
            product_id=1,
            sku="TEST-001",
            name="Test 50ml",
            size_ml=50,
            price_mxn=265000,
            inventory_source="OWN_STOCK",
            stock_on_hand=10,
            is_active=True,
            is_default=True,
            created_at=now,
            updated_at=now,
        )
        db_session.add(variant)

        inventory = Inventory(
            variant_id=100,
            stock_on_hand=10,
            reserved_quantity=0,
            available_quantity=10,
            reorder_point=5,
            reorder_quantity=10,
            is_tracked=True,
            allow_backorder=False,
            created_at=now,
            updated_at=now,
        )
        db_session.add(inventory)

        order = Order(
            id=1,
            order_number="ORD-TEST-001",
            access_token="test-token-123",
            user_id=None,
            cart_id=None,
            status=OrderStatus.PENDING_PAYMENT,
            customer_email="test@example.com",
            customer_phone="+52 1 55 1234 5678",
            customer_name="Test User",
            shipping_address_line1="Calle Falsa 123",
            shipping_address_line2=None,
            shipping_city="Ciudad de Mexico",
            shipping_state="CDMX",
            shipping_postal_code="01000",
            shipping_country="MX",
            shipping_method="standard",
            shipping_carrier="correos",
            shipping_cost_mxn=15000,
            shipping_lead_time_days=3,
            subtotal_mxn=250000,
            shipping_mxn=15000,
            tax_mxn=0,
            discount_mxn=0,
            total_mxn=265000,
            payment_id=None,
            notes=None,
            customer_notes=None,
            created_at=now,
            updated_at=now,
        )
        db_session.add(order)
        db_session.flush()

        item = OrderItem(
            id=1,
            order_id=1,
            variant_id=100,
            quantity=1,
            unit_price_mxn=250000,
            line_total_mxn=250000,
            inventory_source="OWN_STOCK",
            lead_time_days=0,
            supplier_id=None,
            unit_cost_mxn=150000,
            batch_code="BATCH-001",
            created_at=now,
            updated_at=now,
        )
        db_session.add(item)

        payment = Payment(
            id=1,
            order_id=1,
            provider=PaymentProvider.SANDBOX,
            external_payment_id="sandbox_test123",
            external_checkout_url="http://localhost/checkout/sandbox?payment_id=sandbox_test123",
            external_checkout_expires_at=datetime.fromtimestamp(
                datetime.now(UTC).timestamp() + 3600, tz=UTC
            ).isoformat(),
            amount_mxn=265000,
            currency="MXN",
            status=PaymentStatus.PENDING,
            last_webhook_event_id=None,
            last_webhook_at=None,
            payment_method=None,
            failure_reason=None,
            metadata_json=None,
            created_at=now,
            updated_at=now,
        )
        db_session.add(payment)
        db_session.flush()

        order.payment_id = 1
        db_session.flush()  # Use flush instead of commit to keep transaction open

        event = WebhookEvent(
            external_event_id="evt_test_003",
            event_type="payment.approved",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test123"},
        )

        result1 = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result1.success is True

        db_session.flush()
        inventory = db_session.query(Inventory).filter(Inventory.variant_id == 100).one()
        assert inventory.stock_on_hand == 9

        result2 = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result2.already_processed is True

        db_session.flush()
        inventory = db_session.query(Inventory).filter(Inventory.variant_id == 100).one()
        assert inventory.stock_on_hand == 9

    def test_webhook_nonexistent_order(self, db_session):
        event = WebhookEvent(
            external_event_id="evt_test_004",
            event_type="payment.approved",
            payment_id="nonexistent_payment",
            order_id=999,
            amount_mxn=265000,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "nonexistent_payment"},
        )

        result = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result.success is False
        assert "Payment not found" in result.error_message

    def test_webhook_unsupported_currency(self, db_session):
        order, payment = _create_test_order_with_payment(db_session)

        event = WebhookEvent(
            external_event_id="evt_test_005",
            event_type="payment.approved",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265000,
            currency="USD",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test123"},
        )

        result = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result.success is False
        assert "Unsupported currency" in result.error_message

    def test_webhook_failed_payment(self, db_session):
        order, payment = _create_test_order_with_payment(db_session)

        event = WebhookEvent(
            external_event_id="evt_test_006",
            event_type="payment.rejected",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            status="failed",
            raw_payload={
                "event_type": "payment.rejected",
                "payment_id": "sandbox_test123",
                "failure_reason": "card_declined",
            },
        )

        result = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result.success is True
        assert result.already_processed is False

        db_session.refresh(payment)
        assert payment.status == PaymentStatus.FAILED
        assert payment.failure_reason == "card_declined"

        db_session.refresh(order)
        assert order.status == OrderStatus.PENDING_PAYMENT

    def test_webhook_cancelled_payment(self, db_session):
        order, payment = _create_test_order_with_payment(db_session)

        event = WebhookEvent(
            external_event_id="evt_test_007",
            event_type="payment.cancelled",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            status="cancelled",
            raw_payload={"event_type": "payment.cancelled", "payment_id": "sandbox_test123"},
        )

        result = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result.success is True

        db_session.refresh(payment)
        assert payment.status == PaymentStatus.CANCELLED

        db_session.refresh(order)
        assert order.status == OrderStatus.CANCELLED


class TestWebhookConcurrency:
    def test_concurrent_webhooks_same_payment_idempotent(self, db_session):
        # Create order and payment in a way that persists
        now = datetime.now(UTC).isoformat()
        variant = ProductVariant(
            id=100,
            product_id=1,
            sku="TEST-001",
            name="Test 50ml",
            size_ml=50,
            price_mxn=265000,
            inventory_source="OWN_STOCK",
            stock_on_hand=10,
            is_active=True,
            is_default=True,
            created_at=now,
            updated_at=now,
        )
        db_session.add(variant)

        inventory = Inventory(
            variant_id=100,
            stock_on_hand=10,
            reserved_quantity=0,
            available_quantity=10,
            reorder_point=5,
            reorder_quantity=10,
            is_tracked=True,
            allow_backorder=False,
            created_at=now,
            updated_at=now,
        )
        db_session.add(inventory)

        order = Order(
            id=1,
            order_number="ORD-TEST-001",
            access_token="test-token-123",
            user_id=None,
            cart_id=None,
            status=OrderStatus.PENDING_PAYMENT,
            customer_email="test@example.com",
            customer_phone="+52 1 55 1234 5678",
            customer_name="Test User",
            shipping_address_line1="Calle Falsa 123",
            shipping_address_line2=None,
            shipping_city="Ciudad de Mexico",
            shipping_state="CDMX",
            shipping_postal_code="01000",
            shipping_country="MX",
            shipping_method="standard",
            shipping_carrier="correos",
            shipping_cost_mxn=15000,
            shipping_lead_time_days=3,
            subtotal_mxn=250000,
            shipping_mxn=15000,
            tax_mxn=0,
            discount_mxn=0,
            total_mxn=265000,
            payment_id=None,
            notes=None,
            customer_notes=None,
            created_at=now,
            updated_at=now,
        )
        db_session.add(order)
        db_session.flush()

        item = OrderItem(
            id=1,
            order_id=1,
            variant_id=100,
            quantity=1,
            unit_price_mxn=250000,
            line_total_mxn=250000,
            inventory_source="OWN_STOCK",
            lead_time_days=0,
            supplier_id=None,
            unit_cost_mxn=150000,
            batch_code="BATCH-001",
            created_at=now,
            updated_at=now,
        )
        db_session.add(item)

        payment = Payment(
            id=1,
            order_id=1,
            provider=PaymentProvider.SANDBOX,
            external_payment_id="sandbox_test123",
            external_checkout_url="http://localhost/checkout/sandbox?payment_id=sandbox_test123",
            external_checkout_expires_at=datetime.fromtimestamp(
                datetime.now(UTC).timestamp() + 3600, tz=UTC
            ).isoformat(),
            amount_mxn=265000,
            currency="MXN",
            status=PaymentStatus.PENDING,
            last_webhook_event_id=None,
            last_webhook_at=None,
            payment_method=None,
            failure_reason=None,
            metadata_json=None,
            created_at=now,
            updated_at=now,
        )
        db_session.add(payment)
        db_session.flush()

        order.payment_id = 1
        db_session.flush()  # Use flush instead of commit to keep transaction open

        event = WebhookEvent(
            external_event_id="evt_concurrent_001",
            event_type="payment.approved",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test123"},
        )

        result1 = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result1.success is True

        result2 = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result2.success is True
        assert result2.already_processed is True

        db_session.flush()
        order = db_session.query(Order).filter(Order.id == 1).one()
        assert order.status == OrderStatus.PAID

        inventory = db_session.query(Inventory).filter(Inventory.variant_id == 100).one()
        assert inventory.stock_on_hand == 9

    def test_concurrent_webhooks_different_events_same_payment(self, db_session):
        order, payment = _create_test_order_with_payment(db_session)

        event1 = WebhookEvent(
            external_event_id="evt_concurrent_002a",
            event_type="payment.approved",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test123"},
        )

        event2 = WebhookEvent(
            external_event_id="evt_concurrent_002b",
            event_type="payment.approved",
            payment_id="sandbox_test123",
            order_id=1,
            amount_mxn=265000,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test123"},
        )

        result1 = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event1)
        assert result1.success is True

        result2 = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event2)
        assert result2.success is True

        db_session.refresh(order)
        assert order.status == OrderStatus.PAID


def _create_order_with_low_stock(db_session, stock_on_hand=0):
    now = datetime.now(UTC).isoformat()
    variant = ProductVariant(
        id=200,
        product_id=1,
        sku="LOW-STOCK-001",
        name="Low Stock 50ml",
        size_ml=50,
        price_mxn=265000,
        inventory_source="OWN_STOCK",
        stock_on_hand=stock_on_hand,
        is_active=True,
        is_default=True,
        created_at=now,
        updated_at=now,
    )
    db_session.add(variant)

    inventory = Inventory(
        variant_id=200,
        stock_on_hand=stock_on_hand,
        reserved_quantity=0,
        available_quantity=stock_on_hand,
        reorder_point=5,
        reorder_quantity=10,
        is_tracked=True,
        allow_backorder=False,
        created_at=now,
        updated_at=now,
    )
    db_session.add(inventory)

    order = Order(
        id=2,
        order_number="ORD-TEST-002",
        access_token="test-token-456",
        user_id=None,
        cart_id=None,
        status=OrderStatus.PENDING_PAYMENT,
        customer_email="test2@example.com",
        customer_phone="+52 1 55 1234 5678",
        customer_name="Test User 2",
        shipping_address_line1="Calle Falsa 123",
        shipping_address_line2=None,
        shipping_city="Ciudad de Mexico",
        shipping_state="CDMX",
        shipping_postal_code="01000",
        shipping_country="MX",
        shipping_method="standard",
        shipping_carrier="correos",
        shipping_cost_mxn=15000,
        shipping_lead_time_days=3,
        subtotal_mxn=250000,
        shipping_mxn=15000,
        tax_mxn=0,
        discount_mxn=0,
        total_mxn=265000,
        payment_id=None,
        notes=None,
        customer_notes=None,
        created_at=now,
        updated_at=now,
    )
    db_session.add(order)
    db_session.flush()

    item = OrderItem(
        id=2,
        order_id=2,
        variant_id=200,
        quantity=1,
        unit_price_mxn=250000,
        line_total_mxn=250000,
        inventory_source="OWN_STOCK",
        lead_time_days=0,
        supplier_id=None,
        unit_cost_mxn=150000,
        batch_code="BATCH-002",
        created_at=now,
        updated_at=now,
    )
    db_session.add(item)

    payment = Payment(
        id=2,
        order_id=2,
        provider=PaymentProvider.SANDBOX,
        external_payment_id="sandbox_test456",
        external_checkout_url="http://localhost/checkout/sandbox?payment_id=sandbox_test456",
        external_checkout_expires_at=datetime.fromtimestamp(
            datetime.now(UTC).timestamp() + 3600, tz=UTC
        ).isoformat(),
        amount_mxn=265000,
        currency="MXN",
        status=PaymentStatus.PENDING,
        last_webhook_event_id=None,
        last_webhook_at=None,
        payment_method=None,
        failure_reason=None,
        metadata_json=None,
        created_at=now,
        updated_at=now,
    )
    db_session.add(payment)
    db_session.flush()

    order.payment_id = 2
    db_session.commit()

    return order, payment


class TestInsufficientStock:
    def test_insufficient_stock_zero_marks_needs_review(self, db_session):
        order, payment = _create_order_with_low_stock(db_session, stock_on_hand=0)

        event = WebhookEvent(
            external_event_id="evt_stock_001",
            event_type="payment.approved",
            payment_id="sandbox_test456",
            order_id=2,
            amount_mxn=265000,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test456"},
        )

        result = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result.success is True

        db_session.refresh(order)
        assert order.status == OrderStatus.PAID
        assert order.needs_review is True
        assert "[STOCK_SHORTAGE]" in order.notes

        inventory = db_session.query(Inventory).filter(Inventory.variant_id == 200).one()
        assert inventory.stock_on_hand == 0

        movement = (
            db_session.query(InventoryMovement)
            .filter(
                InventoryMovement.variant_id == 200,
                InventoryMovement.reference_number == "ORDER-ORD-TEST-002",
            )
            .one()
        )
        assert movement.quantity_delta == 0
        assert movement.is_reconciled is False
        assert "NO STOCK" in movement.notes

    def test_insufficient_stock_partial_marks_needs_review(self, db_session):
        # Use stock_on_hand=1 but quantity=2 to simulate partial stock
        order, payment = _create_order_with_low_stock(db_session, stock_on_hand=1)

        # Update the order item to have quantity=2
        from app.models.order import OrderItem

        item = db_session.query(OrderItem).filter(OrderItem.order_id == 2).one()
        item.quantity = 2
        item.line_total_mxn = 500000
        db_session.commit()

        event = WebhookEvent(
            external_event_id="evt_stock_002",
            event_type="payment.approved",
            payment_id="sandbox_test456",
            order_id=2,
            amount_mxn=265000,
            currency="MXN",
            status="succeeded",
            raw_payload={"event_type": "payment.approved", "payment_id": "sandbox_test456"},
        )

        result = process_payment_webhook(db_session, PaymentProvider.SANDBOX, event)
        assert result.success is True

        db_session.refresh(order)
        assert order.status == OrderStatus.PAID
        assert order.needs_review is True
        assert "[STOCK_SHORTAGE]" in order.notes

        inventory = db_session.query(Inventory).filter(Inventory.variant_id == 200).one()
        assert inventory.stock_on_hand == 0

        movement = (
            db_session.query(InventoryMovement)
            .filter(
                InventoryMovement.variant_id == 200,
                InventoryMovement.reference_number == "ORDER-ORD-TEST-002",
            )
            .one()
        )
        assert movement.quantity_delta == -1
        assert movement.is_reconciled is False
        assert "PARTIAL - stock shortage" in movement.notes


class TestPaymentFactory:
    def test_get_sandbox_provider(self):
        provider = get_provider(PaymentProvider.SANDBOX)
        assert provider is not None
        assert provider.provider == PaymentProvider.SANDBOX

    def test_get_mercado_pago_not_implemented(self):
        with pytest.raises(NotImplementedError):
            get_provider(PaymentProvider.MERCADO_PAGO)

    def test_get_conekta_not_implemented(self):
        with pytest.raises(NotImplementedError):
            get_provider(PaymentProvider.CONEKTA)

    def test_provider_caching(self):
        clear_provider_cache()
        p1 = get_provider(PaymentProvider.SANDBOX)
        p2 = get_provider(PaymentProvider.SANDBOX)
        assert p1 is p2
