def normalize(values):
    """Return distinct nonempty values in first-seen order."""
    return list(dict.fromkeys(value for value in values if value))
