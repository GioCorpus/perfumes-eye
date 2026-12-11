"""
Tests for money conversion utilities.
"""

from decimal import Decimal

import pytest

from app.utils.money import (
    CENTAVOS_PER_PESO,
    centavos_to_pesos,
    format_pesos,
    format_pesos_short,
    pesos_to_centavos,
    validate_amount_matches,
)


class TestCentavosToPesos:
    """Tests for centavos_to_pesos function."""

    def test_basic_conversion(self):
        assert centavos_to_pesos(265000) == Decimal("2650.00")
        assert centavos_to_pesos(100) == Decimal("1.00")
        assert centavos_to_pesos(1) == Decimal("0.01")

    def test_edge_cases(self):
        # Minimum: 1 centavo
        assert centavos_to_pesos(1) == Decimal("0.01")

        # Large value: 999999 centavos = 9999.99 MXN
        assert centavos_to_pesos(999999) == Decimal("9999.99")

        # Exact pesos (no centavos)
        assert centavos_to_pesos(50000) == Decimal("500.00")

    def test_negative_raises(self):
        with pytest.raises(ValueError, match="cannot be negative"):
            centavos_to_pesos(-1)

    def test_zero(self):
        assert centavos_to_pesos(0) == Decimal("0.00")


class TestPesosToCentavos:
    """Tests for pesos_to_centavos function."""

    def test_from_decimal(self):
        assert pesos_to_centavos(Decimal("2650.00")) == 265000
        assert pesos_to_centavos(Decimal("0.01")) == 1
        assert pesos_to_centavos(Decimal("9999.99")) == 999999

    def test_from_string(self):
        assert pesos_to_centavos("2650.00") == 265000
        assert pesos_to_centavos("0.01") == 1
        assert pesos_to_centavos("9999.99") == 999999
        assert pesos_to_centavos("500") == 50000  # No decimals

    def test_from_int(self):
        assert pesos_to_centavos(2650) == 265000
        assert pesos_to_centavos(1) == 100

    def test_from_float(self):
        # Float values converted to string first to avoid binary FP issues
        assert pesos_to_centavos(2650.00) == 265000
        assert pesos_to_centavos(0.01) == 1

    def test_negative_raises(self):
        with pytest.raises(ValueError, match="cannot be negative"):
            pesos_to_centavos("-1")

        with pytest.raises(ValueError, match="cannot be negative"):
            pesos_to_centavos(Decimal("-0.01"))

    def test_too_many_decimals_raises(self):
        with pytest.raises(ValueError, match="more than 2 decimal places"):
            pesos_to_centavos("2650.001")

        with pytest.raises(ValueError, match="more than 2 decimal places"):
            pesos_to_centavos(Decimal("0.001"))

    def test_zero(self):
        assert pesos_to_centavos(0) == 0
        assert pesos_to_centavos("0") == 0
        assert pesos_to_centavos(Decimal("0")) == 0


class TestFormatPesos:
    """Tests for format_pesos and format_pesos_short."""

    def test_format_pesos(self):
        assert format_pesos(265000) == "$2,650.00 MXN"
        assert format_pesos(1) == "$0.01 MXN"
        assert format_pesos(1000000) == "$10,000.00 MXN"
        assert format_pesos(0) == "$0.00 MXN"

    def test_format_pesos_short(self):
        assert format_pesos_short(265000) == "$2,650.00"
        assert format_pesos_short(1) == "$0.01"
        assert format_pesos_short(0) == "$0.00"


class TestValidateAmountMatches:
    """Tests for validate_amount_matches."""

    def test_exact_match(self):
        assert validate_amount_matches(265000, 265000) is True
        assert validate_amount_matches(1, 1) is True
        assert validate_amount_matches(0, 0) is True

    def test_mismatch(self):
        assert validate_amount_matches(265000, 265001) is False
        assert validate_amount_matches(100, 99) is False

    def test_off_by_one_centavo(self):
        # This is the critical case: provider might report slightly different amount
        assert validate_amount_matches(265000, 265000 + 1) is False


class TestRoundTrip:
    """Test that conversions are reversible."""

    def test_centavos_to_pesos_to_centavos(self):
        test_values = [1, 100, 101, 265000, 999999, 1000000, 50000]
        for centavos in test_values:
            pesos = centavos_to_pesos(centavos)
            back = pesos_to_centavos(pesos)
            assert back == centavos, f"Round-trip failed for {centavos}: {pesos} -> {back}"

    def test_pesos_to_centavos_to_pesos(self):
        test_values = [
            Decimal("0.01"),
            Decimal("1.00"),
            Decimal("1.01"),
            Decimal("2650.00"),
            Decimal("9999.99"),
            "0.01",
            "1.00",
            "2650.00",
        ]
        for pesos in test_values:
            centavos = pesos_to_centavos(pesos)
            back = centavos_to_pesos(centavos)
            assert back == Decimal(str(pesos)).quantize(Decimal("0.01")), (
                f"Round-trip failed for {pesos}: {centavos} -> {back}"
            )


class TestCENTAVOS_PER_PESO:
    """Test the constant."""

    def test_value(self):
        assert CENTAVOS_PER_PESO == Decimal("100")
