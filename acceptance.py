from collections.abc import Mapping


def is_accepted(record: Mapping[str, str]) -> bool:
    """Return whether the record is ready and has a test receipt."""
    return record.get("phase") == "ready" and record.get("evidence") == "test receipt"
