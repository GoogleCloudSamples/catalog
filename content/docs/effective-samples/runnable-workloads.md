---
date: '2026-12-09T09:00:00-08:00'
draft: false
title: 'Authoring Samples: Runnable Workloads'
description: 'Extra rules for deployable applications and batch workloads on managed compute runtimes: startup separation, exit codes, runtime contracts, environment variables, and Buildpacks.'
weight: 4
---

This section of the guide presents additional practices for deployable
applications and batch workloads running on managed compute runtimes (such as
Cloud Run, Google Kubernetes Engine, App Engine, and Cloud Batch), complementing
the general guidelines in [Authoring Samples](author-samples.md) and
[API Operation Samples](api-samples.md).

### Defining Runnable Workload Samples {#defining-runnable-workloads}

**{{< icon "template" >}}Runnable Workload Sample:** A deployable application
or batch worker (source files, dependency manifest, and optional container
configuration) designed to run on a managed compute runtime such as Cloud Run,
Google Kubernetes Engine (GKE), App Engine, or Cloud Batch.

### Guidelines {#guidelines}

#### Separate Worker Logic from Application Startup {#startup-separation}

Keep core workload logic in an exit-free, unit-testable function and isolate
process startup and termination to the application's top-level `main` block.

* **Worker functions:** Accept explicit inputs or clients, log failures
  according to [Error Logging](author-samples.md#error-logging),
  and return or throw the error without terminating the process.
* **Application startup (`main`):** Read environment variables, invoke the
  worker function, and translate terminal failures into a non-zero exit code.

***Why?** Separating worker logic from application startup keeps the core
behavior unit-testable without terminating the test runner and prevents
copy-pasted functions from crashing a caller's host process.*

#### Signal Batch Status with Process Exit Codes {#exit-codes}

Exit with code `0` on success and a non-zero exit code on terminal failure in
run-to-completion workloads such as Cloud Run jobs and Cloud Batch tasks.

* **Propagate terminal errors to a non-zero exit:** After logging a diagnostic
  for a terminal API or runtime failure, rethrow or return the error so the
  application exits with a non-zero status and triggers configured retries.
* **Flush output before exiting:** In Node.js, set `process.exitCode = 1`
  instead of calling `process.exit(1)`. In Java and Python, propagate the
  exception out of the application startup block so the runtime exits with a
  non-zero status without calling `System.exit` or `sys.exit`.

{{% guideline_examples "exit-codes" %}}

***Why?** Batch runtimes such as Cloud Run jobs and Cloud Batch use the
process exit code as the status and retry signal. Swallowing errors silently
drops failed work and bypasses configured retries.*

#### Follow the Target Runtime Contract {#runtime-contract}

Conform to the documented lifecycle contract for the target managed compute
runtime:

* [Cloud Run container runtime contract](https://docs.cloud.google.com/run/docs/container-contract)
  (services and jobs)
* [Cloud Batch job execution](https://docs.cloud.google.com/batch/docs/create-run-job)
* [Kubernetes Pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)
  (GKE)
* [App Engine instance lifecycle](https://docs.cloud.google.com/appengine/docs/standard/how-instances-are-managed)

In particular, keep run-to-completion batch workloads free of network listeners
so tasks exit promptly when work finishes, and handle `SIGTERM` for graceful
shutdown in long-running services.

***Why?** Each managed compute runtime enforces specific startup, health-check,
and shutdown expectations. Following the documented contract prevents hanging
batch tasks, failed readiness probes, and abrupt terminations.*

#### Configure Runtime Environment Variables Safely {#runtime-env-vars}

Handle platform-injected and caller-provided environment variables explicitly
so workloads run predictably both locally and in the cloud.

* **Project identifier (`GOOGLE_CLOUD_PROJECT`):** Prefer letting client
  libraries resolve the project ID through Application Default Credentials
  (ADC). When code must read `GOOGLE_CLOUD_PROJECT` explicitly, fail with a
  clear error if it is unset rather than inventing a placeholder fallback.
* **HTTP services (`PORT`):** Default `PORT` to `8080` so services run locally
  and on runtimes that do not inject `PORT` (such as GKE) while honoring the
  platform-assigned port on Cloud Run services and App Engine.
* **Batch task partitioning:** Default the task index to `0` and task count to
  `1`, and verify `0 <= task_index < task_count` and `task_count >= 1` before
  slicing data:
  * *Cloud Run jobs:* `CLOUD_RUN_TASK_INDEX` and `CLOUD_RUN_TASK_COUNT`.
  * *Cloud Batch:* `BATCH_TASK_INDEX` and `BATCH_TASK_COUNT`.
* **Workload-specific resource identifiers:** Require caller-specific
  identifiers (such as an input bucket name or topic) explicitly rather than
  falling back to a hardcoded name.

***Why?** Safe local defaults let developers run and debug a workload directly
on their workstation, bounds checks prevent out-of-range panics, and explicit
resource checks avoid targeting unintended cloud resources.*

### Recommendations {#recommendations}

#### Prefer Buildpacks Over Custom Dockerfiles {#buildpacks-first}

Build pure language workloads (such as Python, Go, Node.js, Java, .NET, Ruby,
and PHP) with Google Cloud Buildpacks (for example,
`gcloud run jobs deploy --source=.` or `gcloud builds submit --pack`) rather
than maintaining a custom `Dockerfile`.

Add a custom `Dockerfile` only when the workload requires OS-level binaries or
system libraries that Buildpacks do not bundle (such as headless browsers or
native media codecs), and document why the `Dockerfile` is required.

***Why?** Buildpacks eliminate base-image maintenance and unpatched OS
vulnerabilities while keeping tutorials concise and aligned with current
managed runtime defaults.*
