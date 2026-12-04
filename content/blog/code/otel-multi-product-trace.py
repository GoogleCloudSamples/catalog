import os
import sys

from google.api_core.exceptions import GoogleAPICallError
from google.cloud import firestore, secretmanager
from opentelemetry import trace
from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
from opentelemetry.instrumentation.grpc import GrpcInstrumentorClient
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def verify_and_record_secret(
    project_id: str = "example-project-id",
    secret_id: str = "example-secret-id",
    database_id: str = "(default)",
) -> None:
    provider = TracerProvider()
    provider.add_span_processor(
        BatchSpanProcessor(CloudTraceSpanExporter(project_id=project_id))
    )
    trace.set_tracer_provider(provider)
    os.environ["GOOGLE_SDK_PYTHON_TRACING_ENABLED"] = "true"
    GrpcInstrumentorClient().instrument()

    tracer = trace.get_tracer("service.audit")
    secret_client = secretmanager.SecretManagerServiceClient()
    db = firestore.Client(project=project_id, database=database_id)
    name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"

    try:
        with tracer.start_as_current_span("verify-and-record-secret"):
            version = secret_client.get_secret_version(request={"name": name})
            db.collection("secret_audits").document(secret_id).set(
                {
                    "secret_version": version.name,
                    "state": version.state.name,
                }
            )
            print(
                f"Recorded audit entry for {version.name} (state: {version.state.name})"
            )
    except GoogleAPICallError as err:
        print(
            f"error: failed to verify and record secret '{secret_id}': {err.message}",
            file=sys.stderr,
        )
    finally:
        provider.shutdown()
