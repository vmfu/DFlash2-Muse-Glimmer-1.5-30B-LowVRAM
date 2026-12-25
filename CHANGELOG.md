# Changelog

## 1.1.0 — 2026-12-25

* `LowVRAM-L3` — recommended: FFN IQ2_XXS calibrated with an importance matrix, attention/fc/conv Q3_K, selectors Q6_K; **849.1 MiB of draft VRAM (−45.5 % vs the official Q4_K)**. 12 pairs in one session with the official card and L1b: tau +3.359 % vs official (9+/3-), -1.238 % vs L1b (4+/8-), decode +4.867 % / -1.358 %; agent trajectories +1.0 / +0.6 % tau; lossless as the official card.
* `DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-imatrix-ffn-onpolicy.dat` — the importance matrix of the 15 FFN tensors (collected in a live speculative session on our own prompts: 24 profile requests, two agent sessions, 128k/128k/220k contexts); `lowvram/build_cards.py --imatrix`.
* `docs/measurements.md` §9–11: the sensitivity map (attention, fc, conv_proj, selectors measured one group at a time — no group loses tau), the FFN curve IQ3_XXS / IQ2_XS / IQ2_XXS with two calibration corpora (on-policy against six short prompts: parity either way), the L3 combination.
* `tensor-allocation/L3.txt` and the five sensitivity-map allocations; `tests/test_alloc.py` extended; `card/build.json` lists the tested cards.

## 1.0.0 — 2026-12-23

* Three cards built from the official BF16 DFlash-2 assistant with a tensor-wise allocation (no imatrix, no training):
  * `LowVRAM-L1b` — recommended: FFN Q3_K, selectors Q8_0; 1285 MiB of draft VRAM (−17.5 % vs the official Q4_K), tau parity
    (−1.3 % over 8 pairs, 2+/6−), +1.1 % decode.
  * `LowVRAM-L1a` — FFN Q3_K, selectors Q3_K; 1223 MiB (−21.5 %), tau −3.7 % (2+/6−).
  * `LowVRAM-L2b` — slim: FFN Q2_K, attention Q3_K; 986 MiB (−36.6 %), tau −6.9 % (2+/6−, a negative trend), decode −5.2 %.
* `profile.md`: measured 16 GB inference profile (n_max 4 + probabilistic drafting, `-ub 256`, KV-cache types and their context ceilings).
* `tensor-allocation/`: the type of all 81 tensors for the official card, the four layouts and the community mix.
* `docs/measurements.md`: every number with its verdict (sign rule over 2 restarts × 4 materials); agent trajectories; lossless check;
  the variants that were not released (L2a, trimmed draft vocabulary).

## 1.0.0 — card revision, 2026-12-23 (no card file changed)

* Model card: the recommended card is stated for what it is — −17.5 % drafter VRAM at parity (FFN in Q3_K, selectors kept in Q8_0); the profile section is promoted as the bigger win.
* `docs/measurements.md` §8: the community Q2_K_S-MIX measured hard (18 + 10 pairs, agent runs, per-position acceptance, energy, depth); its +9.6 % tau claim in the n_max 15 mode did not reproduce; original and repacked files give identical tau on a build that accepts both.
