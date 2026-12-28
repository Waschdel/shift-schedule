"""Validation of the shift types entered in the options flow."""

from collections.abc import Iterable, Mapping

from custom_components.shift_schedule.logic import is_valid_code, is_valid_name


def validate_shift_types(shift_types: Iterable[Mapping[str, str]]) -> str | None:
    """
    Check that every shift type can be entered and none is ambiguous.

    Returns:
        The error's translation key, or None when all are fine.

    """
    seen: set[str] = set()
    for shift_type in shift_types:
        code, name = shift_type["code"].strip(), shift_type["name"].strip()
        if not is_valid_code(code):
            return "invalid_code"
        if not is_valid_name(name):
            return "invalid_name"
        keys = {code.casefold(), name.casefold()}
        if keys & seen:
            return "duplicate_shift_type"
        seen |= keys
    return None


__all__ = ["validate_shift_types"]
