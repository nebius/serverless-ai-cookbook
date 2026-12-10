---
title: First Job
category: quickstarts
type: job
runtime: gpu
frameworks:
  - nebius-cli
keywords:
  - jobs
  - gpu
  - nvidia-smi
difficulty: quickstart
---

## Getting started with Serverless AI jobs: Run `nvidia-smi` within a job

Use this quickstart to validate that a GPU job can start, run, and return logs in your project.

Official docs example: [Getting started with Serverless AI jobs](https://docs.nebius.com/serverless/quickstart/jobs)

## What this example does

Runs a Serverless AI job that executes `nvidia-smi` and prints GPU details from inside the container.

### Why this is useful

It is the fastest way to verify quota, subnet routing, image startup, and GPU visibility before running heavier workloads.

### Prerequisites

- Nebius CLI 0.12.313 or newer is installed and configured (see [Prerequisites](../README.md#prerequisites))
- you are in a tenant group with admin permissions
- VM quota is available (Administration -> Limits -> Quotas -> Compute -> Number of virtual machines)

### Runtime / compute

- image: `nvidia/cuda:13.1.1-runtime-ubuntu24.04`
- platform: `gpu-l40s-a`
- preset: `1gpu-8vcpu-32gb`
- timeout: `15m`

## Quickstart

```bash
nebius ai job create \
  --name my-job \
  --image nvidia/cuda:13.1.1-runtime-ubuntu24.04 \
  --container-command bash \
  --args "-c nvidia-smi" \
  --platform gpu-l40s-a \
  --preset 1gpu-8vcpu-32gb \
  --timeout 15m

export JOB_ID=$(nebius ai job list --filter 'metadata.name = "my-job"' \
  --format jsonpath='{.items[0].metadata.id}')
nebius ai job get "$JOB_ID"
nebius ai logs "$JOB_ID"
```

Note: `--subnet-id` is optional. Without it, the job uses the project's default subnet, and creates one on a new project. To use a specific subnet, see [Network and Subnet Selection](../DEVELOPER_GUIDE.md#network-and-subnet-selection).

## Expected output

- job reaches running/succeeded status
- logs include `nvidia-smi` output and GPU table

## How to adapt

- replace `--image` with your own container image
- replace `--args` with your workload command
- adjust platform/preset/timeout for your runtime

## Troubleshooting

- if job is stuck pending, verify VM quota and subnet
- if job creation fails, confirm active profile and `parent-id` in CLI setup
- if logs are empty, re-check image/command and inspect job status repeatedly

Optional cleanup:

```bash
nebius ai job delete "$JOB_ID"
```
