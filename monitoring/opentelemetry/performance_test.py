import time
import sys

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

mode = sys.argv[1] if len(sys.argv) > 1 else "before"

database_delay = 3 if mode == "before" else 0.2

start = time.perf_counter()

with tracer.start_as_current_span("performance-test") as span:

    span.set_attribute("performance.mode", mode)

    with tracer.start_as_current_span("database-query"):
        time.sleep(database_delay)

    with tracer.start_as_current_span("payment-processing"):
        time.sleep(0.3)

    duration = (time.perf_counter() - start) * 1000

    span.set_attribute("transaction.duration_ms", duration)

    print(f"Mode: {mode}")
    print(f"Transaction latency: {duration:.2f} ms")

provider.shutdown()
