import com.google.cloud.storage.StorageException;

public final class BatchWorker {
  public static void processObject(String bucketName, String objectName) {
    try {
      // Invoke the Cloud Storage API call here.
    } catch (StorageException err) {
      System.err.printf(
          "error: failed to process '%s' in bucket '%s': %s%n",
          objectName, bucketName, err.getMessage());
      throw err;
    }
  }

  public static void main(String[] args) {
    // Propagating an unchecked exception exits with status 1 without System.exit.
    processObject("example-bucket", "input_file.txt");
  }
}
