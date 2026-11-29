from unittest.mock import patch

from incident_triage import triage_incident
from alert_correlator import deduplicate_alerts
from alert_correlator import correlate_alerts
from log_analyzer import analyze_logs
from mttr_analyzer import calculate_mttr
from incident_notifier import generate_notification
from auto_remediation import remediate
from recovery_validator import validate_recovery


def make_alert(app="Order API"):
    return {
        "application": app,
        "error": "HTTP 503",
        "dependency": "database",
        "severity": "CRITICAL"
    }


def test_p1_incident():
    result = triage_incident({
        "application": "Payment Service",
        "status": "CRITICAL",
        "http_status": 500
    })

    assert result["priority"] == "P1"


def test_p2_incident():
    result = triage_incident({
        "application": "Inventory Service",
        "status": "CRITICAL",
        "http_status": 503
    })

    assert result["priority"] == "P2"


def test_p3_incident():
    result = triage_incident({
        "application": "Customer Service",
        "status": "WARNING",
        "http_status": 200
    })

    assert result["priority"] == "P3"


def test_healthy_application():
    result = triage_incident({
        "application": "Order API",
        "status": "HEALTHY"
    })

    assert result is None


def test_duplicate_alerts():
    alerts = [make_alert(), make_alert(), make_alert()]

    result = deduplicate_alerts(alerts)

    assert len(result) == 1
    assert result[0]["occurrences"] == 3


def test_alert_correlation():
    alerts = [
        make_alert("Order API"),
        make_alert("Payment API"),
        make_alert("Inventory API")
    ]

    unique = deduplicate_alerts(alerts)
    result = correlate_alerts(unique)

    assert len(result) == 1
    assert result[0]["application_count"] == 3
    assert result[0]["dependency"] == "database"


def test_log_analysis(tmp_path):
    logfile = tmp_path / "application.log"

    logfile.write_text(
        "2026-11-29 10:00:01 ERROR Order-API "
        "Database connection refused\n"
        "2026-11-29 10:00:02 ERROR Order-API "
        "Database connection refused\n"
    )

    result = analyze_logs(logfile)

    assert result["total_logs"] == 2
    assert result["unique_failure_patterns"] == 1
    assert result["findings"][0]["occurrences"] == 2
    assert result["findings"][0]["failure_type"] == "DATABASE_FAILURE"


def test_mttr():
    incidents = [
        {
            "started_at": "2026-11-29T10:00:00+00:00",
            "recovered_at": "2026-11-29T10:10:00+00:00"
        },
        {
            "started_at": "2026-11-29T11:00:00+00:00",
            "recovered_at": "2026-11-29T11:20:00+00:00"
        }
    ]

    result = calculate_mttr(incidents)

    assert result["mttr_minutes"] == 15


def test_incident_notification():
    result = generate_notification({
        "application": "Payment Service",
        "priority": "P1",
        "http_status": 500,
        "recommended_action": "Investigate application logs"
    })

    assert result["response_target"] == "Immediate"
    assert result["delivery_status"] == "DRAFT_ONLY"


@patch("auto_remediation.subprocess.Popen")
@patch("auto_remediation.check_endpoint")
def test_remediation_dry_run(mock_health, mock_process):
    mock_health.return_value = {
        "status": "CRITICAL",
        "failure_type": "CONNECTION_REFUSED"
    }

    result = remediate(execute=False)

    assert result["result"] == "APPROVAL_REQUIRED"
    mock_process.assert_not_called()


@patch("auto_remediation.subprocess.Popen")
@patch("auto_remediation.check_endpoint")
def test_dns_failure_no_restart(mock_health, mock_process):
    mock_health.return_value = {
        "status": "CRITICAL",
        "failure_type": "DNS_FAILURE"
    }

    result = remediate(execute=True)

    assert result["result"] == "MANUAL_INVESTIGATION_REQUIRED"
    mock_process.assert_not_called()


@patch("recovery_validator.check_endpoint")
def test_successful_recovery(mock_health):
    mock_health.return_value = {
        "status": "HEALTHY",
        "http_status": 200,
        "response_time_ms": 25
    }

    result = validate_recovery(
        "http://localhost", attempts=5, interval=0
    )

    assert result["recovery_status"] == "STABLE"
    assert result["success_rate_percent"] == 100


@patch("recovery_validator.check_endpoint")
def test_failed_recovery(mock_health):
    mock_health.return_value = {
        "status": "CRITICAL",
        "http_status": 500,
        "response_time_ms": 25
    }

    result = validate_recovery(
        "http://localhost", attempts=3, interval=0
    )

    assert result["recovery_status"] == "UNSTABLE"
    assert result["failed_checks"] == 3
