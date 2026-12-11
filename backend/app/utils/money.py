"""
Money conversion utilities for Perfumes EYE.

All monetary values in the database are stored as INTEGER centavos (MXN).
This module provides safe conversion between centavos and pesos using Decimal
to avoid floating-point precision issues.

Rules:
- 1 MXN = 100 centavos
- All conversions use Decimal with explicit rounding (ROUND_HALF_UP)
- NEVER use float for monetary calculations
"""

from decimal import ROUND_HALF_UP, Decimal

# Constant: 1 peso = 100 centavos
CENTAVOS_PER_PESO = Decimal("100")


def centavos_to_pesos(centavos: int) -> Decimal:
    """
    Convert centavos (int) to pesos (Decimal with 2 decimal places).

    Args:
        centavos: Amount in centavos (e.g., 265000)

    Returns:
        Decimal representing pesos (e.g., Decimal('2650.00'))

    Examples:
        >>> centavos_to_pesos(265000)
        Decimal('2650.00')
        >>> centavos_to_pesos(1)
        Decimal('0.01')
        >>> centavos_to_pesos(999999)
        Decimal('9999.99')
    """
    if centavos < 0:
        raise ValueError("Centavos cannot be negative")
    return (Decimal(centavos) / CENTAVOS_PER_PESO).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def pesos_to_centavos(pesos: Decimal | str | float | int) -> int:
    """
    Convert pesos to centavos (int).

    Args:
        pesos: Amount in pesos (Decimal, string, float, or int)

    Returns:
        Integer centavos (e.g., 265000)

    Raises:
        ValueError: If pesos is negative or has more than 2 decimal places

    Examples:
        >>> pesos_to_centavos(Decimal('2650.00'))
        265000
        >>> pesos_to_centavos('2650.00')
        265000
        >>> pesos_to_centavos(2650)
        265000
        >>> pesos_to_centavos('0.01')
        1
    """
    if isinstance(pesos, float):
        # Convert float to string first to avoid binary floating point issues
        # e.g., 2650.00 as float might be 2649.999999...
        pesos = str(pesos)

    d = Decimal(str(pesos))

    if d < 0:
        raise ValueError("Pesos cannot be negative")

    # Check for more than 2 decimal places
    # Get the exponent (negative means decimal places)
    if d.as_tuple().exponent < -2:
        raise ValueError(f"Pesos value has more than 2 decimal places: {pesos}")

    return int((d * CENTAVOS_PER_PESO).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def format_pesos(centavos: int) -> str:
    """
    Format centavos as a human-readable MXN string.

    Args:
        centavos: Amount in centavos

    Returns:
        Formatted string like "$2,650.00 MXN"

    Examples:
        >>> format_pesos(265000)
        '$2,650.00 MXN'
        >>> format_pesos(1)
        '$0.01 MXN'
    """
    pesos = centavos_to_pesos(centavos)
    # Format with thousands separator
    return f"${pesos:,.2f} MXN"


def format_pesos_short(centavos: int) -> str:
    """
    Format centavos as a short MXN string (no currency suffix).

    Args:
        centavos: Amount in centavos

    Returns:
        Formatted string like "$2,650.00"
    """
    pesos = centavos_to_pesos(centavos)
    return f"${pesos:,.2f}"


def validate_amount_matches(centavos_db: int, centavos_provider: int) -> bool:
    """
    Validate that two centavo amounts match exactly.

    Used for webhook validation: ensure the amount reported by the payment
    provider matches the amount stored in our database.

    Args:
        centavos_db: Amount from our database (centavos)
        centavos_provider: Amount from payment provider (centavos)

    Returns:
        True if amounts match exactly
    """
    return centavos_db == centavos_provider
