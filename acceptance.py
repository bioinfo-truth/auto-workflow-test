from collections.abc import Mapping
from typing import Optional


def rejection_reason(record: Mapping[str, str]) -> Optional[str]:
    """Return the first failed acceptance check, or None for an accepted record."""
    if record.get("phase") == "ready":
        if record.get("evidence") == "test receipt":
            return None
        return "evidence_mismatch"
    return "phase_not_ready"


def is_accepted(record: Mapping[str, str]) -> bool:
    """Return whether the record is ready and has a test receipt."""
    return rejection_reason(record) is None
