# Muse Glimmer 1.5 30B on a 16 GB card — measured inference profile

Part of the "LowVRAM" drafter cards for Muse Glimmer 1.5 30B; the official Q4_K drafter was used for every table in this file, the cards are compared in docs/measurements.md.

Measured 2026-12-23 on one machine: RTX 4070 Ti SUPER (16 376 MiB usable), driver 616.92, Windows, desktop ≈ 1.0 GiB VRAM.
Trunk `Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S.gguf` (ISTA-DASLab, 11.81 GB; 8 681 MiB of weights on GPU + `output` IQ3_S,
`token_embd` BF16 2 565 MiB kept in system memory by llama.cpp). Drafter: the official DFlash-2 assistant
`dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf` (1 557 MiB VRAM, 50 MiB draft KV). Engine: llama.cpp build 12345, `--spec-type draft-dflash`
(the build's name for the DFlash-2 implementation). Sampling: the GGUF's recommended `temp 1.0 / top_p 0.95 / top_k 64 / min_p 0`
unless greedy. Cells: 600 generated tokens, 2 restarts × 2 prompts per kind (code = `reasoning_effort low`, prose = default effort),
τ = accepted tokens per verification round. Every number comes from a run manifest; the lane was restarted per cell and warmed up.

## 1. Draft length (`--spec-draft-n-max`) and draft sampling — decode, t/s

| n_max | draft sampling | code (EN / RU) | code mean | prose (EN / RU) | prose mean | τ code / prose | acceptance code / prose |
|---|---|---|---|---|---|---|---|
| **4** | **probabilistic** | **106.0 / 94.2** | **100.1** | **70.7 / 72.1** | **71.4** | 3.34 / 2.34 | 58.8 % / 33.6 % |
| 4 | greedy | 100.9 / 80.6 | 90.7 | 65.8 / 64.9 | 65.3 | 2.99 / 2.12 | 49.9 % / 28.2 % |
| 6 | greedy | 88.7 / 73.9 | 81.3 | 58.0 / 57.9 | 58.0 | 3.12 / 2.20 | 35.3 % / 20.1 % |
| 8 | greedy | 91.9 / 75.6 | 83.8 | 52.5 / 48.4 | 50.4 | 3.69 / 2.18 | 33.8 % / 14.8 % |
| 8 | probabilistic | 87.8 / 73.9 | 80.9 | 55.5 / 60.5 | 58.0 | 3.56 / 2.51 | 32.1 % / 19.1 % |
| 15 *(official recommendation)* | greedy | 99.5 / 70.5 | 85.0 | 48.9 / 49.6 | 49.2 | 3.85 / 2.18 | 23.8 % / 8.0 % |
| 15 | probabilistic | 112.1 / 72.1 | 92.1 | 55.8 / 58.4 | 57.1 | 4.20 / 2.54 | 21.5 % / 10.4 % |

**n_max 4 with probabilistic drafting is the profile**: +10 % code and +9 % prose over n_max 4 greedy, +18 % and +45 % over the
widely quoted `n_max 15`. Longer drafts lose on this dense trunk — a verification batch of 16 costs as much as the trunk allows and
acceptance on positions 5…15 is 2–4 %, so the extra drafted tokens are mostly discarded.

## 2. Context window and KV-cache type (`-ctk/-ctv`, global layers; local SWA-2048 layers stay small)

| KV type | KV @131k | Largest context with ≥ 500 MiB free after load | VRAM free after load @131k | decode @8k / @114 688 (prose, n4, single pass) | needles @114 688 |
|---|---|---|---|---|---|
| f16 | 1 761 MiB | **229 376** (786 MiB free; 262 144 fails at 466) | 2 328 MiB | 94.0 / 88.7 t/s (τ 3.15 / 3.27) | 4/4 |
| q8_0 | 936 MiB | **393 216** (637 MiB free; 458 752 fails at 410) | 3 122 MiB | 135.3 / 56.9 t/s (τ 4.64 / 2.33) | 4/4 |
| q4_0 | 495 MiB | **≥ 524 288** (1 398 MiB free; not probed further) | 3 562 MiB | 113.0 / 91.4 t/s (τ 3.92 / 3.85) | 4/4 |

KV grows only on the 13 global layers: 13.3 KiB/token (f16) → 416 MiB per 32k context. Prefill is independent of the KV type
(≈ 1 560–1 600 t/s at 30k, ≈ 80 s for 114 688 tokens). **Caveat:** the depth rows are a single pass each — τ varies 2.3–4.6 between
passes (lottery of one sampled pass), so they do not rank the KV types by speed; what they do show is that all three keep the
needles at 114k. Choose the type by the window you need.

## 3. Micro-batch (`-ub`): 256 vs 512

| `-ub` | compute buffer trunk / draft | prefill 30 453 tokens (t_first) |
|---|---|---|
| **256** | **101.6 / 239.1 MiB** | 19.54 s (1 559 t/s) |
| 512 | 203.5 / 478.4 MiB | 19.06 s (1 598 t/s) |

`-ub 256` frees 341 MiB for 2.5 % of prefill (inside run-to-run noise); decode does not depend on it.

## 4. What it buys against the trunk alone

Trunk without a drafter: **54.7 t/s** greedy and **55.3–55.5 t/s** at temp 1.0, flat across prompts (dense 30B in IQ2_S).
With the profile (n4 probabilistic): **×1.81 on code, ×1.29 on prose**. With the official n_max 15 greedy: ×1.53 / ×0.89.

## 5. Official Q8_0 drafter vs Q4_K (same profile, one pass each)

`dflash-Muse-Glimmer-1.5-30B-Q8_0.gguf` (ggml-org, 2 810 MiB VRAM): code 98.1 / 77.5 t/s (τ 3.42 / 2.69), prose 71.5 / 74.4
(τ 2.47 / 2.58) — at or below the Q4_K drafter (106.0 / 94.2; 70.7 / 72.1) for +1 253 MiB. Q4_K is not the accuracy bottleneck of
the drafter; a smaller body at equal τ is therefore plausible — that is what this repository tests.

## Recommended profile (16 GB, text and code)

```
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S.gguf -ngl 99 \
  --model-draft DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1b.gguf -ngld 99 \
  --spec-type draft-dflash --spec-draft-n-max 4 --spec-draft-sampling probabilistic --spec-draft-p-min 0 \
  -c <window> -ub 256 --ubatch-size 256 -ctk <f16|q8_0|q4_0> -ctv <same> \
  --temp 1.0 --top-p 0.95 --top-k 64 --min-p 0 -t 1 --jinja
```

`-c` up to 229 376 with f16 KV, 393 216 with q8_0, ≥ 524 288 with q4_0 (≥ 500 MiB free after load at a ~1 GiB desktop).

## Not measured here

Energy per token; the vision projector; CPU / Metal / non-CUDA backends; contexts beyond 115k for decode; `reasoning_effort`
other than low (code) and default (prose); draft sampling at temp < 0.5 (probabilistic drafting degenerates to greedy there);
speed ranking of KV types at depth (needs two passes per type).
