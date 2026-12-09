import sys
from google.api_core import exceptions


def process_object(bucket_name: str, object_name: str) -> None:
    try:
        # Invoke the Cloud Storage API call here.
        pass
    except exceptions.NotFound as err:
        print(
            f"error: object '{object_name}' not found in bucket '{bucket_name}': {err.message}",
            file=sys.stderr,
        )
        raise


if __name__ == "__main__":
    try:
        process_object("example-bucket", "input_file.txt")
    except Exception:
        raise SystemExit(1)
