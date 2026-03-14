"""
Service B - Pricing Service
Simulates the MES pricing calculation service
"""

from flask import Flask, jsonify
import os
import random
import time

# OpenTelemetry imports
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.instrumentation.flask import FlaskInstrumentor

# Configure OpenTelemetry
resource = Resource(attributes={
    SERVICE_NAME: "pricing-service",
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

# Instrument Flask
FlaskInstrumentor().instrument_app(app)


@app.route("/calculate-price")
def calculate_price():
    """
    Calculate price for a jewelry item
    Simulates 3D model processing with random delay
    """
    with tracer.start_as_current_span("calculate-jewelry-price") as span:
        # Simulate 3D model complexity
        polygon_count = random.randint(1000, 100000)
        complexity = "low" if polygon_count < 10000 else "medium" if polygon_count < 50000 else "high"

        span.set_attribute("model.polygon_count", polygon_count)
        span.set_attribute("model.complexity", complexity)

        # Simulate price calculation based on complexity
        with tracer.start_as_current_span("load-3d-model") as load_span:
            load_time = random.uniform(0.01, 0.1)
            time.sleep(load_time)
            load_span.set_attribute("model.load_time_ms", int(load_time * 1000))
            load_span.add_event("3D model loaded from S3")

        with tracer.start_as_current_span("analyze-materials") as materials_span:
            # Simulate material analysis
            materials = ["gold", "silver", "platinum"]
            selected_material = random.choice(materials)
            materials_span.set_attribute("material.type", selected_material)

            material_prices = {"gold": 50, "silver": 20, "platinum": 80}
            base_price = material_prices[selected_material]
            materials_span.set_attribute("material.base_price", base_price)

        with tracer.start_as_current_span("compute-final-price") as compute_span:
            # Simulate computation with delay based on complexity
            if complexity == "high":
                compute_time = random.uniform(0.1, 0.3)
            elif complexity == "medium":
                compute_time = random.uniform(0.05, 0.1)
            else:
                compute_time = random.uniform(0.01, 0.05)

            time.sleep(compute_time)

            # Calculate final price
            complexity_multiplier = {"low": 1.0, "medium": 1.5, "high": 2.0}
            final_price = base_price * complexity_multiplier[complexity] * (polygon_count / 10000)

            compute_span.set_attribute("pricing.compute_time_ms", int(compute_time * 1000))
            compute_span.set_attribute("pricing.final_price", round(final_price, 2))
            compute_span.add_event("Price calculation completed")

        span.set_attribute("pricing.status", "success")
        span.set_attribute("pricing.currency", "USD")

        return jsonify({
            "status": "success",
            "price": round(final_price, 2),
            "currency": "USD",
            "material": selected_material,
            "complexity": complexity,
            "polygon_count": polygon_count
        })


@app.route("/health")
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "pricing-service"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
