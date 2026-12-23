# Changelog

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
