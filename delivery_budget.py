def breaches(rows, limit):
    """Return keys for rows over the seconds limit, in priority order."""
    return [
        row["key"]
        for row in sorted(
            (row for row in rows if row["seconds"] > limit),
            key=lambda row: (-row["seconds"], row["key"]),
        )
    ]
