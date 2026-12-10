require "google/cloud/errors"

def process_object bucket_name:, object_name:
  # Invoke the Cloud Storage API call here.
rescue Google::Cloud::NotFoundError => e
  warn "error: object '#{object_name}' not found in bucket '#{bucket_name}': #{e.message}"
  raise
end

if $PROGRAM_NAME == __FILE__
  begin
    process_object bucket_name: "example-bucket", object_name: "input_file.txt"
  rescue Google::Cloud::Error
    exit 1
  end
end
