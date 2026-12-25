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

# DFlash2 drafter for Muse Glimmer 1.5 30B, sized for 16 GB: −45.5 % VRAM at no measurable cost

[![Downloads](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fhuggingface.co%2Fapi%2Fmodels%2FARRANCORE%2FDFlash2-Muse-Glimmer-1.5-30B-LowVRAM&query=%24.downloads&label=downloads&color=yellow))](https://huggingface.co/ARRANCORE/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](https://github.com/vmfu/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM/blob/main/LICENSE)

<div align="center"><sub>No sponsor, no funding: this project runs on likes alone. If this card helped, tap <b>♥</b> on the Hub.</sub></div>

**The official DFlash-2 assistant of [Muse Glimmer 1.5 30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B), re-quantized tensor by tensor for a 16 GB GPU — no training, the published weights with a smarter allocation and, for the FFN, an importance matrix we collected ourselves. The recommended card **LowVRAM-L3** frees **708 MiB of VRAM (−45.5 %)** with no measurable loss: tau +3.4 % against the official drafter over 12 pairs (9+/3−, noise), −1.2 % against the 1.0.0 recommended card, agent trajectories +1.0 / +0.6 %. The 1.0.0 cards stay as they were: **L1b** frees 272 MiB at parity without any importance matrix (tau −1.3 % over 8 pairs, 2+/6−; identical tau on agent trajectories, 4.03 against 4.03), and the slim card frees 571 MiB for a 7 % tau trade-off. And the profile that makes the whole setup faster: on this dense trunk `n_max 4` with probabilistic drafting is 18 % (code) to 45 % (prose) faster than the widely quoted `n_max 15`.**

<img src="diagrams/vram.svg" alt="Draft VRAM per card: official Q4_K 1557 MiB, LowVRAM-L1b 1285, L1a 1223, L2b 986, L3 849" width="720">

## The problem

Muse Glimmer 1.5 30B is dense: on a 16 GB card with the IQ2_S trunk (ISTA GSQ-RCO) everything lives in VRAM — 8.7 GB of weights on the GPU, the 2.5 GB token embedding in system memory — and the official DFlash-2 drafter adds **1 557 MiB**. The KV cache grows only on the 13 global layers (13.3 KiB per token with f16), so on this model every megabyte of the drafter is context: 272 MiB is about 20 000 tokens of f16 context (39 000 with q8_0), 571 MiB about 43 000 (82 000).

The drafter has 2.66 B parameters; 75 % of them are the FFN of its five blocks, 13 % the attention projections, 8 % the feature projection, 4 % the two selector tables. Meta ships it as Q4_K with two FFN-down and two attention-V tensors kept in Q6_K — already a tensor-wise allocation. We asked how much further that allocation goes before the drafter stops predicting, and changed one tensor group at a time to find out. The FFN in Q3_K costs nothing measurable — that is L1b, the recommended card of 1.0.0. With an importance matrix the FFN goes down to IQ2_XXS at the same parity, and attention, fc and conv_proj to Q3_K for free: that is L3, the recommended card since 1.1.0.

## What is in this repository

| Card | Size | SHA-256 | What it is |
|---|---:|---|---|
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf` | 0.90 GB | `e0642d7fee440b86a2426f4143ca257664e699ccbba25eae573be4aed22b649f` | **Recommended (1.1.0).** FFN IQ2_XXS calibrated with our importance matrix, attention/fc/conv Q3_K, selectors Q6_K: **849 MiB of VRAM (−45.5 %)** — tau +3.359 % vs official, -1.238 % vs L1b (noise, 12 pairs each), decode +4.9 % vs official |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1b.gguf` | 1.36 GB | `e6de4b3869e2db30360965e1365fd50412b249cce7fc2da0a2812a632019c844` | Recommended in 1.0.0. FFN Q3_K, selector tables Q8_0, everything else as official: **1 285 MiB of VRAM (−17.5 %) at parity** — tau −1.3 % (noise), +1.1 % decode, identical tau on agent trajectories |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1a.gguf` | 1.30 GB | `ec60b604debd82383b4e6a91f26b722717e47439708f0a550d6f79f8c82146b2` | Balanced. FFN Q3_K, selector tables Q3_K: 1 223 MiB (−21.5 %), tau −3.7 % (noise) |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L2b.gguf` | 1.05 GB | `d90d0d905fb55376b9323091db5a1b81d7713d70f220028b90de32da22c7be3c` | Slim (1.0.0). FFN Q2_K, attention Q3_K: 986 MiB (−36.6 %) for a 7 % tau trade-off — superseded by L3, which is smaller and at parity |

The draft has no token embedding and no output head of its own: like the official card it borrows both from the running target model, so the card file is the whole cost of the drafter (plus 45 MiB of its own small KV cache). The type of every one of the 81 tensors is listed in `tensor-allocation/`, for the official card, the layouts we built (including L3 and the five sensitivity-map cards) and the community mix we measured against.

## What takes memory

16 GB card, IQ2_S trunk, 32k context, f16 KV, `-ub 256`, after load (measured on an RTX 4070 Ti SUPER with a ~1 GiB desktop):

| Component | VRAM | Notes |
|---|---:|---|
| Trunk weights | 8 681 MiB | `token_embd` (2 565 MiB, BF16) stays in system memory; `output` is IQ3_S in the trunk file |
| Drafter | 1 557 MiB official · **1 285 / 1 223 / 986 / 849 MiB** LowVRAM-L1b / L1a / L2b / L3 | body + fc + selectors; no tables of its own |
| KV cache, 13 global layers | 416 MiB per 32k tokens (f16) | q8_0: 234 · q4_0: 124 |
| KV cache, 39 local SWA-2048 layers | 98 MiB | constant |
| Drafter KV cache | 45 MiB | SWA 2048, independent of context |
| Compute buffers | 102 + 239 MiB at `-ub 256` | 204 + 478 at `-ub 512` for 2.5 % of prefill |
| **Free after load** | **5 057 MiB with L3** (4 271 with L1b, 4 020 with the official card, 4 569 with L2b) | this is what buys context |

## Quick start

A llama.cpp build that knows the `muse-glimmer` architecture (stock builds since late November 2026; every number here is from build 12345) and the Muse Glimmer 1.5 30B trunk:

```bash
huggingface-cli download ARRANCORE/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf --local-dir .
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S.gguf -ngl 99 \
    --model-draft DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf --n-gpu-layers-draft 99 \
    --spec-type draft-dflash --spec-draft-n-max 4 --spec-draft-p-min 0 --spec-draft-sampling probabilistic \
    -c 32768 -ub 256 --ubatch-size 256 -ctk f16 -ctv f16 \
    --temp 1.0 --top-p 0.95 --top-k 64 --min-p 0 -t 1 --jinja
```

The flags after `--spec-type` are the measured profile, not defaults: `n_max 4` with probabilistic drafting is the fastest setting on this dense trunk (see below), `-ub 256` frees 341 MiB for a prefill difference inside run-to-run noise, `-t 1` is enough because the trunk runs entirely on the GPU. For a longer window raise `-c` (294 912 with f16 KV and the official card, at least 327 680 with ours — L3 frees another 708 MiB, about 53 000 tokens of f16 context; 393 216 with `-ctk q8_0 -ctv q8_0`, 524 288 and more with `q4_0` — needles stay at 4/4 on every type) and keep half a gigabyte free after load. The full profile with every measurement is in [`profile.md`](profile.md).

## Tokens per verification round

Profile above, 600 generated tokens, 2 restarts × {code, prose} × {EN, RU} = 8 pairs per card, sampled at temp 1.0 (tau = accepted tokens per verification round; the target verifies every drafted token, so the output distribution is the trunk's). Verdicts use the sign rule: all pairs of one sign and |mean| ≥ 8 % → SIGNIFICANT, 3–8 % → HINT, otherwise NOISE. The L3 row comes from the 1.1.0 session (official card there: tau 2.67, 81.1 t/s; L1b: 2.81, 86.5 t/s).

| Drafter | Draft VRAM | tau mean | acceptance | decode, t/s | Δtau vs official | signs | verdict | Δdecode |
|---|---:|---:|---:|---:|---:|---|---|---:|
| Official Q4_K | 1 557 MiB | 2.74 | 43.7 % | 82.8 | – | – | – | – |
| **LowVRAM-L1b** | 1 285 MiB | 2.67 | 41.9 % | 82.8 | **−1.3 %** | 2+/6− | NOISE (parity) | +1.1 % |
| LowVRAM-L1a | 1 223 MiB | 2.64 | 41.0 % | 81.6 | −3.7 % | 2+/6− | NOISE | −1.4 % |
| LowVRAM-L2b | 986 MiB | 2.54 | 38.6 % | 78.3 | −6.9 % | 2+/6− | NOISE, a visible trend | −5.2 % |
| LowVRAM-L3 (1.1.0, measured in its own session with the official card and L1b, 12 pairs) | 849 MiB | 2.75 | 43.9 % | 84.8 | **+3.359 %** | 9+/3- | NOISE (parity; -1.238 % vs L1b, 4+/8-) | +4.867 % |

On agent trajectories (six tool-call tasks, greedy, 40–54 tool calls per run) L1b is indistinguishable from the official card: tau 4.03 against 4.03, decode +1.4 %; L1a −4.5 % tau, L2b −4.9 %; L3 +1.0 / +0.6 % tau, +2.7 / +2.1 % decode, acceptance 74.4 / 75.1 % against 73.4 / 74.5 %.

<img src="diagrams/curve.svg" alt="VRAM saved against tau change per verification round: a curve from the official card to the slim card, L3 and the community mix" width="720">

What the curve says: the FFN in Q3_K is free; the two selector tables are the sensitive tensors (Q3_K selectors cost about 2.4 points of tau, Q8_0 restores parity — so L1b keeps them at Q8_0); the FFN in Q2_K is where tau starts to drop (−7…−10 %) — until the 2-bit FFN is calibrated with an importance matrix: then it is free again, and that is L3 (below). Every number, the per-pair signs and the full decode columns are in [`docs/measurements.md`](docs/measurements.md).

## The 16 GB profile: the bigger win

The official recommendation for this model is `--spec-draft-n-max 15`. On a dense trunk that is the slow setting: a verification batch of 16 costs a full trunk step while acceptance on positions 5…15 is 2–4 %, so the extra drafted tokens are mostly discarded. Measured on the official card, 2 restarts × 2 prompts per kind:

| n_max | draft sampling | code, t/s | prose, t/s |
|---|---|---:|---:|
| 4 | probabilistic | **100.1** | **71.4** |
| 4 | greedy | 90.7 | 65.3 |
| 15 | greedy (the quoted setting) | 85.0 | 49.2 |
| 15 | probabilistic | 92.1 | 57.1 |

`n_max 4` + probabilistic is **×1.81 on code and ×1.29 on prose against the trunk alone** (55.4 t/s), and +18 % / +45 % against the quoted setting. With it, the L1b card turns 272 MiB into about 20k tokens of context at parity, and L3 708 MiB into about 53k. Details and the KV-cache / context-ceiling tables: [`profile.md`](profile.md).

## The community "Q2_K_S-MIX", measured hard

[prakharprasad's Q2_K_S-MIX](https://huggingface.co/prakharprasad/Muse-Glimmer-1.5-30B-DFlash2-Q2_K_S-MIX-GGUF) (FFN IQ2_XXS with an importance matrix, 875 MiB) is the other tensor-wise requantization of this drafter. Its card reports a small loss against the official Q4_K_M on the author's lane (acceptance −6 %, decode −2.7 %) and a 1M-context fit on a 24 GB card. We measured it on ours, against the official Q4_K, with the repacked file (see the pre-tokenizer note below):

| Test | Pairs | Δtau vs official | signs | verdict | Δdecode |
|---|---:|---:|---|---|---:|
| Profile (`n_max 4`, probabilistic), 3 restarts × 6 prompts | 18 | −3.3 % | 8+/10− | NOISE | −1.4 % (9+/9−) |
| `n_max 15` greedy, 3 restarts × 4 prompts — the mode its card highlights | 10 | +0.3 % | 4+/6− | NOISE | −2.1 % (3+/7−) |
| Agent trajectories, greedy, 2 runs | 2 | −0.2 % / +3.0 % | – | noise | +1.5 % / +4.6 % |
| Acceptance per position (profile cells, positions 0…3) | 18 cells | 70.1 / 46.9 / 31.9 / 23.0 % against 74.0 / 50.9 / 34.6 / 24.3 % | – | 1…4 points lower on every position | – |
| Energy per 1 000 tokens, net | 1 | 2 439 against 2 498 J | – | parity | – |
| Decode at 114 688 tokens of context (one pair) | 1 | tau 3.98 against 3.74 | – | +10 % decode (single pass) | – |

Its own claim of +9.6 % tau in the `n_max 15` mode (4 pairs on its lane) did not reproduce: ten pairs on ours are a wash. So it is **parity at −43.8 % VRAM, no better and no worse than the official card in any mode**, with a small deficit on every draft position (1–4 points) — and one practical cost: its GGUF conversion carries `tokenizer.ggml.pre = inkling2`, which stock llama.cpp builds reject (`unknown pre-tokenizer type`), so it does not load as published on the build this card was measured on.

**What the comparison says now (1.1.0).** We then built the same idea ourselves: FFN IQ2_XXS with an importance matrix collected on our lane (on-policy: our profile prompts, two agent sessions and 128k/220k contexts), everything else as in our cards. Six calibrated FFN cards — three types with two calibration corpora — are all at parity with the official card and with L1b, and the on-policy corpus is never behind the six-short-prompt recipe of the community card. The difference between the community card and L3 is therefore not the quantization types but the rest of the allocation (its attention q/o in IQ2_S, k/v and conv in IQ3_S carry the 1–4-point deficit on every draft position; L3 keeps attention, fc and conv in Q3_K and is at parity).

**Pre-tokenizer note.** The GGUF conversions of the drafter published by unsloth (and by the community mix) carry `tokenizer.ggml.pre = inkling2`; stock builds exit on them. The official conversions (ggml-org, ISTA) carry `llama4` and load. Our cards are built from the official ggml-org BF16 file and load on stock builds. To measure the community card we repacked it with that one key changed (tokenizer tables verified identical byte for byte, tensors untouched); on a fork build that accepts both files, the original and the repack give identical tau on all four prompts under greedy decoding (Δ = 0.00), so the repack measures the card, not the packaging.

## How it was made

The official BF16 conversion of the assistant (`ggml-org/Muse-Glimmer-1.5-30B-GGUF`, `dflash/dflash-Muse-Glimmer-1.5-30B-BF16.gguf`, SHA-256 `6b908d77…e180`) is quantized with `llama-quantize --pure --tensor-type <regex>=<type>` over the base type Q4_K; 1-D norms and conv bases stay F32. No importance matrix, no calibration data, no training — each card is the published body with a different type per tensor group, and every card differs from its neighbour in exactly one group:

```bash
python lowvram/build_cards.py --bf16 dflash-Muse-Glimmer-1.5-30B-BF16.gguf --llama-quantize /path/to/llama-quantize --out ./cards
```

`tensor-allocation/L1a.txt` → `L1b.txt` changes only the selector tables; `L1a.txt` → `L2a.txt` only the FFN; `L2a.txt` → `L2b.txt` only the attention projections. The build script prints the expected tensor bytes for every layout before it runs, verifies the types of the file it wrote, and reproduces the published L1b card byte for byte from the BF16 source.

**The importance matrix (1.1.0).** An importance matrix for a drafter's weights can only come from the drafter's own activations, so we collected it in a live speculative session: stock llama.cpp with the `dflash-imatrix` collector patch (andrew-paul), the official Q4_K drafter on the measured profile, our own prompts — 24 profile requests, two agent sessions with 58 + 51 tool calls, and 128k / 128k / 220k contexts with long answers. Only the 15 FFN tensors are calibrated (`DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-imatrix-ffn-onpolicy.dat`, SHA-256 `b7b31ad632ab024cb732e7cb2b4f3cc31fa18d60aa0cc512356786e309f8e2ce`, 827 035 observations); every other group of L3 is a blind K-quant, exactly as in L1b:

```bash
python lowvram/build_cards.py --bf16 dflash-Muse-Glimmer-1.5-30B-BF16.gguf --llama-quantize /path/to/llama-quantize --out ./cards \
    --imatrix DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-imatrix-ffn-onpolicy.dat --cards L3
```

The matrix is a measurement (column-wise sums of squared activations), not a set of weights; a matrix collected on your own prompts the same way gives the same card.

## Tested with

- Target: `Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S.gguf` (ISTA-DASLab), 11.81 GB; the official INT4 and Q4_K trunks were not measured.
- Engine: stock llama.cpp build 12345 on Windows, one RTX 4070 Ti SUPER (16 376 MiB usable), desktop ≈ 1 GiB.
- Sampling: the GGUF's recommended `temp 1.0 / top_p 0.95 / top_k 64 / min_p 0`; code cells with `reasoning_effort low`, prose with the default effort; greedy for the lossless and agent checks.
- Materials: EN and RU code, EN and RU prose, four held-out materials per kind for the vocabulary experiment, six tool-call agent tasks.
- Importance matrix (L3): collector patch by andrew-paul on an instrumented build 13005, 48 tensors captured (the two selector codebooks are not reached by the callback), FFN-only for the card.
- Lossless: greedy 400-token continuations of six prompts with and without each drafter are near-ties (common prefixes of 500–935 characters) for every card, exactly as for the official card on the same profile (L3: 558–1228 characters); one prompt diverges at token 22 inside the model's echo of the prompt, identically for all six drafters.

## Not covered

Other trunks and quants of the target; other GPUs, CPU, Metal; the vision projector (the draft is text-only); contexts beyond 115k for decode; a speed ranking of the KV-cache types at depth (single passes, tau lottery of 2.3–4.6 — see `profile.md`); `reasoning_effort` other than low and default; energy per token for the released cards; calibration corpora other than the two described; a replica of the L3 session on another day (the L3 numbers are one session, 2 restarts).

## What we tried

- **L2a** (FFN Q2_K only, 1 030 MiB): tau −9.5 % (1+/7−) — dominated by the slim card, which saves more VRAM for less tau; not released.
- **Trimmed draft vocabulary** (`d2t`): a 5 846-token list built from 31.5k tokens of the trunk's own generations (plus 2 048 special tokens) covers held-out generations only 64–87 % of the time; even 1.03 M tokens of text yield just 22 049 distinct tokens of this vocabulary. Inside the corpus the trimmed cards were faster than L1b (+2.5…+10 % tau, +4.7…+12.6 % decode for 21–39 MiB); on held-out materials the two 5 846-token cards lost 14–16 % tau (code alone −23…−26 %) and the 25 661-token card 5.7 %. Not an option for this model.
- **`n_max 15`**, recommended by the trunk's READMEs: slower than `n_max 4` on this dense trunk everywhere (prose −33 %).
- **The official Q8_0 drafter**: 2 810 MiB, no gain over Q4_K (tau +1.0 %, 4+/4−; decode −4.0 %).
- **Attention, fc, conv_proj and the selectors in 3-bit** (one group at a time on top of L1b): attention Q3_K +4.0 %, fc Q3_K +1.6 %, conv_proj Q3_K +5.7 %, selectors Q6_K +2.2 %, Q5_K +2.1 % tau — all noise, none loses; so all of them went into L3 (Q6_K kept for the selectors as the conservative choice).
- **A six-short-prompt importance matrix** (the community recipe): parity too, on average 2–5 points behind the on-policy one on IQ3_XXS and IQ2_XXS — enough for parity, no reason to prefer it.
- **FFN IQ3_XXS / IQ2_XS with the matrix** (1 196 / 1 018 MiB): parity as well; L3's IQ2_XXS is smaller at the same parity, so the two are not released as separate cards (numbers in `docs/measurements.md` §10).

## Limits

One GPU, one build, one trunk: the numbers are a measured profile of that setup, not a benchmark of the cards on other hardware. Tau at temp 1.0 varies by ±0.3 between restarts on this trunk; verdicts are therefore read from the signs of all pairs, and differences under 3 % should be treated as parity whatever their sign. The free-VRAM figures assume a ~1 GiB desktop; a heavier desktop lowers every context ceiling by (its extra VRAM) ÷ 13.3 KiB per token.

## License

Apache License 2.0. The cards are requantizations of Meta's DFlash-2 assistant for Muse Glimmer 1.5 30B (Apache-2.0), built from the ggml-org GGUF conversion; see `NOTICE.txt` for the upstream works and the community card we measured against.
