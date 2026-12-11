"""
Payment provider factory.

Creates and manages payment provider instances based on configuration.
"""

from app.core.config import settings
from app.models.order import PaymentProvider
from app.services.payments.base import PaymentProviderProtocol
from app.services.payments.sandbox import SandboxPaymentProvider

# Provider instances (singletons)
_providers: dict[PaymentProvider, PaymentProviderProtocol] = {}


def get_provider(provider: PaymentProvider) -> PaymentProviderProtocol:
    """
    Get a payment provider instance by enum value.

    Args:
        provider: The PaymentProvider enum value

    Returns:
        Payment provider instance implementing PaymentProviderProtocol

    Raises:
        ValueError: If provider is not supported or not configured
    """
    # Return cached instance if available
    if provider in _providers:
        return _providers[provider]

    # Create new instance
    if provider == PaymentProvider.SANDBOX:
        instance = SandboxPaymentProvider()
    elif provider == PaymentProvider.MERCADO_PAGO:
        # Will be implemented in Phase 2
        raise NotImplementedError(
            "Mercado Pago provider not yet implemented. Use SANDBOX for testing."
        )
    elif provider == PaymentProvider.CONEKTA:
        # Will be implemented in Phase 3
        raise NotImplementedError(
            "Conekta provider not yet implemented. Use SANDBOX for testing."
        )
    else:
        raise ValueError(f"Unknown payment provider: {provider}")

    # Cache and return
    _providers[provider] = instance
    return instance


def get_enabled_providers() -> list[PaymentProvider]:
    """
    Get list of enabled payment providers from settings.

    Returns:
        List of PaymentProvider enum values that are enabled
    """
    enabled = []
    for name in settings.PAYMENTS_ENABLED_PROVIDERS:
        try:
            enabled.append(PaymentProvider(name.lower()))
        except ValueError:
            # Skip unknown providers
            pass
    return enabled


def is_provider_enabled(provider: PaymentProvider) -> bool:
    """Check if a provider is enabled in settings."""
    return provider in get_enabled_providers()


def get_default_provider() -> PaymentProvider | None:
    """
    Get the first enabled provider, or SANDBOX if none enabled (for development).

    Returns:
        Default PaymentProvider or None if no providers available
    """
    enabled = get_enabled_providers()
    if enabled:
        return enabled[0]

    # In development, allow sandbox as fallback
    if settings.APP_ENV == "development":
        return PaymentProvider.SANDBOX

    return None


def clear_provider_cache() -> None:
    """Clear the provider instance cache (mainly for testing)."""
    _providers.clear()


def validate_provider_config(provider: PaymentProvider) -> list[str]:
    """
    Validate that a provider has all required configuration.

    Args:
        provider: The provider to validate

    Returns:
        List of error messages (empty if valid)
    """
    errors = []

    if provider == PaymentProvider.MERCADO_PAGO:
        if not settings.MERCADO_PAGO_ACCESS_TOKEN:
            errors.append("MERCADO_PAGO_ACCESS_TOKEN is not set")
        if not settings.MERCADO_PAGO_PUBLIC_KEY:
            errors.append("MERCADO_PAGO_PUBLIC_KEY is not set")
        if not settings.MERCADO_PAGO_WEBHOOK_SECRET:
            errors.append("MERCADO_PAGO_WEBHOOK_SECRET is not set")

    elif provider == PaymentProvider.CONEKTA:
        if not settings.CONEKTA_PRIVATE_KEY:
            errors.append("CONEKTA_PRIVATE_KEY is not set")
        if not settings.CONEKTA_WEBHOOK_SECRET:
            errors.append("CONEKTA_WEBHOOK_SECRET is not set")

    elif provider == PaymentProvider.SANDBOX:
        # Sandbox needs no external config
        pass

    return errors
