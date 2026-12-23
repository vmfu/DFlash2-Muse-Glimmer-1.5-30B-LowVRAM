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