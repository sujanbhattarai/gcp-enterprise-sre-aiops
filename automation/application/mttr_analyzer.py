import json
from statistics import mean
from datetime import datetime


def calculate_mttr(incidents):

    durations = []

    for incident in incidents:

        if not incident.get("recovered_at"):
            continue

        start = datetime.fromisoformat(
            incident["started_at"]
        )

        end = datetime.fromisoformat(
            incident["recovered_at"]
        )

        minutes = (end - start).total_seconds() / 60

        if minutes < 0:
            raise ValueError("Invalid incident timestamps")

        durations.append(minutes)

    return {
        "total_incidents": len(incidents),
        "recovered_incidents": len(durations),
        "unresolved_incidents": (
            len(incidents) - len(durations)
        ),
        "mttr_minutes": round(
            mean(durations), 2
        ) if durations else None,
        "fastest_recovery_minutes": (
            min(durations) if durations else None
        ),
        "slowest_recovery_minutes": (
            max(durations) if durations else None
        )
    }


if __name__ == "__main__":

    incidents = [
        {
            "id": "INC001",
            "started_at": "2026-11-29T10:00:00+00:00",
            "recovered_at": "2026-11-29T10:10:00+00:00"
        },
        {
            "id": "INC002",
            "started_at": "2026-11-29T11:00:00+00:00",
            "recovered_at": "2026-11-29T11:20:00+00:00"
        },
        {
            "id": "INC003",
            "started_at": "2026-11-29T12:00:00+00:00",
            "recovered_at": "2026-11-29T12:05:00+00:00"
        }
    ]

    print(json.dumps(
        calculate_mttr(incidents), indent=4
    ))
