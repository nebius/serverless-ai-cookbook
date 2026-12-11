# Developer Guide

This guide explains how to design and operate workloads using **Serverless AI Jobs and Endpoints**.

It focuses on:

- workload patterns
- operational guardrails
- platform limitations
- troubleshooting common failures

For runnable examples, see the cookbook `README.md`.

---

## Platform Scope (v1)

Serverless AI v1 is the first step toward making Nebius Cloud the easiest way to run GPU workloads without managing infrastructure.

Current capabilities:

- run containerized workloads via CLI or UI
- automatic VM provisioning and cleanup
- pay-per-second compute billing
- SSH access for debugging jobs
- volume mounts for Object Storage and shared filesystems

---

## Workload Model

Serverless workloads fall into  two categories:

**Jobs:**
run-to-completion workloads producing artifacts

Use Jobs for batch workloads:

- training
- fine-tuning
- batch inference
- scientific simulations

**Endpoints:**
continuously running API services

Use Endpoints for serving APIs:

- development and evaluation model serving

---

## Container Strategy

Jobs support images from public and private registries.

Recommended approach:

- build pre-baked images
- pin image digests
- validate runtime compatibility (CUDA/toolchain)

Avoid installing dependencies at runtime when possible.

Bootstrap scripts are useful for quick demos but increase startup time.

---

## Reliability Guardrails

Define the following for every workload class:

- timeouts

Common failure types:

- image pull failures
- dependency errors
- OOM
- data path issues

---

## Cost Guardrails

Start with the smallest viable preset.

Use:

- timeouts
- cost tracking per run

Validate quotas before large demos.

---

## Cleanup and Cost Hygiene

Compute is automatically cleaned up after job completion.

Persistent resources are not.

These include:

- object storage artifacts
- shared filesystems

---

## Nebius CLI Version

Examples need Nebius CLI **0.12.313** or newer.
A recipe may ask for a newer version.

```bash
nebius version
nebius update
```

Replace outdated commands and flags:

| Outdated | Use instead |
| --- | --- |
| `nebius iam project ...` (removed after 2026-12-16) | `nebius iam v2 project ...` |
| `nebius ai job create --entrypoint` | `--container-command` |
| `nebius ai job get-by-name --name N` (removed after 2027-02-01; same for `endpoint`, `devlab`) | `nebius ai job list --filter 'metadata.name = "N"'`, then read `.items[0]` |
| `nebius mysterybox secret ...`, `nebius mysterybox payload get` | `nebius secretstash v1 secret ...`, `nebius secretstash v1 payload get` |
| `nebius vpc subnet list` + first item, to find a subnet | omit `--subnet-id`, or `nebius vpc network get-default` |

---

## Network and Subnet Selection

Jobs, endpoints and Devlabs don't need `--subnet-id`.
Without it, the workload uses the project's default subnet in its region.

New projects start without a network.
The first workload in a region creates the default network and subnet.

Examples in this cookbook omit `--subnet-id`.
Don't add it unless the example needs a specific subnet.

### Dry runs on a new project

`--dry-run` can't create the network.
On a project that has never run a workload, it fails:

```text
cannot validate without a subnet: project "project-..." has no default network/subnet in region "..."
```

Create the default network once, then repeat the dry run:

```bash
nebius vpc network create-default --parent-id <project-id> --name default-network
```

### Get the default subnet ID

Use this only when a script needs the ID before it creates a workload:

```bash
nebius vpc network get-default --parent-id <project-id> \
  --format jsonpath='{.subnet.metadata.id}'
```

Don't take the first item of `nebius vpc subnet list`.
On a new project the list is empty, and the next command fails.

### Use a specific subnet

Pass `--subnet-id` when:

- your org uses custom VPC or subnet layouts
- routing or security policy requires a specific subnet

```bash
nebius vpc subnet list --parent-id <project-id>
nebius ai job create ... --subnet-id <subnet-id>
```

### Common subnet/network failures

- **`cannot validate without a subnet`**: dry run on a project with no default network. See [Dry runs on a new project](#dry-runs-on-a-new-project).
- **No route / unreachable dependencies**: selected subnet has no required egress path.
- **No IP allocation / capacity errors**: subnet does not have sufficient available addresses/resources.
- **Permission failures**: wrong tenant/group/project permissions for the target subnet.

Troubleshooting checks:

```bash
nebius vpc network get-default --parent-id <project-id>
nebius ai job get <job-id>
nebius ai logs <job-id>
```

---

## Troubleshooting

## Job creation appears frozen

Symptom:

`nebius ai job create` takes a long time.

Cause:

cold start provisioning and image pull.

Workaround:

track job status:

```bash
nebius ai job get <JOB_ID>
```

stream logs:

```bash
nebius ai logs <JOB_ID> --follow
```

It if takes too long, check logs of the underlying VM.

---

## Job fails with no logs

Cause:

container never started due to entrypoint issues.

Debug technique:

```bash
<command> || (echo FAILED; sleep 86400)
```

SSH into the container and inspect.

---

## SSH connection fails

Most common issues:

- wrong SSH key passed in CLI
- wrong username (use `nebius` username)
- multiple SSH keys loaded, speficy the key to be used

Correct usage:

```bash
--ssh-key "$(cat ~/.ssh/id_rsa.pub)"
ssh nebius@<PUBLIC_IP>
```

---

## Endpoint stuck in STARTING

Typical causes:

- missing environment variables
- container not serving on expected port
- cold start due to large image

Escalate if:

- startup >30 minutes
- endpoint enters ERROR with no logs
