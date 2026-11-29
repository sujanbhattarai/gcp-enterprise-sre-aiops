import json
from multi_app_monitor import monitor_applications


CRITICAL_APPLICATIONS = {
    "Payment Service",
    "Order API"
}


def triage_incident(application):

    name = application["application"]
    status = application["status"]
    http_code = application.get("http_status")
    failure = application.get("failure_type")

    if status == "HEALTHY":
        return None

    if status == "CRITICAL":
        priority = (
            "P1" if name in CRITICAL_APPLICATIONS
            else "P2"
        )

    elif status == "WARNING":
        priority = "P3"

    else:
        priority = "P4"

    if failure == "DNS_FAILURE":
        action = "Investigate DNS and service discovery"

    elif failure == "CONNECTION_REFUSED":
        action = "Check application process and listening port"

    elif failure == "TIMEOUT":
        action = "Investigate network and dependency latency"

    elif http_code == 500:
        action = "Investigate application logs and exceptions"

    elif http_code == 503:
        action = "Check backend availability and service health"

    elif http_code == 504:
        action = "Investigate upstream response time"

    elif status == "WARNING":
        action = "Investigate application performance metrics"

    else:
        action = "Collect additional diagnostic information"

    return {
        "application": name,
        "priority": priority,
        "status": status,
        "http_status": http_code,
        "failure_type": failure,
        "recommended_action": action
    }


def generate_incident_queue(report):

    incidents = []

    for application in report["applications"]:
        incident = triage_incident(application)

        if incident:
            incidents.append(incident)

    return sorted(
        incidents,
        key=lambda item: item["priority"]
    )


if __name__ == "__main__":

    with open("config/applications.json") as file:
        applications = json.load(file)

    report = monitor_applications(applications)
    incidents = generate_incident_queue(report)

    result = {
        "total_incidents": len(incidents),
        "incidents": incidents
    }

    print(json.dumps(result, indent=4))
