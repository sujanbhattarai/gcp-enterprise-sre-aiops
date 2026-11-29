import json
from collections import defaultdict


def deduplicate_alerts(alerts):
    unique = {}

    for alert in alerts:
        key = (
            alert["application"],
            alert["error"],
            alert["dependency"],
            alert["severity"]
        )

        if key not in unique:
            unique[key] = {
                **alert,
                "occurrences": 0
            }

        unique[key]["occurrences"] += 1

    return list(unique.values())


def correlate_alerts(alerts):
    groups = defaultdict(list)

    for alert in alerts:
        groups[alert["dependency"]].append(alert)

    incidents = []

    for dependency, items in groups.items():
        applications = sorted({
            item["application"] for item in items
        })

        severity = (
            "CRITICAL"
            if any(
                item["severity"] == "CRITICAL"
                for item in items
            )
            else "WARNING"
        )

        incidents.append({
            "dependency": dependency,
            "affected_applications": applications,
            "application_count": len(applications),
            "alert_count": sum(
                item["occurrences"] for item in items
            ),
            "severity": severity,
            "suspected_root_cause": (
                f"Potential shared dependency issue: {dependency}"
            ),
            "recommended_action": (
                f"Investigate health of {dependency}"
            )
        })

    return incidents


if __name__ == "__main__":
    with open("simulations/alerts/sample_alerts.json") as file:
        alerts = json.load(file)

    unique_alerts = deduplicate_alerts(alerts)
    incidents = correlate_alerts(unique_alerts)

    report = {
        "total_alerts": len(alerts),
        "unique_alerts": len(unique_alerts),
        "duplicates_removed": len(alerts) - len(unique_alerts),
        "correlated_incident_groups": len(incidents),
        "incidents": incidents
    }

    print(json.dumps(report, indent=4))
