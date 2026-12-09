---
date: '2026-12-09T09:00:00-08:00'
draft: false
title: 'Authoring Samples: Runnable Workloads'
description: 'Extra rules for containerized and batch workload samples: entrypoint separation, exit codes, runtime lifecycle, environment defaults, and Buildpacks.'
weight: 4
---

This section of the guide presents additional practices for runnable container
and batch workloads (such as Cloud Run jobs and Cloud Run services) that
developers deploy as complete applications rather than copying as isolated
[API operation snippets](api-samples.md).

### Defining Runnable Workload Samples {#defining-runnable-workloads}

**{{< icon "template" >}}Runnable Workload Sample:** A deployable application
or batch worker (source files, dependency manifest, and optional container
configuration) that runs on a managed runtime such as Cloud Run jobs or Cloud
Run services.

### Guidelines {#guidelines}

#### Separate Worker Logic from the Process Entrypoint {#entrypoint-separation}

Keep core workload logic in an exit-free, unit-testable function and isolate
process termination to the top-level entrypoint.

* **Worker functions:** Accept explicit inputs or clients, log failures
  according to [Error Logging](author-samples.md#error-logging),
  and return or throw the error without calling `exit`.
* **Entrypoint:** Read environment variables, invoke the worker function, and
  translate terminal failures into a non-zero exit code.

***Why?** Separating worker logic from process exit keeps the core behavior
unit-testable without terminating the test runner and prevents copy-pasted
functions from crashing a caller's host process.*

#### Signal Batch Status with Process Exit Codes {#exit-codes}

Exit with code `0` on success and a non-zero exit code on terminal failure in
run-to-completion workloads such as Cloud Run jobs.

* **Never swallow terminal errors:** Catching an API error, printing a
  diagnostic, and exiting `0` causes the runtime to mark a failed task as
  succeeded and skip retries.
* **Flush output before exiting:** In Node.js, set `process.exitCode = 1`
  instead of calling `process.exit(1)`. In Java, propagate an unchecked
  exception out of `main` so the JVM exits `1` without calling `System.exit`.

{{% guideline_examples "exit-codes" %}}

***Why?** Batch runtimes such as Cloud Run jobs use the container's exit code
as the status and retry signal. Swallowing errors silently drops failed work
and bypasses configured retries.*

#### Match the Runtime Lifecycle Contract {#runtime-contract}

Write batch jobs to run to completion without opening a network listener, and
write web services to listen on `PORT`.

* **Batch jobs (Cloud Run jobs):** Do not start an HTTP server or bind `PORT`.
  Close clients and exit when the assigned work completes.
* **Web services (Cloud Run services):** Bind the port from the `PORT`
  environment variable and handle `SIGTERM` for graceful shutdown.

***Why?** A batch job that binds a port hangs until its task timeout expires,
while a service that ignores `PORT` fails health checks on startup.*

#### Provide Local Defaults for Runtime Environment Variables {#runtime-env-vars}

Supply safe local defaults for platform-injected environment variables and
validate numeric bounds before partitioning work.

* Default `CLOUD_RUN_TASK_INDEX` to `0` and `CLOUD_RUN_TASK_COUNT` to `1`.
* Verify `0 <= task_index < task_count` and `task_count >= 1` before slicing
  data.
* Require caller-specific resource identifiers (such as an input bucket name)
  explicitly rather than inventing a fallback name.

***Why?** Local defaults let developers run and debug a worker directly on
their workstation without a deployed runtime, while bounds validation prevents
out-of-range panics.*

### Recommendations {#recommendations}

#### Prefer Buildpacks Over Custom Dockerfiles {#buildpacks-first}

Build pure language workloads (such as Python, Go, Node.js, Java, .NET, Ruby,
and PHP) with Google Cloud Buildpacks (`gcloud run jobs deploy --source=.`)
rather than maintaining a custom `Dockerfile`.

Add a custom `Dockerfile` only when the workload requires OS-level binaries or
system libraries that Buildpacks do not bundle (such as headless browsers or
native media codecs), and document why the `Dockerfile` is required.

***Why?** Buildpacks eliminate base-image maintenance and unpatched OS
vulnerabilities while keeping tutorials concise and aligned with current
managed runtime defaults.*
