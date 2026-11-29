import json
from pathlib import Path
from datetime import datetime, timezone


ESCALATION_POLICY = {
    "P1": {
        "teams": "SRE, Application Team, Incident Manager",
        "response": "Immediate"
    },
    "P2": {
        "teams": "SRE and Application Team",
        "response": "15 minutes"
    },
    "P3": {
        "teams": "Application Support Team",
        "response": "60 minutes"
    },
    "P4": {
        "teams": "Operations Team",
        "response": "Business hours"
    }
}


def generate_notification(incident):

    priority = incident["priority"]
    application = incident["application"]

    policy = ESCALATION_POLICY[priority]

    notification = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "subject": f"[{priority}] Application Incident - {application}",
        "application": application,
        "priority": priority,
        "status": "INVESTIGATING",
        "http_status": incident.get("http_status"),
        "failure_type": incident.get("failure_type"),
        "notify_teams": policy["teams"],
        "response_target": policy["response"],
        "business_impact": "Pending assessment",
        "recommended_action": incident["recommended_action"],
        "delivery_status": "DRAFT_ONLY"
    }

    return notification


def generate_recovery_notification(application, recovery):

    if recovery["recovery_status"] != "STABLE":
        return None

    return {
        "subject": f"[RECOVERY] {application}",
        "status": "RECOVERY_VALIDATED",
        "successful_checks": recovery["successful_checks"],
        "total_checks": recovery["total_checks"],
        "success_rate": recovery["success_rate_percent"],
        "message": "Health checks passed. Incident closure requires review.",
        "delivery_status": "DRAFT_ONLY"
    }


def main():

    report_path = Path(
        "reports/application/incident-investigation.json"
    )

    report = json.loads(report_path.read_text())

    notifications = [
        generate_notification(incident)
        for incident in report["prioritized_incidents"]
    ]

    result = {
        "mode": "SIMULATION",
        "total_notifications": len(notifications),
        "notifications": notifications
    }

    output = Path(
        "reports/application/incident-notifications.json"
    )

    output.parent.mkdir(parents=True, exist_ok=True)

    output.write_text(json.dumps(result, indent=4))

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()
