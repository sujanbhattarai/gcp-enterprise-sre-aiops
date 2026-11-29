import json
import re
import sys
from collections import Counter, defaultdict


PATTERNS = {
    "DATABASE_FAILURE": r"database.*connection",
    "TIMEOUT": r"timeout|timed out",
    "AUTHENTICATION_FAILURE": r"authentication failed",
    "MEMORY_EXHAUSTION": r"out of memory|oomkilled",
    "APPLICATION_EXCEPTION": r"exception|traceback",
    "HIGH_LATENCY": r"high response latency"
}


RECOMMENDATIONS = {
    "DATABASE_FAILURE": "Check database health and connectivity",
    "TIMEOUT": "Investigate network and dependency latency",
    "AUTHENTICATION_FAILURE": "Check credentials and permissions",
    "MEMORY_EXHAUSTION": "Investigate memory limits and consumption",
    "APPLICATION_EXCEPTION": "Review stack traces and recent deployments",
    "HIGH_LATENCY": "Investigate application performance",
    "UNKNOWN_ERROR": "Review detailed application logs"
}


def analyze_logs(file_path):

    levels = Counter()
    errors = Counter()
    applications = defaultdict(set)
    total_logs = 0
    unparsed_logs = 0

    with open(file_path) as file:

        for line in file:

            total_logs += 1
            parts = line.strip().split(maxsplit=4)

            if len(parts) < 5:
                unparsed_logs += 1
                continue

            date, timestamp, level, app, message = parts

            levels[level] += 1

            if level not in {"WARNING", "ERROR", "CRITICAL"}:
                continue

            category = "UNKNOWN_ERROR"

            for name, pattern in PATTERNS.items():

                if re.search(pattern, message, re.IGNORECASE):
                    category = name
                    break

            errors[category] += 1
            applications[category].add(app)

    findings = []

    for category, count in errors.most_common():

        findings.append({
            "failure_type": category,
            "occurrences": count,
            "affected_applications": sorted(
                applications[category]
            ),
            "recommended_action": RECOMMENDATIONS[category]
        })

    return {
        "total_logs": total_logs,
        "unparsed_logs": unparsed_logs,
        "log_levels": dict(levels),
        "unique_failure_patterns": len(errors),
        "findings": findings
    }


if __name__ == "__main__":

    if len(sys.argv) != 2:
        sys.exit("Usage: log_analyzer.py LOG_FILE")

    report = analyze_logs(sys.argv[1])

    print(json.dumps(report, indent=4))
