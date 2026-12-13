def rollup(rows):
    """Aggregate delivery records by team."""
    totals = {}
    for row in rows:
        team = row["team"]
        if team not in totals:
            totals[team] = {"count": 0, "total": 0, "max": 0}

        summary = totals[team]
        seconds = row["seconds"]
        summary["count"] += 1
        summary["total"] += seconds
        summary["max"] = max(summary["max"], seconds)

    return totals
