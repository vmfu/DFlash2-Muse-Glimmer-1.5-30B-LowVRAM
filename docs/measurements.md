# Measurements

Every number below comes from a run manifest written by the lane tooling (one lane per cell, restart per cell, warm-up before the first cell, 600 generated tokens, counters from `/metrics`). Setup: one RTX 4070 Ti SUPER (16 376 MiB usable), Windows, desktop ≈ 1 GiB; trunk `Muse-Glimmer-1.5-30B-GSQ-RCO-IQ2_S` (ISTA-DASLab); llama.cpp build 12345 (`--spec-type draft-dflash`, the build's name for the DFlash-2 implementation); sampling `temp 1.0 / top_p 0.95 / top_k 64 / min_p 0` unless greedy; code cells = `reasoning_effort low`, prose cells = default effort. tau = accepted tokens per verification round. Verdicts follow the sign rule: all pairs of one sign and |mean| ≥ 8 % (tau) / 10 % (decode) → SIGNIFICANT, 3 / 5 % → HINT, otherwise NOISE; 8 pairs = 2 restarts × {code, prose} × {EN, RU}.

## 1. Trunk alone and the official drafter (Q4_K)

| Material | Trunk alone, greedy, t/s | Official Q4_K, n_max 15 greedy, t/s | × trunk | tau (greedy) |
|---|---|---|---|---|
| en-code | 54.7 | 71.9 | 1.314 | 3.24 |
| en-code-2 | 54.6 | 76.0 | 1.392 | 3.46 |
| en-prose | 54.6 | 54.8 | 1.004 | 2.45 |
| ru-code | 54.6 | 86.2 | 1.579 | 3.95 |
| ru-prose | 54.8 | 52.4 | 0.956 | 2.35 |
| ru-prose-2 | 54.7 | 59.9 | 1.095 | 2.7 |

Trunk alone at temp 1.0: 55.3–55.5 t/s on all four base materials.

## 2. Draft length and sampling (decode, t/s; 2 restarts × 2 prompts)

| n_max | draft sampling | kind | decode EN / RU | decode mean | tau mean | acceptance mean |
|---|---|---|---|---|---|---|
| 4 | greedy | code | 100.85 / 80.55 | 90.7 | 2.99 | - |
| 4 | greedy | prose | 65.8 / 64.85 | 65.32 | 2.12 | - |
| 4 | prob | code | 106.0 / 94.2 | 100.1 | 3.34 | 58.8 % |
| 4 | prob | prose | 70.7 / 72.05 | 71.38 | 2.34 | 33.58 % |
| 6 | greedy | code | 88.65 / 73.9 | 81.28 | 3.12 | 35.33 % |
| 6 | greedy | prose | 58.0 / 57.9 | 57.95 | 2.2 | 20.1 % |
| 8 | greedy | code | 91.9 / 75.6 | 83.75 | 3.69 | 33.78 % |
| 8 | greedy | prose | 52.45 / 48.35 | 50.4 | 2.18 | 14.82 % |
| 8 | prob | code | 87.8 / 73.9 | 80.85 | 3.56 | 32.1 % |
| 8 | prob | prose | 55.5 / 60.45 | 57.98 | 2.51 | 19.07 % |
| 15 | greedy | code | 99.45 / 70.45 | 84.95 | 3.85 | - |
| 15 | greedy | prose | 48.85 / 49.55 | 49.2 | 2.18 | - |
| 15 | prob | code | 112.05 / 72.1 | 92.07 | 4.2 | 21.45 % |
| 15 | prob | prose | 55.75 / 58.4 | 57.08 | 2.54 | 10.4 % |

## 3. Context window vs KV-cache type

| KV type | Largest context with ≥ 500 MiB free after load | VRAM free @131k | needles @114 688 |
|---|---|---|---|
| q8_0 | 393216 | 3122 MiB | 4/4 |
| q4_0 | 524288 | 3562 MiB | 4/4 |
| f16 | 229376 | 2328 MiB | 4/4 |

Ceilings in this table were measured at `-ub 512`; with the recommended `-ub 256` (341 MiB less compute buffer) the f16 ceiling is 294 912 with the official drafter and at least 327 680 with every released card (upper end of the tested ladder). Needles: four facts retrieved from a 114 688-token context on every KV type.


## 4. Cards: VRAM, tau and decode against the official Q4_K drafter (profile: n_max 4, probabilistic)

| Card | Draft VRAM, MiB | Saved | tau mean | acceptance mean | decode mean, t/s | Δtau vs official | signs | verdict | Δdecode | signs |
|---|---|---|---|---|---|---|---|---|---|---|
| Official Q4_K | 1556.95 | – | 2.74 | – | 82.8 | – | – | – | – | – |
| LowVRAM-L1b (recommended) | 1285.06 | 17.5 % | 2.671 | 41.887 % | 82.812 | -1.269 % | 2+/6- | NOISE | 1.098 % | 3+/5- |
| LowVRAM-L1a | 1222.63 | 21.5 % | 2.636 | 40.963 % | 81.625 | -3.708 % | 2+/6- | NOISE | -1.431 % | 2+/6- |
| LowVRAM-L2b (slim) | 986.37 | 36.6 % | 2.541 | 38.625 % | 78.275 | -6.888 % | 2+/6- | NOISE | -5.224 % | 2+/6- |
| L2a (not released) | 1029.53 | 33.9 % | 2.45 | 36.362 % | 75.45 | -9.525 % | 1+/7- | NOISE | -7.994 % | 1+/7- |
| Community Q2_K_S-MIX (repacked, see README) | 874.99 | 43.8 % | 2.79 | 44.875 % | 85.237 | 1.925 % | 4+/4- | NOISE | 2.948 % | 4+/4- |
| Official Q8_0 | 2809.95 | +80.5 % larger | 2.74 | 43.6 % | 78.85 | 1.039 % | 4+/4- | NOISE | -3.974 % | 2+/6- |

Official-recommendation mode (`n_max 15`, greedy, 4 pairs): official Q4_K tau 3.019 / 67.525 t/s; community MIX tau 3.26 / 72.725 t/s (Δtau 9.592 %, 3+/0-; Δdecode 9.252 %).

### Agent trajectories (tool calls, greedy, 6 tasks, 40–54 tool calls per run)

| Drafter | tau | acceptance | decode, t/s | rounds | tool calls | Δtau vs official |
|---|---|---|---|---|---|---|
| Official Q4_K | 4.027 | 75.7 % | 121.9 | 1025 | 53 | 0 % |
| LowVRAM-L1b (recommended) | 4.027 | 75.7 % | 123.6 | 1055 | 52 | 0.0 % |
| LowVRAM-L1a | 3.845 | 71.1 % | 118.5 | 890 | 40 | -4.5 % |
| LowVRAM-L2b (slim) | 3.831 | 70.8 % | 116.6 | 1098 | 50 | -4.9 % |
| L2a (not released) | 3.852 | 71.3 % | 117.7 | 1016 | 48 | -4.3 % |
| Community Q2_K_S-MIX (repacked, see README) | 4.131 | 78.3 % | 126.1 | 1074 | 54 | 2.6 % |

## 5. Context ceilings with the cards (f16 KV, `-ub 256`)

| Drafter | Largest context validated with ≥ 500 MiB free | VRAM free at 262 144 / 294 912 / 327 688 |
|---|---|---|
| Official Q4_K | 294912 | 1407 / 975 / 543 |
| LowVRAM-L1b (recommended) | 327680 (327 680 = upper end of the ladder) | 1330 / 898 / 525 |
| LowVRAM-L1a | 327680 (327 680 = upper end of the ladder) | 1392 / 960 / 528 |
| LowVRAM-L2b (slim) | 327680 (327 680 = upper end of the ladder) | 1687 / 1255 / 823 |

## 6. Lossless check (greedy, 400 tokens, 6 materials)

For every drafter, including the official Q4_K on the same profile: 5 of 6 materials are near-ties (common prefix 500–935 characters; batch verification and single-token decode diverge on logit ties), one material (`ru-prose-2`) diverges at token 22 inside the model's echo of the prompt — identically for all six drafters, so it is a property of the verification batch, not of the quantization.

## 7. What we tried and did not release

| Variant | Draft VRAM, MiB | Δtau vs official (8 pairs) | Why not released |
|---|---|---|---|
| L2a (FFN Q2_K) | 1029.53 | -9.525 % (1+/7-) | dominated by the slim card: less VRAM saved, more tau lost |
| d2t, 5 846 tokens, head Q4_K | 1305.98 (Δ 20.92) | in-domain 2.524 % (5+/2-); held-out -15.49 % (1+/7-) | vocabulary trimmed: gains stay inside the corpus, held-out materials lose tau with every uncovered token |
| d2t, 5 846 tokens, head Q8_0 | 1324.53 (Δ 39.47) | in-domain 9.972 % (3+/1-); held-out -13.956 % (1+/7-) | vocabulary trimmed: gains stay inside the corpus, held-out materials lose tau with every uncovered token |
| d2t, 25 661 tokens, head Q4_K | 1376.88 (Δ 91.82) | in-domain 2.232 % (5+/3-); held-out -5.718 % (3+/5-) | vocabulary trimmed: gains stay inside the corpus, held-out materials lose tau with every uncovered token |

Draft-vocabulary coverage on held-out generations: 5 846-token list 64.129–86.6 % (mean 76.774), 25 661-token list 82.572–94.4 % (mean 89.001). The target's vocabulary is long-tailed: one million tokens of text contain only 22 049 distinct tokens.


## 8. Community Q2_K_S-MIX, measured hard (repacked file; original and repack give identical tau under greedy on a fork build that accepts both)

| Test | Pairs | Δtau vs official | signs | verdict | Δdecode |
|---|---:|---:|---|---|---:|
| Profile (`n_max 4`, probabilistic), 3 restarts × 6 prompts | 18 | -3.296 % | 8+/10- | NOISE | -1.39 % (9+/9-) |
| `n_max 15` greedy, 3 restarts × 4 prompts | 10 | 0.341 % | 4+/6- | NOISE | -2.136 % (3+/7-) |
| Acceptance per position, profile cells (0…3) | 18 cells | [70.083, 46.906, 31.944, 23.044] against [74.017, 50.939, 34.556, 24.328] % | – | 1…4 points lower on every position | – |
| Agent trajectories, greedy, 2 runs | 2 | -0.2 % / 3.0 % | – | noise | 1.5 % / 4.6 % |
| Energy per 1 000 tokens, net (one run each) | 1 | 2 439 against 2 498 J | – | parity | – |
| Decode at 114 688 tokens of context (one pair) | 1 | tau 3.98 against 3.74 | – | +10 % decode (single pass) | – |

Per pair, profile: en-code 1.12; en-code-2 -8.81; ru-code -5.8; en-prose -8.43; ru-prose 10.18; ru-prose-2 1.89; en-code -0.59; en-code-2 -25.47; ru-code 5.0; en-prose -10.84; ru-prose 7.72; ru-prose-2 7.7; en-code -2.14; en-code-2 -14.42; ru-code -11.15; en-prose -16.08; ru-prose 4.42; ru-prose-2 6.37.

Per pair, `n_max 15` greedy: en-code -0.84; ru-code -13.56; en-prose 25.89; ru-prose 15.04; en-code -12.78; ru-code -1.24; en-prose 2.02; ru-prose 8.29; en-code -6.67; ru-code -12.74. The card's own +9.6 % tau in this mode (4 pairs on its lane) did not reproduce on ten pairs here.

## 9. Sensitivity map: one group at a time (1.1.0)

Five more cards were built from the same BF16 source: the recommended L1b with exactly one tensor group changed. Each was measured against the official Q4_K and against L1b in one session with both of them, 8 pairs = 2 restarts × {code, prose} × {EN, RU}. No group loses tau; the positive means of attention and conv_proj are inside the ±10 % spread of single pairs and are read as parity.

| Group changed (on top of L1b) | Draft VRAM, MiB | Δtau vs L1b | signs | Δtau vs official | signs |
|---|---:|---:|---|---:|---|
| attention q/k/v/output → Q3_K | 1241.9 | 3.982 % | 6+/2- | 2.995 % | 6+/2- |
| fc → Q3_K | 1257.0 | 1.574 % | 5+/3- | 0.595 % | 4+/4- |
| conv_proj (attn, ffn) → Q3_K | 1271.0 | 5.695 % | 6+/2- | 4.653 % | 4+/3- |
| selectors → Q6_K | 1261.2 | 2.214 % | 4+/4- | 1.336 % | 5+/3- |
| selectors → Q5_K | 1248.1 | 2.099 % | 6+/2- | 1.164 % | 4+/3- |

L1b against the official card in the same session: -0.911 % (3+/5-). A blind Q2_K on the FFN had already been measured at −7…−10 % (section 7), so the 3-bit line is where the K-quants stop being free and the 2-bit line needs calibration — which is what the importance matrix provides.

## 10. The FFN with an importance matrix, and two calibration corpora (1.1.0)

Importance for the drafter's weights can only come from the drafter's own activations, so the matrix was collected in a live speculative session (stock llama.cpp with the `dflash-imatrix` collector patch by andrew-paul, instrumented build 13005) on the official Q4_K drafter, profile `n_max 4` probabilistic, temp 1.0. Only the 15 FFN tensors were calibrated (all other groups stay blind, as in L1b). Two corpora: **U**, on-policy — 24 profile requests (6 prompts × 4) plus two agent sessions (58 + 51 tool calls), then 128k prose, 128k code and 220k prose contexts with 1 500-token answers: 8.49 M observations; **S**, the short recipe of the community card — the same 6 prompts once: 0.30 M observations.

| FFN type | Calibration | Draft VRAM, MiB | Saved | Δtau vs L1b | signs | Δtau vs official | signs |
|---|---|---:|---:|---:|---|---:|---|
| IQ3_XXS | U (on-policy) | 1195.9 | 23.2 % | 0.166 % | 5+/6- | 3.475 % | 8+/4- |
| IQ3_XXS | S (6 short prompts) | 1195.9 | 23.2 % | -1.923 % | 4+/8- | 0.901 % | 6+/6- |
| IQ2_XS | U (on-policy) | 1017.7 | 34.6 % | 0.5 % | 6+/6- | 3.356 % | 9+/3- |
| IQ2_XS | S (6 short prompts) | 1017.7 | 34.6 % | 0.323 % | 7+/5- | 3.458 % | 8+/4- |
| IQ2_XXS | U (on-policy) | 958.3 | 38.5 % | 1.768 % | 6+/6- | 4.709 % | 7+/4- |
| IQ2_XXS | S (6 short prompts) | 958.3 | 38.5 % | -2.916 % | 4+/8- | 0.338 % | 6+/6- |

All six cards are at parity with both references. The on-policy corpus U is not behind S anywhere (means +2.1 and +4.7 points ahead on IQ3_XXS and IQ2_XXS, level on IQ2_XS — all inside noise): a short corpus is enough for parity, the long one buys nothing measurable here. The blind Q2_K FFN of the 1.0.0 slim card lost 7…10 %; the calibrated IQ2_XXS FFN loses nothing at an even smaller size.

Importance matrix files: U `b7b31ad632ab024c…` (15 tensors, 827 035 FFN observations, published as `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-imatrix-ffn-onpolicy.dat`); the full U before the FFN cut `4bd3ba5d0ae4840a…` (48 tensors, 8,493,871 observations); S `acf4f2550dcd95da…` (295,076 observations). max/mean of the input sums: fc 1666, `blk.0.ffn_gate` 6.6 (U) against 15.2 (S).

## 11. The combination L3: everything that measured free, together (1.1.0)

L3 = FFN IQ2_XXS (calibrated with U) + attention Q3_K + fc Q3_K + conv_proj Q3_K + selectors Q6_K; `selector_hidden` and `output` stay Q4_K, norms F32. One session with the official Q4_K and L1b, 2 restarts × {code, prose} × {EN, RU, a third prompt per kind} = 12 pairs.

| Comparison | Pairs | Δtau | signs | Δdecode | Acceptance per position 0…3 |
|---|---:|---:|---|---:|---|
| L3 against the official Q4_K | 12 | 3.359 % | 9+/3- | 4.867 % (9+/3-) | 71.6 / 48.0 / 32.3 / 23.2 % against 71.4 / 45.1 / 29.8 / 21.2 % |
| L3 against L1b | 12 | -1.238 % | 4+/8- | -1.358 % (4+/8-) | against 73.1 / 49.8 / 33.8 / 24.0 % |
| Agent trajectories, greedy, 2 runs | 2 | +1.0 / +0.6 % | – | +2.7 / +2.1 % | acceptance 74.4 / 75.1 % against 73.4 / 74.5 % |

Per pair against the official card: en-code 3.24; en-code-2 10.13; ru-code -6.28; en-prose 6.01; ru-prose -2.46; ru-prose-2 7.31; en-code 0.39; en-code-2 3.06; ru-code 0.17; en-prose -12.45; ru-prose 15.54; ru-prose-2 15.65.
Per pair against L1b: en-code -6.97; en-code-2 -12.52; ru-code -15.31; en-prose 9.01; ru-prose -6.29; ru-prose-2 7.49; en-code 7.04; en-code-2 -2.55; ru-code -0.95; en-prose -4.91; ru-prose -0.63; ru-prose-2 11.74.

Lossless (greedy, 400 tokens, 6 prompts): five near-ties with common prefixes of 558–1228 characters (139–307 tokens); `ru-prose-2` diverges at token 22 inside the echo of the prompt — the same class as the official card and every 1.0.0 card (section 6).
