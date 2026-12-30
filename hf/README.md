---
license: apache-2.0
library_name: gguf
pipeline_tag: text-generation
base_model: meta-models/Muse-Glimmer-1.5-30B
base_model_relation: drafter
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

# DFlash2 drafter for Muse Glimmer 1.5 30B — −45.5 % drafter VRAM at parity

[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](https://github.com/vmfu/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM/blob/main/LICENSE)
[![llama.cpp](https://img.shields.io/badge/runtime-llama.cpp%20%2B%20forks-green)](https://github.com/ggml-org/llama.cpp)
[![GGUF](https://img.shields.io/badge/format-GGUF-lightgrey)](https://huggingface.co/docs/hub/gguf)
[![Target](https://img.shields.io/badge/target-Muse%20Glimmer%201.5%2030B-orange)](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B)
[![Code](https://img.shields.io/badge/build%20code-GitHub-black)](https://github.com/vmfu/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM)
[![Downloads](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fhuggingface.co%2Fapi%2Fmodels%2FARRANCORE%2FDFlash2-Muse-Glimmer-1.5-30B-LowVRAM&query=%24.downloads&label=downloads&color=yellow)](https://huggingface.co/ARRANCORE/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM?tab=downloads)

<img src="cover.jpg" alt="LowVRAM-L3: 849 MiB of drafter VRAM (−45.5 % vs the official Q4_K), tau +3.4 % against the official drafter over 12 pairs (noise), −1.2 % against L1b; tensor architecture and quick start" width="100%">

**The official DFlash-2 assistant of [Muse Glimmer 1.5 30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B), re-quantized tensor by tensor — no training, the published weights with a smarter allocation and, for the FFN, an importance matrix we collected ourselves. Every megabyte of the drafter is context, or headroom, on any GPU.**

- **708 MiB of drafter VRAM back (−45.5 % vs the official Q4_K)** — about **54k more tokens of f16 context** on a 16 GB card, twice that with q8_0 KV, or room for a larger trunk/batch on a bigger one.
- **No measurable loss:** tau +3.4 % against the official drafter over 12 pairs (9+/3−, noise), −1.2 % against our 1.0.0 card; decode +4.9 % vs official; agent tool-call trajectories +1 % / +0.6 %.
- **Stock llama.cpp** (`--spec-type draft-dflash`, tested on build 12345). The measured profile — `n_max 4` + probabilistic drafting — is 18 % (code) to 45 % (prose) faster than the quoted `n_max 15`.

## Quick start

A llama.cpp build that knows the `muse-glimmer` architecture (stock builds since late November 2026) and the Muse Glimmer 1.5 30B trunk:

```bash
hf download ARRANCORE/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf --local-dir .
llama-server -m Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S.gguf -ngl 99 \
    --model-draft DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf --n-gpu-layers-draft 99 \
    --spec-type draft-dflash --spec-draft-n-max 4 --spec-draft-p-min 0 --spec-draft-sampling probabilistic \
    -c 32768 -ub 256 --ubatch-size 256 -ctk f16 -ctv f16 \
    --temp 1.0 --top-p 0.95 --top-k 64 --min-p 0 -t 1 --jinja
```

Older `huggingface_hub`: `huggingface-cli download …` instead of `hf download`. The flags after `--spec-type` are the measured profile, not defaults; `-ub 256` frees 341 MiB for a prefill difference inside run-to-run noise; raise `-c` for a longer window (at least 327 680 with our cards, 393 216 with `-ctk q8_0 -ctv q8_0`, 524 288 and more with `q4_0` — needles stay at 4/4 on every type) and keep half a gigabyte free after load. The full profile with every measurement is in [`profile.md`](profile.md) and in the collapsed sections below.

*No sponsor, no funding: this project runs on likes alone. If this card helped, tap **♥** on the Hub.*

## Pick a card

| Card | Draft VRAM | What it is | Verdict |
|---|---:|---|---|
| **★ `LowVRAM-L3.gguf`** | **849 MiB (−45.5 %)** | FFN IQ2_XXS with our importance matrix, attention/fc/conv Q3_K, selectors Q6_K | **Recommended.** tau +3.4 % vs official (noise), −1.2 % vs L1b; decode +4.9 % vs official |
| `LowVRAM-L1b.gguf` | 1 285 MiB (−17.5 %) | FFN Q3_K, selectors Q8_0 — no importance matrix | tau −1.3 % vs official (noise, 8 pairs): the fallback if you don't want a calibrated card |
| `LowVRAM-L1a.gguf` | 1 223 MiB (−21.5 %) | FFN Q3_K, selectors Q3_K | tau −3.7 % vs official (noise) |
| `LowVRAM-L2b.gguf` | 986 MiB (−36.6 %) | FFN Q2_K blind, attention Q3_K | tau −6.9 % vs official (a visible trend) — superseded by L3, smaller and at parity |

Files are `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-<card>.gguf`; `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-imatrix-ffn-onpolicy.dat` is only needed to rebuild L3 yourself. The draft has no token embedding and no output head of its own: like the official card it borrows both from the running target model, so the card file is the whole cost of the drafter (plus 45 MiB of its own small KV cache). The type of every one of the 81 tensors is in `tensor-allocation/`.

<details>
<summary>Draft VRAM per card</summary>

<img src="diagrams/vram.svg" alt="Draft VRAM per card: official Q4_K 1557 MiB, LowVRAM-L3 849, L1b 1285, L1a 1223, L2b 986" width="720">

</details>

## Why it works

**Every megabyte of the drafter is context.** Muse Glimmer 1.5 30B is dense: with the IQ2_S trunk on a 16 GB card everything lives in VRAM, and the official drafter takes 1 557 MiB. Its KV cache grows only on the 13 global layers (13.3 KiB per token with f16), so 708 MiB is about 54 000 tokens of context — or headroom on a larger card.

**Mixed precision beats uniform 8-bit.** Q8_0 inflates the drafter to 2 810 MiB and buys nothing (tau +1.0 % vs Q4_K, noise). The 1.0.0 cards showed which groups are sensitive (the two selector tables) and which are not (the FFN); in 1.1.0 every remaining group was measured one at a time — attention, fc, conv_proj, selectors — and none loses tau in 3-bit. L3 keeps the selector tables in Q6_K and the norms in F32, puts attention/fc/conv in Q3_K, and calibrates the FFN (75 % of the weights) down to IQ2_XXS with an importance matrix collected on our own prompts in a live speculative session. A blind 2-bit FFN loses 7–10 %; the calibrated one loses nothing.

**The profile beats the default.** The trunk READMEs quote `--spec-draft-n-max 15`; on this dense trunk that is the slow setting — a 16-token verification batch costs a full trunk step while positions 5…15 are accepted 2–4 % of the time. `n_max 4` + probabilistic drafting is 18 % (code) to 45 % (prose) faster than the quoted setting — more than the choice of quantization.

Not everything worked, and it is written down: a trimmed draft vocabulary, a blind 2-bit FFN, the official Q8_0, `n_max 15` — see «What we tried» below.

<details>
<summary>What takes memory</summary>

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

</details>

<details>
<summary>Tokens per verification round</summary>

Profile above, 600 generated tokens, 2 restarts × {code, prose} × {EN, RU} = 8 pairs per card, sampled at temp 1.0 (tau = accepted tokens per verification round; the target verifies every drafted token, so the output distribution is the trunk's). Verdicts use the sign rule: all pairs of one sign and |mean| ≥ 8 % → SIGNIFICANT, 3–8 % → HINT, otherwise NOISE. The L3 row comes from the 1.1.0 session (official card there: tau 2.67, 81.1 t/s; L1b: 2.81, 86.5 t/s).

| Drafter | Draft VRAM | tau mean | acceptance | decode, t/s | Δtau vs official | signs | verdict | Δdecode |
|---|---:|---:|---:|---:|---:|---|---|---:|
| Official Q4_K | 1 557 MiB | 2.74 | 43.7 % | 82.8 | – | – | – | – |
| **LowVRAM-L1b** | 1 285 MiB | 2.67 | 41.9 % | 82.8 | **−1.3 %** | 2+/6− | NOISE (parity) | +1.1 % |
| LowVRAM-L1a | 1 223 MiB | 2.64 | 41.0 % | 81.6 | −3.7 % | 2+/6− | NOISE | −1.4 % |
| LowVRAM-L2b | 986 MiB | 2.54 | 38.6 % | 78.3 | −6.9 % | 2+/6− | NOISE, a visible trend | −5.2 % |
| LowVRAM-L3 (1.1.0, measured in its own session with the official card and L1b, 12 pairs) | 849 MiB | 2.75 | 43.9 % | 84.8 | **+3.4 %** | 9+/3− | NOISE (parity; −1.2 % vs L1b, 4+/8−) | +4.9 % |

On agent trajectories (six tool-call tasks, greedy, 40–54 tool calls per run) L1b is indistinguishable from the official card: tau 4.03 against 4.03, decode +1.4 %; L1a −4.5 % tau, L2b −4.9 %; L3 +1.0 / +0.6 % tau, +2.7 / +2.1 % decode, acceptance 74.4 / 75.1 % against 73.4 / 74.5 %.

<img src="diagrams/curve.svg" alt="VRAM saved against tau change per verification round: a curve from the official card to the slim card, L3 and the community mix" width="720">

What the curve says: the FFN in Q3_K is free; the two selector tables are the sensitive tensors (Q3_K selectors cost about 2.4 points of tau, Q8_0 restores parity — so L1b keeps them at Q8_0); the FFN in Q2_K is where tau starts to drop (−7…−10 %) — until the 2-bit FFN is calibrated with an importance matrix: then it is free again, and that is L3 (below). Every number, the per-pair signs and the full decode columns are in [`docs/measurements.md`](docs/measurements.md).

</details>

<details>
<summary>The 16 GB profile: the bigger win</summary>

The official recommendation for this model is `--spec-draft-n-max 15`. On a dense trunk that is the slow setting: a verification batch of 16 costs a full trunk step while acceptance on positions 5…15 is 2–4 %, so the extra drafted tokens are mostly discarded. Measured on the official card, 2 restarts × 2 prompts per kind:

| n_max | draft sampling | code, t/s | prose, t/s |
|---|---|---:|---:|
| 4 | probabilistic | **100.1** | **71.4** |
| 4 | greedy | 90.7 | 65.3 |
| 15 | greedy (the quoted setting) | 85.0 | 49.2 |
| 15 | probabilistic | 92.1 | 57.1 |

`n_max 4` + probabilistic is **×1.81 on code and ×1.29 on prose against the trunk alone** (55.4 t/s), and +18 % / +45 % against the quoted setting. With it, the L1b card turns 272 MiB into about 20k tokens of context at parity, and L3 708 MiB into about 53k. Details and the KV-cache / context-ceiling tables: [`profile.md`](profile.md).

</details>

<details>
<summary>The community "Q2_K_S-MIX", measured hard</summary>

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

</details>

<details>
<summary>The problem, in the drafter's own numbers</summary>

Muse Glimmer 1.5 30B is dense: on a 16 GB card with the IQ2_S trunk (ISTA GSQ-RCO) everything lives in VRAM — 8.7 GB of weights on the GPU, the 2.5 GB token embedding in system memory — and the official DFlash-2 drafter adds **1 557 MiB**. The KV cache grows only on the 13 global layers (13.3 KiB per token with f16), so on this model every megabyte of the drafter is context: 272 MiB is about 20 000 tokens of f16 context (39 000 with q8_0), 571 MiB about 43 000 (82 000).

The drafter has 2.66 B parameters; 75 % of them are the FFN of its five blocks, 13 % the attention projections, 8 % the feature projection, 4 % the two selector tables. Meta ships it as Q4_K with two FFN-down and two attention-V tensors kept in Q6_K — already a tensor-wise allocation. We asked how much further that allocation goes before the drafter stops predicting, and changed one tensor group at a time to find out. The FFN in Q3_K costs nothing measurable — that is L1b, the recommended card of 1.0.0. With an importance matrix the FFN goes down to IQ2_XXS at the same parity, and attention, fc and conv_proj to Q3_K for free: that is L3, the recommended card since 1.1.0.

</details>

<details>
<summary>How it was made</summary>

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

</details>

<details>
<summary>Tested with · Not covered · What we tried · Limits</summary>

### Tested with
- Target: `Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S.gguf` (ISTA-DASLab), 11.81 GB; the official INT4 and Q4_K trunks were not measured.
- Engine: stock llama.cpp build 12345 on Windows, one RTX 4070 Ti SUPER (16 376 MiB usable), desktop ≈ 1 GiB.
- Sampling: the GGUF's recommended `temp 1.0 / top_p 0.95 / top_k 64 / min_p 0`; code cells with `reasoning_effort low`, prose with the default effort; greedy for the lossless and agent checks.
- Materials: EN and RU code, EN and RU prose, four held-out materials per kind for the vocabulary experiment, six tool-call agent tasks.
- Importance matrix (L3): collector patch by andrew-paul on an instrumented build 13005, 48 tensors captured (the two selector codebooks are not reached by the callback), FFN-only for the card.
- Lossless: greedy 400-token continuations of six prompts with and without each drafter are near-ties (common prefixes of 500–935 characters) for every card, exactly as for the official card on the same profile (L3: 558–1228 characters); one prompt diverges at token 22 inside the model's echo of the prompt, identically for all six drafters.

### Not covered
Other trunks and quants of the target; other GPUs, CPU, Metal; the vision projector (the draft is text-only); contexts beyond 115k for decode; a speed ranking of the KV-cache types at depth (single passes, tau lottery of 2.3–4.6 — see `profile.md`); `reasoning_effort` other than low and default; energy per token for the released cards; calibration corpora other than the two described; a replica of the L3 session on another day (the L3 numbers are one session, 2 restarts).

### What we tried
- **L2a** (FFN Q2_K only, 1 030 MiB): tau −9.5 % (1+/7−) — dominated by the slim card, which saves more VRAM for less tau; not released.
- **Trimmed draft vocabulary** (`d2t`): a 5 846-token list built from 31.5k tokens of the trunk's own generations (plus 2 048 special tokens) covers held-out generations only 64–87 % of the time; even 1.03 M tokens of text yield just 22 049 distinct tokens of this vocabulary. Inside the corpus the trimmed cards were faster than L1b (+2.5…+10 % tau, +4.7…+12.6 % decode for 21–39 MiB); on held-out materials the two 5 846-token cards lost 14–16 % tau (code alone −23…−26 %) and the 25 661-token card 5.7 %. Not an option for this model.
- **`n_max 15`**, recommended by the trunk's READMEs: slower than `n_max 4` on this dense trunk everywhere (prose −33 %).
- **The official Q8_0 drafter**: 2 810 MiB, no gain over Q4_K (tau +1.0 %, 4+/4−; decode −4.0 %).
- **Attention, fc, conv_proj and the selectors in 3-bit** (one group at a time on top of L1b): attention Q3_K +4.0 %, fc Q3_K +1.6 %, conv_proj Q3_K +5.7 %, selectors Q6_K +2.2 %, Q5_K +2.1 % tau — all noise, none loses; so all of them went into L3 (Q6_K kept for the selectors as the conservative choice).
- **A six-short-prompt importance matrix** (the community recipe): parity too, on average 2–5 points behind the on-policy one on IQ3_XXS and IQ2_XXS — enough for parity, no reason to prefer it.
- **FFN IQ3_XXS / IQ2_XS with the matrix** (1 196 / 1 018 MiB): parity as well; L3's IQ2_XXS is smaller at the same parity, so the two are not released as separate cards (numbers in `docs/measurements.md` §10).

### Limits
One GPU, one build, one trunk: the numbers are a measured profile of that setup, not a benchmark of the cards on other hardware. Tau at temp 1.0 varies by ±0.3 between restarts on this trunk; verdicts are therefore read from the signs of all pairs, and differences under 3 % should be treated as parity whatever their sign. The free-VRAM figures assume a ~1 GiB desktop; a heavier desktop lowers every context ceiling by (its extra VRAM) ÷ 13.3 KiB per token.

</details>

<details>
<summary>Files and SHA-256</summary>

| File | Bytes | SHA-256 |
|---|---:|---|
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1b.gguf` | 1 360 567 968 | `e6de4b3869e2db30360965e1365fd50412b249cce7fc2da0a2812a632019c844` |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L1a.gguf` | 1 295 104 416 | `ec60b604debd82383b4e6a91f26b722717e47439708f0a550d6f79f8c82146b2` |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L2b.gguf` | 1 047 368 096 | `d90d0d905fb55376b9323091db5a1b81d7713d70f220028b90de32da22c7be3c` |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-L3.gguf` | 903 473 312 | `e0642d7fee440b86a2426f4143ca257664e699ccbba25eae573be4aed22b649f` |
| `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-imatrix-ffn-onpolicy.dat` | 668 320 | `b7b31ad632ab024cb732e7cb2b4f3cc31fa18d60aa0cc512356786e309f8e2ce` |

Same list as `SHA256SUMS` in the repository. L3 rebuilds byte for byte from the official BF16 source with `lowvram/build_cards.py --imatrix` (the GGUF header stores the matrix file name; keep the published name).

</details>

**Code, measurements and release notes:** [github.com/vmfu/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM](https://github.com/vmfu/DFlash2-Muse-Glimmer-1.5-30B-LowVRAM) · issues and pull requests go there. 

Apache License 2.0. The cards are requantizations of Meta's DFlash-2 assistant for Muse Glimmer 1.5 30B (Apache-2.0), built from the ggml-org GGUF conversion; see `NOTICE.txt` for the upstream works and the community card we measured against.
