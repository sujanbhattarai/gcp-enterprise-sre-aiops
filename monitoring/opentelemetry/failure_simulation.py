import time
import sys

from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

provider = TracerProvider(
    resource=Resource.create({
        "service.name": "orders-api",
        "deployment.environment.name": "simulation"
    })
)

provider.add_span_processor(
    BatchSpanProcessor(
        OTLPSpanExporter(
            endpoint="localhost:4317",
            insecure=True
        )
    )
)

trace.set_tracer_provider(provider)
tracer = trace.get_tracer("enterprise-sre")


def database_query(scenario):

    with tracer.start_as_current_span("database-query"):

        if scenario == "database_timeout":
            time.sleep(2)
            raise TimeoutError("Database connection timed out")

        elif scenario == "slow_database":
            time.sleep(3)

        else:
            time.sleep(0.2)


def payment_processing(scenario):

    with tracer.start_as_current_span("payment-processing"):

        if scenario == "payment_failure":
            raise ConnectionError("Payment service unavailable")

        time.sleep(0.3)


def process_order(scenario):

    with tracer.start_as_current_span("process-order") as span:

        span.set_attribute("incident.scenario", scenario)

        try:
            database_query(scenario)
            payment_processing(scenario)

            span.set_attribute("order.status", "success")
            span.set_status(Status(StatusCode.OK))

            print(f"[SUCCESS] {scenario}")

        except Exception as error:

            span.record_exception(error)
            span.set_status(
                Status(StatusCode.ERROR, str(error))
            )

            span.set_attribute("order.status", "failed")

            print(f"[FAILED] {scenario}: {error}")


scenario = sys.argv[1] if len(sys.argv) > 1 else "normal"

process_order(scenario)

provider.shutdown()
