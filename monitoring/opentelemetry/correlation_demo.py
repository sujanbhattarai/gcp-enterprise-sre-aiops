import time
import json
from datetime import datetime, timezone

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

provider = TracerProvider(
    resource=Resource.create({
        "service.name": "orders-api"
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


def write_log(level, message):
    context = trace.get_current_span().get_span_context()

    log = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "orders-api",
        "severity": level,
        "message": message,
        "trace_id": format(context.trace_id, "032x"),
        "span_id": format(context.span_id, "016x")
    }

    print(json.dumps(log))


with tracer.start_as_current_span("process-order"):

    write_log("INFO", "Order processing started")

    with tracer.start_as_current_span("database-query"):

        time.sleep(2)

        write_log("WARNING", "Slow database query detected")

    with tracer.start_as_current_span("payment-processing"):

        time.sleep(0.3)

        write_log("INFO", "Payment completed")

    write_log("INFO", "Order processing completed")


provider.shutdown()
