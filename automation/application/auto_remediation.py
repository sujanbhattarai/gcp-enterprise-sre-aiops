import json
import sys
import time
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime, timezone

from endpoint_monitor import check_endpoint


ENDPOINT = "http://127.0.0.1:8080/health"

APP_SCRIPT = Path(
    "simulations/application/incident_server.py"
).resolve()




def remediate(execute=False):

    before = check_endpoint(ENDPOINT)

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "before": before,
        "mode": "EXECUTE" if execute else "DRY_RUN",
        "action": None,
        "result": None
    }

    if before["status"] == "HEALTHY":

        report["result"] = "NO_ACTION_REQUIRED"
        return report

    if before.get("failure_type") != "CONNECTION_REFUSED":

        report["result"] = "MANUAL_INVESTIGATION_REQUIRED"
        return report

    report["action"] = "Restart authorized local simulator"

    if not execute:

        report["result"] = "APPROVAL_REQUIRED"
        return report

    if not APP_SCRIPT.is_file():
        report["result"] = "APPLICATION_SCRIPT_MISSING"
        return report

    with tempfile.NamedTemporaryFile(
        mode="a", prefix="sre-remediation-",
        suffix=".log", delete=False
    ) as logfile:
        report["log_file"] = logfile.name

        process = subprocess.Popen(
            [sys.executable, str(APP_SCRIPT)],
            stdout=logfile,
            stderr=logfile,
            start_new_session=True
        )

    report["process_id"] = process.pid

    for attempt in range(3):

        time.sleep(2)

        after = check_endpoint(ENDPOINT)

        report["after"] = after
        report["validation_attempts"] = attempt + 1

        if after["status"] == "HEALTHY":

            report["result"] = "RECOVERED"
            return report

        if process.poll() is not None:
            break

    report["result"] = "RECOVERY_FAILED_ESCALATE"

    return report


if __name__ == "__main__":

    report = remediate(
        execute="--execute" in sys.argv
    )

    print(json.dumps(report, indent=4))
