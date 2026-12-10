package main

import (
	"context"
	"fmt"
	"os"
)

func processObject(ctx context.Context, bucketName, objectName string) error {
	// Invoke the Cloud Storage API call and return wrapped errors.
	return fmt.Errorf("object %q not found in bucket %q", objectName, bucketName)
}

func main() {
	if err := processObject(context.Background(), "example-bucket", "input_file.txt"); err != nil {
		fmt.Fprintf(os.Stderr, "error: %v\n", err)
		os.Exit(1)
	}
}
