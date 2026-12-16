# Serverless AI Cookbook

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](./LICENSE)

Run GPU workloads on [Nebius Serverless](https://nebius.com/services/serverless) — no infrastructure management, per-second billing, GPU in minutes.

This repo contains runnable examples for **Serverless AI Jobs** (batch workloads that auto-terminate), **Endpoints** (persistent HTTP-accessible services), and **Devlabs** (interactive browser workspaces), plus **1-click templates** that open the Nebius Console with fields pre-filled. Examples cover model training, fine-tuning, inference serving, AI agents, and scientific simulations.

## Quickstart (30 seconds)

Spin up a GPU job and verify your setup:

```bash
nebius ai job create \
  --name my-first-job \
  --image nvidia/cuda:13.1.1-runtime-ubuntu24.04 \
  --container-command bash \
  --args "-c nvidia-smi" \
  --platform gpu-l40s-a \
  --preset 1gpu-8vcpu-32gb \
  --timeout 15m

# Get the job ID and stream logs
export JOB_ID=$(nebius ai job list --filter 'metadata.name = "my-first-job"' \
  --format jsonpath='{.items[0].metadata.id}')
nebius ai logs "$JOB_ID"
```

→ Full walkthrough: [first-job.md](./quickstarts/first-job.md)

## Prerequisites

0. [Create a Nebius account](https://console.nebius.com) and set up a project
1. [Install the Nebius CLI](https://docs.nebius.com/cli/install) 0.12.313 or newer. Check with `nebius version`; upgrade with `nebius update`.
2. [Configure your CLI profile](https://docs.nebius.com/cli/configure)

## Example catalog

Pick the section that matches your goal — each links to runnable examples:

- 🚀 [**Quickstarts**](#-quickstarts) — lowest-friction first runs.
- 📦 [**Templates**](#-templates) — 1-click Console deploy (pre-filled create forms).
- 🏋️ [**Training**](#️-training) — model training and fine-tuning workloads.
- ⚡ [**Inference**](#-inference) — endpoint serving and batch inference workloads.
- 🤖 [**Agents**](#-agents) — AI gateway and agent deployments.
- 🧬 [**Life Science**](#-life-science) — domain-specific simulation and analysis workloads.
- 🦾 [**Robotics**](#-robotics) — simulation, dataset generation, and robotics workflows.

### 🚀 Quickstarts

Lowest-friction first runs.

- [`first-job`](./quickstarts/first-job.md) — run `nvidia-smi` in a Serverless AI job
- [`first-endpoint`](./quickstarts/first-endpoint.md) — deploy a quick `nginx` endpoint
- [`comfyui-devlab`](./quickstarts/comfyui-devlab/README.md) — generate an image with ComfyUI and reuse the installed models after a Devlab restart

### 📦 Templates

1-click deploy into the Nebius Console — fields pre-filled; adjust before create if needed.

| Template                                                                    | Deploy                                                                                                                                                                                                                                                                                                                                                                        | Modality       |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- |
| [Qwen3-0.6B](./templates/endpoint-vllm-qwen3-0-6b/README.md)                | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=vllm%2Fvllm-openai%3Av0.19.1&command=python3%20-m%20vllm.entrypoints.openai.api_server%20--model%20Qwen%2FQwen3-0.6B%20--host%200.0.0.0%20--port%208000&targetPort=8000&platform=gpu-l40s-a&preset=1gpu-8vcpu-32gb&diskSize=500GiB&preemptible=true) | LLM            |
| [Qwen3-VL-Embedding-8B](./templates/endpoint-qwen3-vl-embedding/README.md) | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=vllm%2Fvllm-openai%3Av0.19.1&command=python3%20-m%20vllm.entrypoints.openai.api_server%20--model%20Qwen%2FQwen3-VL-Embedding-8B%20--runner%20pooling%20--trust-remote-code%20--host%200.0.0.0%20--port%208000&targetPort=8000&platform=gpu-h100-sxm&preset=1gpu-16vcpu-200gb&diskSize=500GiB&preemptible=true) | Embeddings |
| [Cosmos 3 Reasoner](./templates/endpoint-cosmos3-reasoner/README.md)      | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=vllm%2Fvllm-openai%3Av0.29.0&command=vllm%20serve%20nvidia%2FCosmos3-Nano%20--tensor-parallel-size%201%20--mm-encoder-tp-mode%20data%20--async-scheduling%20--host%200.0.0.0%20--port%208000&targetPort=8000&platform=gpu-h100-sxm&preset=1gpu-16vcpu-200gb&diskSize=500GiB&preemptible=true&auth=true) | Physical AI    |
| [Cosmos 3 Generator](./templates/endpoint-cosmos3-generator/README.md)     | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=vllm%2Fvllm-omni%3Acosmos3&command=vllm%20serve%20nvidia%2FCosmos3-Nano%20--omni%20--model-class-name%20Cosmos3OmniDiffusersPipeline%20--no-guardrails%20--host%200.0.0.0%20--port%208000%20--init-timeout%201800&targetPort=8000&platform=gpu-h100-sxm&preset=1gpu-16vcpu-200gb&diskSize=500GiB&preemptible=true&auth=true) | Physical AI    |
| [AutoDock-GPU REST + MCP](./templates/endpoint-autodock-gpu/README.md) | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=cr.eu-north1.nebius.cloud%2Fe00jz93pkqx2m4vqj4%2Fcb22%40sha256%3A5c81e5455f526e19ec0dd6a34cf3dad51816898ebef2d7797e181e7879760f71&targetPort=8000&platform=gpu-h100-sxm&preset=1gpu-16vcpu-200gb&diskSize=100GiB&preemptible=false&auth=true) | Molecular docking (AutoDock-GPU is GPL-2.0) |
| [AutoDock Vina REST + MCP](./templates/endpoint-autodock-vina/README.md) | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=cr.eu-north1.nebius.cloud%2Fe00jz93pkqx2m4vqj4%2Fcb23%40sha256%3Af80ba1d50f7bbbd6192f9695a71691bdd37390d3bfc0e6152d9cb0a80ef2f171&targetPort=8000&platform=cpu-d3&preset=4vcpu-16gb&diskSize=100GiB&preemptible=false&auth=true) | Molecular docking |
| [OpenMM REST + MCP](./templates/endpoint-openmm/README.md)             | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=cr.eu-north1.nebius.cloud%2Fe00jz93pkqx2m4vqj4%2Fcb24%40sha256%3A4a30409ff30ca0906743938363f0f92903a7ba4c49dd4f8dfc1ab2e9634d3184&targetPort=8000&platform=gpu-l40s-a&preset=1gpu-8vcpu-32gb&diskSize=100GiB&preemptible=false&auth=true) | Molecular dynamics (OpenMM is MIT + LGPL-3.0) |
| [FLUX.2 Klein 4B](./templates/endpoint-flux2-klein-4b/README.md) | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=vllm%2Fvllm-omni%3Av0.24.0%40sha256%3A566d89d7eaba08dd313dab2464e67fe984825d281c77437582e3008a917bbf7c&command=vllm+serve+black-forest-labs%2FFLUX.2-klein-4B+--omni+--host+0.0.0.0+--port+8000+--revision+e7b7dc27f91deacad38e78976d1f2b499d76a294&targetPort=8000&platform=gpu-l40s-a&preset=1gpu-16vcpu-64gb&diskSize=500GiB&preemptible=false&auth=true) | Image generation and editing |
| [Sana](./templates/endpoint-sana/README.md)                                 | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=cr.eu-north1.nebius.cloud%2Fe00gw2b7v3pxetvpy7%2Fsana-serve%3A660347b&targetPort=8000&platform=gpu-l40s-a&preset=1gpu-8vcpu-32gb&diskSize=500GiB&preemptible=true&auth=true)                                                                                   | Text-to-image  |
| [Qwen-Image-Edit-2511](./templates/endpoint-qwen-image-edit-2511/README.md) | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=vllm%2Fvllm-omni%3Av0.24.0&command=vllm%20serve%20Qwen%2FQwen-Image-Edit-2511%20--omni%20--host%200.0.0.0%20--port%208000&targetPort=8000&platform=gpu-h100-sxm&preset=1gpu-16vcpu-200gb&diskSize=500GiB&preemptible=true)                           | Image-to-image |
| [Wan2.1-T2V-1.3B](./templates/endpoint-wan21-t2v-1-3b/README.md)            | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=vllm%2Fvllm-omni%3Av0.24.0&command=vllm%20serve%20Wan-AI%2FWan2.1-T2V-1.3B-Diffusers%20--omni%20--host%200.0.0.0%20--port%208000&targetPort=8000&platform=gpu-h100-sxm&preset=1gpu-16vcpu-200gb&diskSize=500GiB&preemptible=true)                    | Text-to-video  |
| [Wan2.2-I2V-A14B](./templates/endpoint-wan22-i2v-a14b/README.md)            | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=vllm%2Fvllm-omni%3Av0.24.0&command=vllm%20serve%20Wan-AI%2FWan2.2-I2V-A14B-Diffusers%20--omni%20--host%200.0.0.0%20--port%208000&targetPort=8000&platform=gpu-h100-sxm&preset=1gpu-16vcpu-200gb&diskSize=500GiB&preemptible=true)                    | Image-to-video |
| [Kokoro-82M](./templates/endpoint-kokoro-82m/README.md)                     | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=cr.eu-north1.nebius.cloud%2Fe00gw2b7v3pxetvpy7%2Fkokoro-serve%3A660347b&targetPort=8000&platform=gpu-l40s-a&preset=1gpu-8vcpu-32gb&diskSize=500GiB&preemptible=true&auth=true)                                                                                 | Text-to-speech |
| [GROMACS REST + MCP](./templates/endpoint-gromacs/README.md)              | [![Create Endpoint](./templates/assets/create-endpoint.svg)](https://console.nebius.com/serverless/endpoint/create?image=cr.eu-north1.nebius.cloud%2Fe00jz93pkqx2m4vqj4%2Fcb21%40sha256%3Ac291e308591382e2114e7a43146b4e4af4e4c47326397f935059c5094d4932ba&targetPort=8000&platform=gpu-l40s-a&preset=1gpu-8vcpu-32gb&diskSize=100GiB&preemptible=false&auth=true) | Molecular dynamics |

→ Full catalog (music, fine-tuning jobs, more): [templates/README.md](./templates/README.md)

### 🏋️ Training

Model training and fine-tuning workloads.

- [`axolotl-finetuning`](./training/axolotl-finetuning/README.md) — get started fine-tuning with Axolotl
- [`image-classifier-finetuning`](./training/image-classifier-finetuning/README.md) — fine-tune an image classifier on a HuggingFace dataset in a serverless GPU job
- [`train-and-serve`](./training/train-and-serve/README.md) — fine-tune TinyLlama in a Job and serve it with a vLLM Endpoint

### ⚡ Inference

Endpoint serving and batch inference workloads.

- [`document-search`](./inference/document-search/README.md) — index 1,000 reference passages with Qwen in a Serverless Job and search the saved embeddings
- [`batch-video-generation`](./inference/batch-video-generation/README.md) — generate 200 Wan clips from VBench prompts and resume unfinished downloads
- [`vllm-endpoint`](./inference/vllm-endpoint/README.md) — serve Qwen with an OpenAI-compatible vLLM endpoint
- [`nim-endpoint`](./inference/nim-endpoint/README.md) — deploy an NVIDIA NIM as an endpoint, including the large-image Container Registry workaround
- [`two-models-one-endpoint`](./inference/two-models-one-endpoint/README.md) — run two vLLM models on one multi-GPU endpoint, split by `CUDA_VISIBLE_DEVICES`, each on its own port and URL
- [`flux2-klein-lora`](./inference/flux2-klein-lora/README.md) — build and serve a verified FLUX.2 Klein base 4B LoRA image endpoint

### 🤖 Agents

AI gateway and agent deployments.

- [`openclaw`](./agents/openclaw/README.md) — deploy OpenClaw AI gateway on a CPU endpoint, connected to TokenFactory

### 🧬 Life Science

Domain-specific simulation and analysis workloads.

- [`bionemo-agent`](./life-science/bionemo-agent/README.md) — deploy an NVIDIA NeMo Agent Toolkit BioNeMo research assistant with a GPU BioNeMo-compatible service
- [`rfd4-proteina`](./life-science/rfd4-proteina/README.md) — protein design with NVIDIA NIM or the public Hugging Face model, using bucket inputs and outputs
- [`openmm-simulation`](./life-science/openmm-simulation/README.md) — run GPU-backed molecular dynamics simulations with OpenMM
- [`parabricks-deepvariant`](./life-science/parabricks-deepvariant/README.md) — run NVIDIA Parabricks DeepVariant genomics workflows with Nebius AI Jobs

### 🦾 Robotics

Robotics and physical-AI experiment loops.

- [`isaac-pick-place-sweep`](./robotics/isaac-pick-place-sweep/README.md) — run one Isaac Sim GPU job per Franka sweep case; verify S3 results and replay recorded motion
- [`lerobot-finetune-job`](./robotics/lerobot-finetune-job/README.md) — fine-tune a LeRobot ACT or Diffusion policy on a robotics dataset in a serverless GPU job
- [`smolva-ft-norma-core`](./robotics/smolva-ft-norma-core/README.md) — fine-tune SmolVLA for SO-101 with bundled trajectories
- [`unity-pick-and-place-demo`](./robotics/unity-pick-and-place-demo/README.md) — run Unity UR3 pick-and-place with ROS 2 and a shipped learned servo in one Nebius GPU job; verify video, recordings, and task evidence from Object Storage

---

## Awesome Community Projects

External examples and writeups from the community running serverless workloads on Nebius. Got something to add? Open a PR.

### Training / Fine-tuning

- 🛡️ **rl-gym — Audited RLVR for secure Terraform** — Train open models with SFT + GRPO on Nebius Serverless AI Jobs to generate secure Terraform, using verifiable security rewards, self-repair, and reward-hacking audits. Future work extends the same training and audit pipeline to Kubernetes, tool-calling, and voice environments. — _by Nikita Shigarov_ · [💻 code](https://github.com/SkyForce/rl-gym/tree/master) · [📝 post](https://medium.com/@nikita.shigarov/the-verifier-is-the-moat-self-improving-rlvr-for-secure-terraform-6c859f37db18)

### Robotics

- 🤖 **Positronic + Nebius serverless workflows** — Convert datasets, train ACT/SmolVLA, and serve checkpoints as endpoints — all serverless on Nebius. — _by vertix_ · [💻 code](https://github.com/vertix/positronic-open/tree/add-nebius-workflows/workflows/nebius)
- 🦾 **norma-core SmolVLA — Nebius fine-tune recipe** — Upstream recipe the [`robotics/smolva-ft-norma-core`](./robotics/smolva-ft-norma-core/) example mirrors. — _by norma-core_ · [💻 code](https://github.com/norma-core/norma-core/blob/main/software/ai/smolvla_py/nebius.md)
- 🔩 **Soft-surface washer pick with Nebius Serverless AI Jobs** — A UR10e in Isaac Sim flips a flat washer off a compliant surface; 38 H100 Jobs co-optimize material × maneuver, ES-training checkpoints ride home base64-encoded in the job logs, and a CPU Endpoint serves the grasp-success scorer. — _by David Cox_ · [💻 code](https://github.com/robotcompanyDave/rc-nebius-challenge-2026-public) · [🎬 video](https://youtu.be/IAawtx7Snow)

### MLOps / Pipelines

- 🎬 **Video transcription pipeline with Prefect + Nebius** — Prefect flows orchestrating S3 + ffmpeg (CPU job) + Whisper (GPU job) on Nebius. — _by Darko Mesaros_ · [💻 code](https://github.com/darko-mesaros/video-transcriber-prefect) · [📝 post](https://rup12.net/posts/video-transcription-pipeline-with-prefect-and-nebius/)

### Finance / Market Surveillance

- 📈 **LOB Arena — Adversarial market-surveillance evaluation** — Governed historical + synthetic order-book validation platform for benchmarking surveillance detectors, with Nebius Serverless AI Jobs and Endpoints for scalable evaluation and AI-assisted investigation. — _by Alexey Khabalov_ · [💻 code](https://github.com/khab40/lob-arena) · [📝 post](https://www.linkedin.com/pulse/building-lob-arena-adversarial-market-surveillance-nebius-khabalov-eqilf/)

---

## Repository structure

```
serverless-cookbook/
├── quickstarts/          # Lowest-friction first runs
├── templates/            # 1-click Console deploy templates
├── training/             # Model training and fine-tuning
├── inference/            # Endpoint serving and batch inference
├── agents/               # AI gateway and agent deployments
├── life-science/         # Domain-specific simulations
├── robotics/             # Robotics and physical-AI workflows
├── CONTRIBUTING.md
└── DEVELOPER_GUIDE.md
```

## Resources

- [Nebius Console](https://console.nebius.com)
- [Serverless AI docs](https://docs.nebius.com/serverless/overview)
- [CLI reference](https://docs.nebius.com/cli/reference/ai/)
- [Contributing guide](./CONTRIBUTING.md)
- [Developer guide](./DEVELOPER_GUIDE.md)

## Acknowledgements

This repository is based on [mnrozhkov/serverless-cookbook](https://github.com/mnrozhkov/serverless-cookbook). Thanks to the original contributors: [Mikhail Rozhkov](https://github.com/mnrozhkov), [Gleb Berjoskin](https://github.com/GlebBerjoskin), [Aleksandr Dzhumurat](https://github.com/aleksandr-dzhumurat), and [Re Alvarez Parmar](https://github.com/realvz).

See [CONTRIBUTORS.md](./CONTRIBUTORS.md) for the full list.

## License

Copyright 2026 Nebius B.V.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at
<http://www.apache.org/licenses/LICENSE-2.0>

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

_Apache and the Apache logo are either registered trademarks or trademarks of The Apache Software Foundation in the United States and/or other countries._

---

> **Note:** This repository is maintained by Nebius engineers as a community resource — not official product documentation. APIs and behavior may evolve. For authoritative reference, see [docs.nebius.com/serverless](https://docs.nebius.com/serverless).
