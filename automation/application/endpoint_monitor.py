import json
import sys
import time
import socket
import urllib.request
import urllib.error
from urllib.parse import urlsplit


def check_endpoint(url):
    parsed = urlsplit(url)

    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only valid HTTP and HTTPS URLs are allowed")

    start = time.monotonic()

    report = {
        "endpoint": url,
        "http_status": None,
        "response_time_ms": None,
        "status": "UNKNOWN",
        "error": None
    }

    try:
        with urllib.request.urlopen(url, timeout=5) as response:  # nosec B310
            report["http_status"] = response.status
            report["status"] = "HEALTHY"

    except urllib.error.HTTPError as error:
        report["http_status"] = error.code
        report["status"] = "CRITICAL"
        report["error"] = str(error)

    except (urllib.error.URLError, TimeoutError) as error:
        reason = getattr(error, "reason", error)

        report["status"] = "CRITICAL"
        report["error"] = str(reason)

        if isinstance(reason, socket.gaierror):
            report["failure_type"] = "DNS_FAILURE"

        elif isinstance(reason, TimeoutError):
            report["failure_type"] = "TIMEOUT"

        elif isinstance(reason, ConnectionRefusedError):
            report["failure_type"] = "CONNECTION_REFUSED"

        else:
            report["failure_type"] = "CONNECTION_FAILURE"

    elapsed = (time.monotonic() - start) * 1000
    report["response_time_ms"] = round(elapsed, 2)

    if report["status"] == "HEALTHY" and elapsed >= 1000:
        report["status"] = "WARNING"
        report["error"] = "Elevated response latency"

    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: endpoint_monitor.py URL")

    print(json.dumps(check_endpoint(sys.argv[1]), indent=4))
