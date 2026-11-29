import json
import time
from datetime import datetime, timezone
from statistics import mean

from endpoint_monitor import check_endpoint


def validate_recovery(url, attempts=5, interval=2):

    if attempts < 1:
        raise ValueError("At least one check is required")

    start = time.monotonic()
    results = []

    for attempt in range(1, attempts + 1):

        result = check_endpoint(url)
        result["attempt"] = attempt

        results.append(result)

        if attempt < attempts:
            time.sleep(interval)

    successful = [
        result for result in results
        if result["status"] == "HEALTHY"
        and result["http_status"] == 200
    ]

    stable = len(successful) == attempts

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "endpoint": url,
        "total_checks": attempts,
        "successful_checks": len(successful),
        "failed_checks": attempts - len(successful),
        "success_rate_percent": round(
            len(successful) / attempts * 100, 2
        ),
        "average_response_time_ms": round(
            mean(r["response_time_ms"] for r in results),
            2
        ),
        "validation_duration_seconds": round(
            time.monotonic() - start, 2
        ),
        "recovery_status": (
            "STABLE" if stable else "UNSTABLE"
        ),
        "incident_closure_recommendation": (
            "READY_FOR_REVIEW"
            if stable
            else "CONTINUE_INVESTIGATION"
        ),
        "health_checks": results
    }


if __name__ == "__main__":

    import sys

    url = (
        sys.argv[1] if len(sys.argv) > 1
        else "http://127.0.0.1:8080/health"
    )

    report = validate_recovery(url)

    print(json.dumps(report, indent=4))
