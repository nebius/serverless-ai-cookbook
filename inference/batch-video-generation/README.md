---
title: Turn 200 Text Prompts into Video Clips with Wan
category: inference
type: cookbook
runtime: Nebius Serverless AI Endpoint
frameworks: [vLLM-Omni]
keywords: [preemptible, video-generation, wan, vbench, batch-processing]
difficulty: intermediate
---

<img src="docs/brand/nebius-logo.svg" alt="Nebius" width="140">

# Turn 200 Text Prompts into Video Clips with Wan

Let’s generate 200 videos from VBench prompts so you can compare how Wan handles motion across eight types of scene. You’ll get an MP4 for each prompt, a gallery for side-by-side review, and a manifest with the seeds and settings to repeat the experiment.

A Nebius Serverless Endpoint runs Wan2.1-T2V-1.3B on a lower-cost [preemptible GPU](https://docs.nebius.com/compute/virtual-machines/preemptible). Your computer saves each finished clip, so you can resume if Nebius reclaims the GPU or your connection drops.

![Selected frames from the completed 200-clip dataset](docs/media/result.jpg)

Watch one clip from the batch. Wan generated “fireworks display in the sky at night” with seed `24530229`. [Original 3-second MP4](docs/media/vbench-scenery-0014.mp4)

Powered by Nebius Serverless AI · [Recorded test runs](VALIDATION.md)

## 1. Set up

You need a [Nebius AI Cloud account](https://docs.nebius.com/signup-billing/sign-up) and a project where you can run a paid GPU Endpoint. Use your project’s region if it offers Serverless AI and a compatible preemptible GPU. You’ll need 500 GiB of disk quota and permission to use a pricing policy. [Availability by region](https://docs.nebius.com/overview/regions)

On your Mac or Ubuntu machine, you need Git, Python 3.10+, the [Nebius CLI](https://docs.nebius.com/cli/install) 0.12.309+, and FFmpeg with `ffprobe`. The GPU runs on Nebius.

```bash
git clone https://github.com/nebius/serverless-ai-cookbook.git
cd serverless-ai-cookbook/inference/batch-video-generation
```

Use your existing CLI profile for that project (`nebius profile activate PROFILE_NAME` to switch). If this is your first sign-in, run `nebius profile create` and select the project.

Install FFmpeg with `brew install ffmpeg` on macOS or `sudo apt-get update && sudo apt-get install -y ffmpeg` on Ubuntu. Return here after opening a new terminal.

Check the tools and the bundled prompts:

```bash
ffmpeg -version
ffprobe -version
python3 scripts/prepare_data.py --verify
python3 src/generate.py --check-input
```

Expect **200 prompts** and **49 frames at 832×480**. The [source selection and Apache 2.0 license](data/SOURCE.md) are included. VBench supplies the prompts. This recipe does not calculate a benchmark score.

## 2. Start Wan with a price cap

Already have a partial batch? Keep your existing `.env`, run `source .env` and [resume it](#what-if-your-workload-is-interrupted).

For a first run, copy your project ID from the [console](https://console.nebius.com) (project selector → ⋯ → Copy project ID). List the GPU platforms and presets it offers:

```bash
nebius compute platform list --parent-id YOUR_PROJECT_ID
```

Choose a platform marked `allowed_for_preemptibles: true` and a single-GPU preset. We tested `gpu-h100-sxm` with `1gpu-16vcpu-200gb` in `eu-north1`. If your project offers an H200, for example, you can select `gpu-h200-sxm` and `1gpu-16vcpu-200gb`. [GPU platforms and presets](https://docs.nebius.com/compute/virtual-machines/types)

In Billing → Pricing → Pricing policy, select an active policy for **the same project and GPU platform**. If you need one, choose Create pricing policy and set your maximum price per GPU hour. Copy its ID into the file below. Set `GPU_PLATFORM` and `GPU_PRESET` to the pair you chose. [Pricing policies](https://docs.nebius.com/signup-billing/manage-pricing-policy)

```bash
cat > .env <<'ENV'
export NEBIUS_PROJECT_ID="YOUR_PROJECT_ID"
export SPOT_PRICING_POLICY_ID="YOUR_POLICY_ID"
export GPU_PLATFORM="YOUR_GPU_PLATFORM"
export GPU_PRESET="YOUR_ONE_GPU_PRESET"
ENV
source .env
```

Wan runs with vLLM-Omni 0.24.0 and a 500 GiB temporary disk. Check the quote for your selected GPU. On November 17–18, 2026, our H100 and disk were quoted at $2.12–$2.42 per hour combined. At those rates, allow a few dollars for about an hour of generation plus startup. Idle time counts toward the bill while the Endpoint is running. [Recorded rates and costs](VALIDATION.md#quoted-compute-and-disk-costs)

Check the configuration, create the Endpoint and wait for Wan. On Ubuntu, replace `caffeinate -i` with [`systemd-inhibit --what=sleep --mode=block`](https://manpages.ubuntu.com/manpages/noble/man1/systemd-inhibit.1.html) in every command.

```bash
python3 scripts/endpoint.py create \
  --project-id "$NEBIUS_PROJECT_ID" \
  --spot-pricing-policy-id "${SPOT_PRICING_POLICY_ID:?Set SPOT_PRICING_POLICY_ID}" \
  --name wan-video-dataset --dry-run &&
python3 scripts/endpoint.py create \
  --project-id "$NEBIUS_PROJECT_ID" \
  --spot-pricing-policy-id "${SPOT_PRICING_POLICY_ID:?Set SPOT_PRICING_POLICY_ID}" \
  --name wan-video-dataset --yes &&
caffeinate -i python3 scripts/endpoint.py wait --timeout 1800
```

If the check fails with `cannot validate without a subnet`, the project has no network yet. Create it once, then run the block again:

```bash
nebius vpc network create-default --parent-id "$NEBIUS_PROJECT_ID" --name default-network
```

The Endpoint uses the project’s default subnet. To use another subnet, add `--subnet-id YOUR_SUBNET_ID` to both `create` commands.

Continue when you see **Model API ready**. In our November 17, 2026 run, the first clip was saved about seven minutes after we started creating the Endpoint. Allow extra time for account setup and available capacity. If the wait times out, stop the Endpoint while you diagnose it. If you open a new terminal, return to this folder and run `source .env`.

## 3. Generate 200 clips

Keep your computer awake and connected while it sends prompts and saves downloads. Leave the lid open if you’re using a laptop. For an unattended run, use a machine with persistent storage for the output folder.

```bash
caffeinate -i python3 scripts/endpoint.py run -- \
  python3 src/generate.py --input data/prompts.csv --output results-vbench-200
```

From an empty folder, expect **Generated 200; reused 0**. If you’re done generating, [stop the Endpoint and review your clips](#4-stop-the-endpoint-and-review-your-clips) now. If the batch stopped early, [resume it in the same folder](#what-if-your-workload-is-interrupted).

Allow about an hour of active generation. Clip timers averaged 16 seconds in the batch completed November 18, 2026. Wall time depends on startup and interruptions.

### Use your own prompts

If you want a second batch from your own prompts, run it before stopping Wan. Put each prompt on a separate row with a unique ID and an integer seed from 0 to 2147483647. Use quotes around descriptions containing commas. The client accepts up to 1,000 prompts per CSV.

```bash
cat > data/my-prompts.csv <<'CSV'
id,prompt,seed
coffee,"Steam rising from a cup of coffee in soft morning light",42
coast,"A slow aerial shot of waves breaking along a rocky coastline",43
CSV
python3 src/generate.py --input data/my-prompts.csv --check-input &&
caffeinate -i python3 scripts/endpoint.py run -- \
  python3 src/generate.py --input data/my-prompts.csv --output results-custom
```

Use a new output folder when changing prompts, seeds or settings.

## What if your workload is interrupted?

**Keep the same output folder.** It holds each finished MP4, its completion record and the pending request IDs. Keep `.state/` too, so the helper can find your Endpoint. Use the same prompts, seeds and model settings, with one client writing to the folder.

We finished the 200-clip batch across three runs on November 17–18, 2026. The last run reused 57 clips and generated the remaining 143. On November 20 we also stopped the Endpoint between two requests. After restart, the client kept the first clip and generated the second. [Run records](VALIDATION.md#completed-200-clip-dataset-2026-11-18-utc)

1. Run `python3 scripts/endpoint.py status`. If it shows **RUNNING**, go straight to the generation command below. If it shows **STOPPED**, start the Endpoint and wait for Wan. If it already shows **STARTING**, run just the second command:

   ```bash
   python3 scripts/endpoint.py start --timeout 1800
   caffeinate -i python3 scripts/endpoint.py wait --timeout 1800
   ```

   The first command waits up to 30 minutes for **RUNNING**. The second checks that Wan can serve requests. If startup times out, check the Endpoint status before requesting another start.

2. Rerun the original command. It skips verified downloads and checks the saved ID for the unfinished clip:

   ```bash
   caffeinate -i python3 scripts/endpoint.py run -- \
     python3 src/generate.py --input data/prompts.csv --output results-vbench-200
   ```

3. If the client asks for `--retry-lost`, inspect the last request. Wan may have lost its ID, reported it failed or cancelled, or the original submission may be unconfirmed. If you replaced the Endpoint, confirm the old one is stopped. To authorize a new paid request for that unfinished clip, rerun in the same folder:

   ```bash
   caffeinate -i python3 scripts/endpoint.py run -- \
     python3 src/generate.py --input data/prompts.csv --output results-vbench-200 --retry-lost
   ```

Once the last download finishes, [stop the Endpoint](#4-stop-the-endpoint-and-review-your-clips).

### Try it yourself

To practice recovery during your first 200-clip run, use these commands in place of step 3. If you already completed the main run, repeating it in a fresh folder pays for another 200 clips. If the Endpoint is stopped, start it and wait for Wan first. This 20/180 split was tested locally with fixture videos.

```bash
caffeinate -i python3 scripts/endpoint.py run -- \
  python3 src/generate.py --input data/prompts.csv --output results-resume-test --limit 20
```

Wait for **Generated 20; reused 0**. Leave Wan running and remove the limit:

```bash
caffeinate -i python3 scripts/endpoint.py run -- \
  python3 src/generate.py --input data/prompts.csv --output results-resume-test
```

Expect **Generated 180; reused 20**. Your 200 clips are in `results-resume-test`.

## 4. Stop the Endpoint and review your clips

As soon as your last download finishes, stop the Endpoint. The checks and gallery run on your computer.

```bash
python3 scripts/endpoint.py stop
python3 scripts/endpoint.py status
```

Confirm **STOPPED**. Then check the saved videos. If you ran the 20/180 exercise, use `results-resume-test` in place of `results-vbench-200` for the checker and gallery below.

```bash
python3 scripts/check_results.py results-vbench-200
```

On November 18, 2026, the checker verified the hashes and decoded all 200 clips from our Wan-AI/Wan2.1-T2V-1.3B-Diffusers run. Look for these fields:

```json
{"completed": 200, "frames_per_clip": [49], "decode_passed": true}
```

Open `results-vbench-200/index.html` on your computer with `open results-vbench-200/index.html` on macOS or `xdg-open results-vbench-200/index.html` on Ubuntu. Play a clip beside its prompt and seed. Each MP4 is about three seconds long at 832×480 and 16 fps. The gallery should show **200 of 200 clips saved**. You can use the MP4s and `clips.csv` directly in another workflow.

If you also ran the custom batch, use `python3 scripts/check_results.py results-custom` and open `results-custom/index.html`.

## Run with an agent

Share the recipe with your coding agent. If it has the [Nebius skills](https://github.com/nebius/skills#install), it can use them for the Endpoint steps.

```text
Generate the 200-prompt Wan batch with the bundled settings.

Read the README, run the offline tests and verify the bundled VBench input. Work
in the existing recipe folder if there is one. Check results-vbench-200 before
starting a GPU. If the input and settings match and scripts/check_results.py
verifies all 200 clips, show me the gallery. For a partial batch, keep that
folder, its pending request IDs and .state/.

For unfinished work, use my Nebius AI Cloud account and selected project.
Read the project, policy, GPU and optional subnet settings from the recipe’s .env and
.state/endpoint.json if present. For a new Endpoint, list platforms in my
project and choose a compatible preemptible platform and single-GPU preset.
Set GPU_PLATFORM and GPU_PRESET together. Use the project’s default subnet
unless .env sets NEBIUS_SUBNET_ID. Ask before creating a default network.
Ask if a choice is unclear. The launcher handles authentication for
the public Wan model. Never ask me to paste credentials or print raw Endpoint
details.

Use the hourly GPU cap and total budget I approved for this batch. Ask only for
what’s missing. Check the saved policy ID first.
To find policies, run
nebius billing pricing-policy list --parent-id "$NEBIUS_PROJECT_ID" --all
Reuse an active policy for the selected GPU platform within my cap. If its price blocks scheduling,
tell me and wait for my decision. If none fits, ask before creating a policy or
changing a cap.

Check the tracked Endpoint with scripts/endpoint.py status. If local state is
missing, look in the selected project. Before using an Endpoint, confirm it
belongs to this batch and matches the model, GPU platform, preset and subnet. Check the
attached policy ID in spec.pricing_model.spot_pricing_policy.id. The status line
alone only confirms preemptibility. Ask which Endpoint to use if ownership or
access is unclear. Wait for a starting Endpoint, reuse a running one, or start a
stopped one within budget. Only create when there’s no match. Use the README’s dry
run and pass --spot-pricing-policy-id on both create commands.

Wait for Model API ready, then run the keep-awake command in the same output
folder. Ask before using --retry-lost for another paid request. If this batch’s
Endpoint is still running after the last download or when abandoning the run, stop
it and confirm STOPPED. Verify 200 MP4s with intact hashes and 49 decoded frames
each. Show me the gallery, the new and reused counts, and any failures.
```
