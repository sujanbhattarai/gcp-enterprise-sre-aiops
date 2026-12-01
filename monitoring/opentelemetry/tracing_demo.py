import time

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

resource = Resource.create({
    "service.name": "orders-api",
    "deployment.environment.name": "simulation"
})

provider = TracerProvider(resource=resource)

exporter = OTLPSpanExporter(
    endpoint="localhost:4317",
    insecure=True
)

provider.add_span_processor(
    BatchSpanProcessor(exporter)
)

trace.set_tracer_provider(provider)

tracer = trace.get_tracer("enterprise-sre")


def database_query():
    with tracer.start_as_current_span("database-query"):
        time.sleep(1.5)


def payment_processing():
    with tracer.start_as_current_span("payment-processing"):
        time.sleep(0.3)


def process_order():
    with tracer.start_as_current_span("process-order") as span:

        span.set_attribute("order.id", "ORD-1001")

        database_query()
        payment_processing()

        span.set_attribute("order.status", "success")


for i in range(5):
    process_order()
    print(f"Transaction {i + 1} completed")

provider.shutdown()

print("Traces exported to OpenTelemetry Collector")
