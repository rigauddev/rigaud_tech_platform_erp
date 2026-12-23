import re

from app.modules.customers.domain.exceptions import CustomerInvalidDataError


def normalize_text(value: str, field: str, *, max_length: int) -> str:
    normalized = " ".join(value.strip().split())
    if not normalized or len(normalized) > max_length:
        raise CustomerInvalidDataError(f"Invalid {field}.")
    return normalized


def normalize_optional_text(value: str | None, field: str, *, max_length: int) -> str | None:
    if value is None:
        return None
    return normalize_text(value, field, max_length=max_length)


def normalize_document(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = re.sub(r"\D", "", value)
    if len(normalized) not in {11, 14}:
        raise CustomerInvalidDataError("Invalid document.")
    return normalized


def normalize_email(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    if "@" not in normalized or len(normalized) > 320:
        raise CustomerInvalidDataError("Invalid email.")
    return normalized


def normalize_phone(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = re.sub(r"\D", "", value)
    if len(normalized) < 8 or len(normalized) > 15:
        raise CustomerInvalidDataError("Invalid phone.")
    return normalized
