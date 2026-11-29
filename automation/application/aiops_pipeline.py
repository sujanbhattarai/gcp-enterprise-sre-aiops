import argparse
import json
import time
from pathlib import Path
from datetime import datetime, timezone

from incident_investigator import investigate_incident
from incident_notifier import generate_notification
from auto_remediation import remediate
from recovery_validator import validate_recovery


def run_pipeline(enable_ai=False, execute=False):

    start = time.monotonic()

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "environment": "LOCAL_SIMULATION",
        "pipeline_status": "RUNNING",
        "stages": {},
        "errors": []
    }

    output_dir = Path("reports/application")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Stage 1: Automated incident investigation

    print("[1/6] Investigating applications...")

    investigation = investigate_incident()

    report["stages"]["investigation"] = investigation

    incidents = investigation["prioritized_incidents"]

    # Stage 2: AI-powered RCA

    print("[2/6] Processing RCA...")

    if enable_ai and incidents:

        try:
            from incident_rca import generate_rca

            rca = generate_rca(investigation)

            rca_file = output_dir / "pipeline-rca.md"

            rca_file.write_text(
                "# Preliminary RCA - Review Required\n\n" + rca,
                encoding="utf-8"
            )

            report["stages"]["rca"] = {
                "status": "GENERATED",
                "file": str(rca_file)
            }

        except Exception as error:

            report["errors"].append({
                "stage": "RCA",
                "error": type(error).__name__
            })

            report["stages"]["rca"] = {
                "status": "FAILED"
            }

    else:

        report["stages"]["rca"] = {
            "status": "SKIPPED"
        }

    # Stage 3: Generate incident notifications

    print("[3/6] Generating notifications...")

    notifications = [
        generate_notification(incident)
        for incident in incidents
    ]

    report["stages"]["notifications"] = notifications

    # Stage 4: Controlled remediation

    print("[4/6] Evaluating remediation...")

    remediation = remediate(execute=execute)

    report["stages"]["remediation"] = remediation

    # Stage 5: Recovery validation

    print("[5/6] Validating application health...")

    recovery = validate_recovery(
        "http://127.0.0.1:8080/health"
    )

    report["stages"]["recovery"] = recovery

    # Stage 6: Final reporting

    print("[6/6] Generating final report...")

    report["execution_time_seconds"] = round(
        time.monotonic() - start, 2
    )

    report["pipeline_status"] = (
        "COMPLETED_WITH_ERRORS"
        if report["errors"]
        else "COMPLETED"
    )

    report["incident_status"] = (
        "REVIEW_REQUIRED"
        if incidents
        else "NO_ENDPOINT_INCIDENTS_DETECTED"
    )

    output = output_dir / "aiops-pipeline-report.json"

    output.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\n===== AIOPS PIPELINE SUMMARY =====")

    print("Applications monitored:",
          investigation["incident_summary"]["applications_monitored"])

    print("Incidents detected:", len(incidents))

    print("Notifications generated:", len(notifications))

    print("Remediation:", remediation["result"])

    print("Recovery:", recovery["recovery_status"])

    print("Pipeline status:", report["pipeline_status"])

    print("Incident status:", report["incident_status"])

    print("Execution time:",
          report["execution_time_seconds"], "seconds")

    print("Report:", output)

    return report


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--ai", action="store_true")
    parser.add_argument("--execute", action="store_true")

    args = parser.parse_args()

    run_pipeline(
        enable_ai=args.ai,
        execute=args.execute
    )
