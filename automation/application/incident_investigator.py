import json
from datetime import datetime, timezone

from multi_app_monitor import monitor_applications
from incident_triage import generate_incident_queue
from alert_correlator import (
    deduplicate_alerts,
    correlate_alerts
)
from log_analyzer import analyze_logs


def investigate_incident():

    with open("config/applications.json") as file:
        applications = json.load(file)

    with open("simulations/alerts/sample_alerts.json") as file:
        alerts = json.load(file)

    health_report = monitor_applications(applications)

    incident_queue = generate_incident_queue(
        health_report
    )

    unique_alerts = deduplicate_alerts(alerts)

    correlated_incidents = correlate_alerts(
        unique_alerts
    )

    log_report = analyze_logs(
        "simulations/logs/application.log"
    )

    priorities = [
        incident["priority"]
        for incident in incident_queue
    ]

    if "P1" in priorities:
        severity = "CRITICAL"
    elif "P2" in priorities:
        severity = "HIGH"
    elif "P3" in priorities:
        severity = "WARNING"
    elif "P4" in priorities:
        severity = "UNKNOWN"
    else:
        severity = "HEALTHY"

    report = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "incident_summary": {
            "severity": severity,
            "applications_monitored": len(applications),
            "application_health": health_report["summary"],
            "active_incidents": len(incident_queue),
            "highest_priority": (
                min(priorities) if priorities else None
            ),
            "raw_alerts": len(alerts),
            "unique_alerts": len(unique_alerts),
            "duplicates_removed": (
                len(alerts) - len(unique_alerts)
            ),
            "correlated_groups": len(correlated_incidents),
            "logs_analyzed": log_report["total_logs"]
        },

        "application_health": health_report,
        "prioritized_incidents": incident_queue,
        "correlated_alerts": correlated_incidents,
        "log_analysis": log_report,

        "evidence_source": "Synthetic laboratory data"
    }

    return report


if __name__ == "__main__":

    report = investigate_incident()

    print(json.dumps(report, indent=4))
