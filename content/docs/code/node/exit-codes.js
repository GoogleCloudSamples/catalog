import {pathToFileURL} from 'node:url';

export async function processObject(bucketName, objectName) {
  try {
    // Invoke the Cloud Storage API call here.
  } catch (err) {
    console.error(
      `error: failed to process '${objectName}' in bucket '${bucketName}': ${err.message}`
    );
    throw err;
  }
}

if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  processObject('example-bucket', 'input_file.txt').catch(() => {
    process.exitCode = 1;
  });
}
