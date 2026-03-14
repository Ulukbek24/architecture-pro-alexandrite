"""
Service A - Order Service
Simulates the Shop API that receives orders and calls the Pricing Service (Service B)
"""

from flask import Flask, jsonify
import requests
import os

# OpenTelemetry imports
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

# Configure OpenTelemetry
resource = Resource(attributes={
    SERVICE_NAME: "order-service",
    "service.version": "1.0.0",
    "deployment.environment": "development"
})

# Set up the tracer provider
trace.set_tracer_provider(TracerProvider(resource=resource))

# Configure OTLP exporter to send traces to Jaeger
otlp_exporter = OTLPSpanExporter(
    endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://jaeger:4317"),
    insecure=True
)

# Add the span processor
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(otlp_exporter)
)

# Get tracer
tracer = trace.get_tracer(__name__)

# Create Flask app
app = Flask(__name__)

# Instrument Flask and requests library
FlaskInstrumentor().instrument_app(app)
RequestsInstrumentor().instrument()

# Service B URL
SERVICE_B_URL = os.getenv("SERVICE_B_URL", "http://service-b:8080")


@app.route("/")
def index():
    """
    Main endpoint - creates an order and calls pricing service
    """
    with tracer.start_as_current_span("create-order") as span:
        # Add business attributes to span
        order_id = "ORD-12345"
        customer_id = "CUST-001"

        span.set_attribute("order.id", order_id)
        span.set_attribute("customer.id", customer_id)
        span.set_attribute("order.type", "custom")

        # Simulate order creation
        with tracer.start_as_current_span("validate-order"):
            # Validation logic would go here
            span.add_event("Order validated successfully")

        # Call Service B (Pricing Service)
        with tracer.start_as_current_span("call-pricing-service") as pricing_span:
            pricing_span.set_attribute("service.target", "pricing-service")

            try:
                response = requests.get(f"{SERVICE_B_URL}/calculate-price")
                price_data = response.json()

                pricing_span.set_attribute("pricing.status", "success")
                pricing_span.set_attribute("pricing.amount", price_data.get("price", 0))

            except Exception as e:
                pricing_span.set_attribute("error", True)
                pricing_span.set_attribute("error.message", str(e))
                return jsonify({
                    "status": "error",
                    "message": f"Failed to get price: {str(e)}"
                }), 500

        # Complete the order
        with tracer.start_as_current_span("complete-order") as complete_span:
            complete_span.set_attribute("order.status", "PRICE_CALCULATED")
            complete_span.add_event("Order status updated")

        return jsonify({
            "status": "success",
            "order_id": order_id,
            "customer_id": customer_id,
            "price": price_data.get("price"),
            "message": "Order created and priced successfully"
        })


@app.route("/health")
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "order-service"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
