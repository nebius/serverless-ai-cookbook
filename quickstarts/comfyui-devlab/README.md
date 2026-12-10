---
title: Run ComfyUI on a Nebius Devlab
category: quickstarts
type: devlab
runtime: gpu
frameworks:
  - comfyui
  - nebius-cli
keywords:
  - devlabs
  - image-generation
  - z-image-turbo
difficulty: quickstart
---

# Run ComfyUI on a Nebius Devlab

Open ComfyUI in your browser, generate a ceramic fox with Z-Image Turbo, then restart the Devlab and run the workflow again using the saved models.

## Prerequisites

- A billing-enabled [Nebius AI Cloud](https://console.nebius.com) project with quota for an available GPU.
- For the tested SSH installation, [install and configure the Nebius CLI](https://docs.nebius.com/cli/install) for your project. Have an SSH key pair ready. You can create one locally with `ssh-keygen -t ed25519`.
- Open `quickstarts/comfyui-devlab/` in your checkout to find the workflow and installer.

## Runtime / compute

Use the managed **ComfyUI** template and a GPU that fits your workflow. The [recorded run](docs/validation.md) used one on-demand NVIDIA L40S Intel (`gpu-l40s-a`), 8 vCPUs, 32 GiB RAM, and a 100 GiB disk in `eu-north1`. Z-Image Turbo needs about 20.7 GB (19.27 GiB) for the diffusion model, text encoder, and VAE.

## Quickstart

### 1. Create the Devlab

1. In Console, go to **Serverless AI → Devlabs → Create Devlab**. Choose **Template → ComfyUI → Use template** and save the generated app password.
2. Select your GPU. Keep the default subnet unless you need a specific one. Leave the shared models directory and extra volume mounts empty to use the template workspace. For SSH, add your public key under **Access**. The tested route used **Auto dynamic IP**. [Devlab creation and access](https://docs.nebius.com/serverless/devlabs/create)
3. Click **Create Devlab**. When it reaches **Running**, choose **Copy endpoint URL**, open it in your browser, and sign in with the app password.

### 2. Open the workflow and install the models

Drag the [included workflow](workflows/z-image-turbo.json) onto the canvas. You can also choose **Templates → Z-Image-Turbo: Text to Image**. [ComfyUI’s template guide](https://docs.comfy.org/tutorials/image/z-image/z-image-turbo)

If **Extensions → Model Manager** offers **Install** for the three exact files, you can install them there and refresh. The Devlab template says the **Download** controls in **Missing Models** save to your computer. The recorded run used SSH to put the files on the Devlab.

Copy the Devlab ID from Console and run this on your computer. Use the private key that matches the public key you added.

```bash
DEVLAB_ID='paste-your-devlab-id-here'
nebius ai devlab ssh "$DEVLAB_ID" --identity-file ~/.ssh/id_ed25519 --shell bash
```

Paste the contents of [install-z-image-over-ssh.txt](install-z-image-over-ssh.txt) into the Devlab shell. It downloads and verifies the [pinned model files](https://huggingface.co/Comfy-Org/Z-Image-Turbo/tree/6fc90a3b1b653e935a0d175e260736de25b84df5) under `/root/comfyui/models`. Wait for **Verified** or **Already verified** for all three files. Refresh ComfyUI and confirm that the workflow selects `z_image_turbo_bf16.safetensors`, `qwen_3_4b.safetensors`, and `ae.safetensors`.

### 3. Generate an image and restart

The included workflow uses the prompt below at **1024 × 1024** with **8 steps** and fixed seed `770658979533972`. If you opened the built-in template, enter those settings and paste the prompt into **Text to Image (Z-Image-Turbo)**.

> A small coral-red glazed ceramic fox carrying a brass lantern beside a quiet Amsterdam canal at blue hour. Warm window reflections on the water, intricate glaze, cinematic close-up.

1. Click **Run** and wait for **Save Image** to show the result. In **Media Assets → Generated**, download the PNG. Save the workflow and export its JSON.
2. In Console, click **Stop** and wait for **Stopped**. Click **Restart** on the same Devlab, wait for **Running**, and reopen the endpoint.
3. Reopen or import the workflow, check the three model selectors, and click **Run** again. [Devlab stop and restart](https://docs.nebius.com/serverless/devlabs/stop-start)

## Expected output

- A 1024 × 1024 PNG of the ceramic fox and a reusable workflow JSON.
- After restart, the three model files are available and the workflow saves a second PNG.

## How to adapt

Change the prompt to generate a different scene. To import another workflow, check its model list and install any missing files in the workspace.

## Troubleshooting

- **Running, but the editor is unavailable.** Open **Logs** in Console to check whether ComfyUI has started, then retry the managed HTTPS URL.
- **Models are missing.** Reconnect and paste the installer again if the download was interrupted. Once all three files verify, refresh ComfyUI and check the selectors.

## Clean up

Stop the Devlab and confirm it reaches **Stopped**. The workspace survives a restart. If you’re done with it, export your work before [deleting the Devlab](https://docs.nebius.com/serverless/devlabs/delete).

The workflow is adapted from [Comfy Org’s template](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/image_z_image_turbo.json) under the [MIT license](workflows/LICENSE).
