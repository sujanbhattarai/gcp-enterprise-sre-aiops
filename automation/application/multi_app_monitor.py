import json
from datetime import datetime, timezone

from endpoint_monitor import check_endpoint


def monitor_applications(applications):

    results = []

    summary = {
        "HEALTHY": 0,
        "WARNING": 0,
        "CRITICAL": 0,
        "UNKNOWN": 0
    }

    for application in applications:

        result = check_endpoint(application["url"])

        result["application"] = application["name"]

        summary[result["status"]] += 1

        results.append(result)

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_applications": len(applications),
        "summary": summary,
        "applications": results
    }

    return report


if __name__ == "__main__":

    with open("config/applications.json") as file:
        applications = json.load(file)

    report = monitor_applications(applications)

    print(json.dumps(report, indent=4))
