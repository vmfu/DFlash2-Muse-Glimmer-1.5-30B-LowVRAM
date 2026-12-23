---
license: apache-2.0
library_name: llama.cpp
pipeline_tag: text-generation
base_model: meta-models/Muse-Glimmer-1.5-30B
base_model_relation: adapter
tags:
- gguf
- llama.cpp
- llama-cpp
- dflash
- dflash2
- speculative-decoding
- draft-model
- muse-glimmer
- muse-glimmer-1.5
- 30B
- low-vram
- 16gb
- mixed-precision
- quantization
- vram
---

# DFlash2 drafter for Muse Glimmer 1.5 30B, sized for 16 GB cards ("LowVRAM")

[![Downloads](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fhuggingface.co%2Fapi%2Fmodels%2FARRANCORE%2FDFlash2-Muse-Glimmer-1.5-30B-LowVRAM&query=%24.downloads&label=downloads&color=yellow))](https://huggingface.co/ARRANCORE/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](https://github.com/vmfu/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM/blob/main/LICENSE)

<div align="center"><sub>No sponsor, no funding: this project runs on likes alone. If this card helped, tap <b>♥</b> on the Hub.</sub></div>

**Three GGUF cards of the official DFlash-2 assistant of [Muse Glimmer 1.5 30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B), re-quantized tensor by tensor for a 16 GB GPU — no training, no importance matrix, the published weights with a smaller allocation. The recommended card saves 272 MiB of VRAM at parity; the slim card saves 571 MiB for −7 % tau. Plus the inference profile we measured for the whole setup: on this dense trunk `n_max 4` with probabilistic drafting is 18 % (code) to 45 % (prose) faster than the widely quoted `n_max 15`.**

<img src="diagrams/vram.svg" alt="Draft VRAM per card: official Q4_K 1557 MiB, LowVRAM-L1b 1285, L1a 1223, L2b 986" width="720">

## The problem

Muse Glimmer 1.5 30B is dense: on a 16 GB card with the IQ2_S trunk (ISTA GSQ-RCO) everything lives in VRAM — 8.7 GB of weights on the GPU, the 2.5 GB token embedding in system memory — and the official DFlash-2 drafter adds **1 557 MiB**. The KV cache grows only on the 13 global layers (13.3 KiB per token with f16), so on this model every megabyte of the drafter is context: 272 MiB is about 20 000 tokens of f16 context (39 000 with q8_0), 571 MiB about 43 000 (82 000).

The drafter has 2.66 B parameters; 75 % of them are the FFN of its five blocks, 13 % the attention projections, 8 % the feature projection, 4 % the two selector tables. Meta ships it as Q4_K with two FFN-down and two attention-V tensors kept in Q6_K — already a tensor-wise allocation. We asked how far that allocation can go before the drafter stops predicting, and changed one tensor group at a time to find out.

## What is in this repository

| Card | Size | SHA-256 | What it is |
|---|---:|---|---|
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1b.gguf` | 1.36 GB | `e6de4b3869e2db30360965e1365fd50412b249cce7fc2da0a2812a632019c844` | **Recommended.** FFN Q3_K, selector tables Q8_0, everything else as official: 1 285 MiB of VRAM (−17.5 %), tau parity |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1a.gguf` | 1.30 GB | `ec60b604debd82383b4e6a91f26b722717e47439708f0a550d6f79f8c82146b2` | Balanced. FFN Q3_K, selector tables Q3_K: 1 223 MiB (−21.5 %), tau −3.7 % |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L2b.gguf` | 1.05 GB | `d90d0d905fb55376b9323091db5a1b81d7713d70f220028b90de32da22c7be3c` | Slim. FFN Q2_K, attention Q3_K: 986 MiB (−36.6 %), tau −6.9 % — a visible negative trend |

The draft has no token embedding and no output head of its own: like the official card it borrows both from the running target model, so the card file is the whole cost of the drafter (plus 45 MiB of its own small KV cache). The type of every one of the 81 tensors is listed in `tensor-allocation/`, for the official card, the four layouts we built and the community mix we compared against.

## What takes memory

16 GB card, IQ2_S trunk, 32k context, f16 KV, `-ub 256`, after load (measured on an RTX 4070 Ti SUPER with a ~1 GiB desktop):

| Component | VRAM | Notes |
|---|---:|---|
| Trunk weights | 8 681 MiB | `token_embd` (2 565 MiB, BF16) stays in system memory; `output` is IQ3_S in the trunk file |
| Drafter | 1 557 MiB official · **1 285 / 1 223 / 986 MiB** LowVRAM-L1b / L1a / L2b | body + fc + selectors; no tables of its own |
| KV cache, 13 global layers | 416 MiB per 32k tokens (f16) | q8_0: 234 · q4_0: 124 |
| KV cache, 39 local SWA-2048 layers | 98 MiB | constant |
| Drafter KV cache | 45 MiB | SWA 2048, independent of context |
| Compute buffers | 102 + 239 MiB at `-ub 256` | 204 + 478 at `-ub 512` for 2.5 % of prefill |
| **Free after load** | **4 271 MiB with L1b** (4 020 with the official card, 4 569 with L2b) | this is what buys context |

## Quick start

A llama.cpp build that knows the `muse-glimmer` architecture (stock builds since late November 2026; every number here is from build 12345) and the Muse Glimmer 1.5 30B trunk:

```bash
huggingface-cli download ARRANCORE/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1b.gguf --local-dir .
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S.gguf -ngl 99 \
    --model-draft DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1b.gguf --n-gpu-layers-draft 99 \
    --spec-type draft-dflash --spec-draft-n-max 4 --spec-draft-p-min 0 --spec-draft-sampling probabilistic \
    -c 32768 -ub 256 --ubatch-size 256 -ctk f16 -ctv f16 \
    --temp 1.0 --top-p 0.95 --top-k 64 --min-p 0 -t 1 --jinja
```

The flags after `--spec-type` are the measured profile, not defaults: `n_max 4` with probabilistic drafting is the fastest setting on this dense trunk (see below), `-ub 256` frees 341 MiB for a prefill difference inside run-to-run noise, `-t 1` is enough because the trunk runs entirely on the GPU. For a longer window raise `-c` (294 912 with f16 KV and the official card, at least 327 680 with ours; 393 216 with `-ctk q8_0 -ctv q8_0`, 524 288 and more with `q4_0` — needles stay at 4/4 on every type) and keep half a gigabyte free after load. The full profile with every measurement is in [`profile.md`](profile.md).

## Tokens per verification round

Profile above, 600 generated tokens, 2 restarts × {code, prose} × {EN, RU} = 8 pairs per card, sampled at temp 1.0 (tau = accepted tokens per verification round; the target verifies every drafted token, so the output distribution is the trunk's). Verdicts use the sign rule: all 8 pairs of one sign and |mean| ≥ 8 % → SIGNIFICANT, 3–8 % → HINT, otherwise NOISE.

| Drafter | Draft VRAM | tau mean | acceptance | decode, t/s | Δtau vs official | signs | verdict | Δdecode |
|---|---:|---:|---:|---:|---:|---|---|---:|
| Official Q4_K | 1 557 MiB | 2.74 | 43.7 % | 82.8 | – | – | – | – |
| **LowVRAM-L1b** | 1 285 MiB | 2.67 | 41.9 % | 82.8 | **−1.3 %** | 2+/6− | NOISE (parity) | +1.1 % |
| LowVRAM-L1a | 1 223 MiB | 2.64 | 41.0 % | 81.6 | −3.7 % | 2+/6− | NOISE | −1.4 % |
| LowVRAM-L2b | 986 MiB | 2.54 | 38.6 % | 78.3 | −6.9 % | 2+/6− | NOISE, negative trend | −5.2 % |

On agent trajectories (six tool-call tasks, greedy, 40–54 tool calls per run) L1b is indistinguishable from the official card: tau 4.03 against 4.03, decode +1.4 %; L1a −4.5 % tau, L2b −4.9 %.

<img src="diagrams/curve.svg" alt="VRAM saved against tau change per verification round: a curve from the official card to the slim card and the community mix" width="720">

What the curve says: the FFN in Q3_K costs nothing measurable; the two selector tables are the sensitive tensors (Q3_K selectors cost about 2.4 points of tau, Q8_0 restores parity — so L1b keeps them at Q8_0); the FFN in Q2_K is where tau starts to drop (−7…−10 %). Every number, the per-pair signs and the full decode columns are in [`docs/measurements.md`](docs/measurements.md).

## Running on stock llama.cpp

Tested on stock llama.cpp build 12345 with `--spec-type draft-dflash`, which is the build's name for the DFlash-2 implementation (the log shows `draft-dflash`, block size 16, 5 extracted target layers). Newer builds also accept `draft-dflash2`. The trunk must be one the build loads completely (`offloaded 53/53`): we used the ISTA GSQ-RCO IQ2_S file.

**Pre-tokenizer note.** The GGUF conversions of the drafter published by unsloth (and by the community mix below) carry `tokenizer.ggml.pre = inkling2`; stock builds reject them with `unknown pre-tokenizer type: 'inkling2'` and exit. The official conversions (ggml-org, ISTA) carry `llama4` and load. Our cards are built from the official ggml-org BF16 file and load on stock builds; to measure the community card we repacked it with that one key changed (tokenizer tables verified identical byte for byte, tensors untouched).

## Compared with the community "Q2_K_S-MIX"

[prakharprasad's Q2_K_S-MIX](https://huggingface.co/prakharprasad/Muse-Glimmer-1.5-30B-DFlash2-Q2_K_S-MIX-GGUF) (FFN IQ2_XXS calibrated with an importance matrix, 875 MiB) measured on our lane, same profile, same 8 pairs: tau +1.9 % against the official card (4+/4−), decode +2.9 %, at −43.8 % VRAM; in the `n_max 15` greedy mode it is +9.6 % tau (3+/0−) and +9.3 % decode. **It beats our slim card on both axes** (875 MiB and parity against 986 MiB and −6.9 %). If you want the smallest drafter and your build accepts its pre-tokenizer, take theirs. What this repository adds is the no-imatrix route to parity (L1b, L1a), a slim card built the same way, and the measured profile.

## How it was made

The official BF16 conversion of the assistant (`ggml-org/Muse-Glimmer-1.5-30B-GGUF`, `dflash/dflash-Muse-Glimmer-1.5-30B-BF16.gguf`, SHA-256 `6b908d77…e180`) is quantized with `llama-quantize --pure --tensor-type <regex>=<type>` over the base type Q4_K; 1-D norms and conv bases stay F32. No importance matrix, no calibration data, no training — each card is the published body with a different type per tensor group, and every card differs from its neighbour in exactly one group:

```bash
python lowvram/build_cards.py --bf16 dflash-Muse-Glimmer-1.5-30B-BF16.gguf --llama-quantize /path/to/llama-quantize --out ./cards
```

`tensor-allocation/L1a.txt` → `L1b.txt` changes only the selector tables; `L1a.txt` → `L2a.txt` only the FFN; `L2a.txt` → `L2b.txt` only the attention projections. The build script prints the expected tensor bytes for every layout before it runs and verifies the types of the file it wrote.

## Tested with

- Target: `Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S.gguf` (ISTA-DASLab), 11.81 GB; the official INT4 and Q4_K trunks were not measured.
- Engine: stock llama.cpp build 12345 on Windows, one RTX 4070 Ti SUPER (16 376 MiB usable), desktop ≈ 1 GiB.
- Sampling: the GGUF's recommended `temp 1.0 / top_p 0.95 / top_k 64 / min_p 0`; code cells with `reasoning_effort low`, prose with the default effort; greedy for the lossless and agent checks.
- Materials: EN and RU code, EN and RU prose, four held-out materials per kind for the vocabulary experiment, six tool-call agent tasks.
- Lossless: greedy 400-token continuations of six prompts with and without each drafter are near-ties (common prefixes of 500–935 characters) for every card, exactly as for the official card on the same profile; one prompt diverges at token 22 inside the model's echo of the prompt, identically for all six drafters.

## Not covered

Other trunks and quants of the target; other GPUs, CPU, Metal; the vision projector (the draft is text-only); contexts beyond 115k for decode; a speed ranking of the KV-cache types at depth (single passes, tau lottery of 2.3–4.6 — see `profile.md`); `reasoning_effort` other than low and default; energy per token.

## What we tried

- **L2a** (FFN Q2_K only, 1 030 MiB): tau −9.5 % (1+/7−) — dominated by the slim card, which saves more VRAM for less tau; not released.
- **Trimmed draft vocabulary** (`d2t`): a 5 846-token list built from 31.5k tokens of the trunk's own generations (plus 2 048 special tokens) covers held-out generations only 64–87 % of the time; even 1.03 M tokens of text yield just 22 049 distinct tokens of this vocabulary. Inside the corpus the trimmed cards were faster than L1b (+2.5…+10 % tau, +4.7…+12.6 % decode for 21–39 MiB); on held-out materials the two 5 846-token cards lost 14–16 % tau (code alone −23…−26 %) and the 25 661-token card 5.7 %. Not an option for this model.
- **`n_max 15`**, recommended by the trunk's READMEs: slower than `n_max 4` on this dense trunk everywhere (prose −33 %).
- **The official Q8_0 drafter**: 2 810 MiB, no gain over Q4_K (tau +1.0 %, 4+/4−; decode −4.0 %).

## Limits

One GPU, one build, one trunk: the numbers are a measured profile of that setup, not a benchmark of the cards on other hardware. Tau at temp 1.0 varies by ±0.3 between restarts on this trunk; verdicts are therefore read from the signs of all 8 pairs, and differences under 3 % should be treated as parity whatever their sign. The free-VRAM figures assume a ~1 GiB desktop; a heavier desktop lowers every context ceiling by (its extra VRAM) ÷ 13.3 KiB per token.

## License

Apache License 2.0. The cards are requantizations of Meta's DFlash-2 assistant for Muse Glimmer 1.5 30B (Apache-2.0), built from the ggml-org GGUF conversion; see `NOTICE.txt` for the upstream works and the community card we compared against.
