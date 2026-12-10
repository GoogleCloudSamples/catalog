<?php

use Google\Cloud\Core\Exception\NotFoundException;

function process_object(string $bucketName, string $objectName): void
{
    try {
        // Invoke the Cloud Storage API call here.
    } catch (NotFoundException $e) {
        fwrite(
            STDERR,
            sprintf(
                "error: object '%s' not found in bucket '%s': %s\n",
                $objectName,
                $bucketName,
                $e->getMessage()
            )
        );
        throw $e;
    }
}

if (PHP_SAPI === 'cli' && realpath($argv[0] ?? '') === __FILE__) {
    try {
        process_object('example-bucket', 'input_file.txt');
    } catch (NotFoundException) {
        exit(1);
    }
}
