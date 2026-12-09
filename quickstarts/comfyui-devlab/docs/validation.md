# Z-Image Turbo validation

The run used the managed ComfyUI template on an on-demand NVIDIA L40S Intel Devlab in `eu-north1`. The Devlab had one GPU, 8 vCPUs, 32 GiB RAM, a 100 GiB disk, and the template workspace at `/root/comfyui`. A public SSH key and an internet-enabled subnet were configured. Model files were loaded from the workspace without a shared filesystem.

| Check | Observation |
| --- | --- |
| Browser-only install check | On December 1, 2026, the template opened and listed three missing model files. Searches in Model Manager 4.2.2 did not return the required Z-Image Turbo and Qwen files. The browser download destination was unverified for that attempt. |
| Server-side install | The successful test used the Devlab's container shell and the Comfy Org diffusion model, Qwen3 text encoder, and VAE under `/root/comfyui/models`. The companion uses the same pinned revision, file sizes, and SHA-256 digests as the recorded installer. |
| Before restart | The December 2 browser run exported a 1024 × 1024 Delft-blue ceramic fox PNG. Its native ComfyUI metadata lists the three model files, prompt, seed 0, and eight sampling steps. |
| After restart | The December 3 recording shows the graph with all three installed files selected and a completed 1024 × 1024 run using the coral-red fox prompt. ComfyUI reported 347.63 seconds for that request. |
| Workspace | The model files were available for the post-restart run without another install. Save and export your workflow and download your image before stopping the Devlab. |
| Cleanup | The walkthrough shows the **Stop** control. Verify **Stopped** in your project at the end of the recipe. |

The render time is one observation after restart. GPU availability, startup, model loading, and generation can vary.

## Packaged source

The [importable graph](../workflows/z-image-turbo.json) comes from the embedded workflow in the December 2 PNG. Its visible and embedded prompt fields use the exact coral-red wording from the December 3 run. The graph includes seed `770658979533972` as shown in the video, 1024 × 1024 dimensions, eight steps, and the three original model filenames. It uses Comfy Org's template under the [MIT license](../workflows/LICENSE). The [model release](https://huggingface.co/Comfy-Org/Z-Image-Turbo/tree/6fc90a3b1b653e935a0d175e260736de25b84df5) is under Apache-2.0.

The edited tutorial uses Console setup footage to illustrate the available controls. The resource details and ComfyUI result show the L40S run in `eu-north1`.

The final tutorial shows the same prompt as the imported graph at **1:20.500**. The **Save Image** node shows the generated red fox at **1:25.500**, and the three selected model files are visible at **1:33.400**.

From a fresh checkout, run the offline installer and workflow checks:

```bash
cd quickstarts/comfyui-devlab
bash -n install-z-image-over-ssh.txt
python3 -B -m unittest discover -s tests -v
```

The offline suite checks the packaged workflow’s prompt and settings and the installer’s checksum, resume, and existing-file behavior. The live results above came from the recorded December 2–3 run. A new Devlab launch and generation from the packaged checkout remain untested.
