# -*- coding: utf-8 -*-
"""Build the LowVRAM drafter cards for Muse Glimmer 1.5 30B from the official BF16 draft.

The official DFlash-2 assistant (`dflash-Muse-Glimmer-1.5-30B-BF16.gguf`, Meta / ggml-org conversion) is quantized with
`llama-quantize --pure --tensor-type <regex>=<type>`; every tensor that no rule matches gets the base type Q4_K, 1-D norms and
conv bases stay F32. No training, no new weights: the cards are the official body with a tensor-wise allocation. The L3 card
(1.1.0) additionally needs an importance matrix for its IQ2_XXS FFN — the one published with this repository (collected on our
own prompts in a live speculative session) or one collected the same way on yours:

    python build_cards.py --bf16 dflash-Muse-Glimmer-1.5-30B-BF16.gguf --llama-quantize /path/to/llama-quantize --out ./cards \
        --imatrix DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-imatrix-ffn-onpolicy.dat
    python build_cards.py --dry-run ...          # print the commands and the expected tensor types, build nothing

Requirements: Python 3.8+, `llama-quantize` from a llama.cpp build that knows the `dflash` architecture.
"""
import argparse
import hashlib
import json
import os
import re
import struct
import subprocess
import sys

BASE_TYPE = "Q4_K"
LAYOUTS = {                                   # card -> (overrides for llama-quantize, what changed vs the previous card)
    "official": (None, "the published Q4_K/Q6_K mix, for reference"),
    "L1a": ([r"blk\..*\.ffn_(gate|up|down)\.weight=Q3_K", r"selector_(predecessor|successor)\.weight=Q3_K"],
            "base: FFN Q3_K, selectors Q3_K, everything else Q4_K"),
    "L1b": ([r"blk\..*\.ffn_(gate|up|down)\.weight=Q3_K", r"selector_(predecessor|successor)\.weight=Q8_0"],
            "L1a + selectors Q8_0 (the two selector tables are the sensitive tensors)"),
    "L2a": ([r"blk\..*\.ffn_(gate|up|down)\.weight=Q2_K", r"selector_(predecessor|successor)\.weight=Q3_K"], "L1a + FFN Q2_K"),
    "L2b": ([r"blk\..*\.ffn_(gate|up|down)\.weight=Q2_K", r"blk\..*\.attn_(q|k|v|output)\.weight=Q3_K",
             r"selector_(predecessor|successor)\.weight=Q3_K"], "L2a + attention projections Q3_K"),
    "L3": ([r"blk\..*\.attn_(q|k|v|output)\.weight=Q3_K", r"fc\.weight=Q3_K", r"blk\..*\.(attn|ffn)_conv_proj\.weight=Q3_K",
            r"blk\..*\.ffn_(gate|up|down)\.weight=IQ2_XXS", r"selector_(predecessor|successor)\.weight=Q6_K"],
           "FFN IQ2_XXS with the published importance matrix, attention/fc/conv Q3_K, selectors Q6_K (needs --imatrix)"),
}
IQ_CARDS = {"L3"}                           # cards with an importance-matrix type: require --imatrix
BPW = {"F32": 32.0, "BF16": 16.0, "Q8_0": 8.5, "Q6_K": 6.5625, "Q5_K": 5.5, "Q4_K": 4.5, "Q3_K": 3.4375, "Q2_K": 2.625, "IQ2_XXS": 2.0625}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def read_header(path):
    """GGUF v3 header without gguf-py: {tensor: (dims, type id)} and the type-name table."""
    TYPE_NAMES = {0: "F32", 1: "F16", 2: "Q4_0", 3: "Q4_1", 6: "Q5_0", 7: "Q5_1", 8: "Q8_0", 9: "Q8_1", 10: "Q2_K", 11: "Q3_K",
                  12: "Q4_K", 13: "Q5_K", 14: "Q6_K", 15: "Q8_K", 16: "IQ2_XXS", 17: "IQ2_XS", 18: "IQ3_XXS", 20: "IQ4_NL", 21: "IQ3_S",
                  22: "IQ2_S", 23: "IQ4_XS", 24: "I8", 25: "I16", 26: "I32", 27: "I64", 28: "F64", 30: "BF16"}
    SIZES = {0: (1, 4), 1: (1, 2), 2: (32, 18), 3: (32, 20), 6: (32, 22), 7: (32, 24), 8: (32, 34), 9: (32, 36), 10: (256, 84), 11: (256, 110),
             12: (256, 144), 13: (256, 176), 14: (256, 210), 15: (256, 292), 16: (256, 66), 17: (256, 74), 18: (256, 98), 20: (32, 18),
             21: (256, 110), 22: (256, 82), 23: (256, 136), 24: (1, 1), 25: (1, 2), 26: (1, 4), 27: (1, 8), 28: (1, 8), 30: (1, 2)}
    with open(path, "rb") as f:
        if f.read(4) != b"GGUF":
            raise SystemExit(f"{path}: not GGUF")
        ver, = struct.unpack("<I", f.read(4))
        n_t, n_kv = struct.unpack("<QQ", f.read(16))

        def rs():
            n, = struct.unpack("<Q", f.read(8))
            return f.read(n).decode("utf-8", "replace")

        def skip(t):
            if t in (0, 1, 7, 12, 13, 24, 25, 26, 27, 28, 30):
                f.read({0: 4, 1: 2, 7: 1, 12: 8, 13: 8, 24: 1, 25: 2, 26: 4, 27: 8, 28: 8, 30: 2}[t])
            elif t in (2, 3):
                f.read(2)
            elif t in (4, 5, 6):
                f.read(4)
            elif t == 8:
                rs()
            elif t in (9, 10):
                et, = struct.unpack("<I", f.read(4))
                n, = struct.unpack("<Q", f.read(8))
                for _ in range(n):
                    skip(et)
            else:
                raise SystemExit(f"{path}: unknown KV type {t}")

        for _ in range(n_kv):
            rs()
            t, = struct.unpack("<I", f.read(4))
            skip(t)
        out = {}
        for _ in range(n_t):
            name = rs()
            nd, = struct.unpack("<I", f.read(4))
            dims = struct.unpack("<%dQ" % nd, f.read(8 * nd))
            ty, off = struct.unpack("<IQ", f.read(12))
            out[name] = (dims, ty)
    return out, TYPE_NAMES, SIZES


def nbytes(dims, ty, SIZES):
    block, b = SIZES[ty]
    n = 1
    for d in dims:
        n *= d
    return n // block * b


def plan_types(tensors, overrides, TYPE_NAMES):
    """Expected type of every tensor after `llama-quantize --pure --tensor-type ...` with base Q4_K (1-D stays F32)."""
    rules = [(re.compile(o.rsplit("=", 1)[0]), o.rsplit("=", 1)[1]) for o in (overrides or [])]
    plan = {}
    for name, (dims, ty) in tensors.items():
        if len(dims) != 2:
            plan[name] = TYPE_NAMES[ty]          # llama-quantize only quantizes 2-D tensors: 1-D norms and the 3-D conv bases keep their source type
            continue
        t = BASE_TYPE
        for rx, want in rules:
            if rx.search(name):
                t = want
        plan[name] = t
    return plan


def expected_mib(plan, tensors, SIZES, inv):
    return sum(nbytes(tensors[n][0], inv[t], SIZES) for n, t in plan.items()) / 2 ** 20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bf16", required=True, help="official DFlash-2 assistant in BF16 (GGUF)")
    ap.add_argument("--llama-quantize", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cards", default="L1b,L1a,L2b,L3", help="comma-separated subset of " + ",".join(LAYOUTS))
    ap.add_argument("--imatrix", help="importance matrix for the IQ cards (the published *-imatrix-ffn-onpolicy.dat, or one collected yourself)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    tensors, TYPE_NAMES, SIZES = read_header(a.bf16)
    inv = {v: k for k, v in TYPE_NAMES.items()}
    os.makedirs(a.out, exist_ok=True)
    report = {"source": os.path.basename(a.bf16), "source_sha256": sha256(a.bf16), "base_type": BASE_TYPE, "cards": {}}
    for card in a.cards.split(","):
        overrides, what = LAYOUTS[card]
        if card in IQ_CARDS and not a.imatrix:
            raise SystemExit(f"{card}: needs --imatrix (FFN IQ2_XXS is calibrated; a blind IQ2_XXS is not the published card)")
        plan = plan_types(tensors, overrides, TYPE_NAMES)
        exp = round(expected_mib(plan, tensors, SIZES, inv), 1)
        out = os.path.join(a.out, f"DFlash2-Muse-Glimmer-1.5-30B-LowVRAM-{card}.gguf")
        cmd = [a.llama_quantize, "--pure", "--allow-requantize"] + sum([["--tensor-type", o] for o in overrides], [])
        if card in IQ_CARDS:
            cmd += ["--imatrix", a.imatrix]
        cmd += [a.bf16, out, BASE_TYPE]
        print(f"{card}: {what}\n  expected tensor bytes {exp} MiB; command: {' '.join(cmd)}")
        if a.dry_run:
            continue
        subprocess.run(cmd, check=True)
        got, _, _ = read_header(out)
        bad = [n for n in plan if TYPE_NAMES.get(got[n][1]) != plan[n]]
        report["cards"][card] = {"file": os.path.basename(out), "size": os.path.getsize(out), "sha256": sha256(out), "expected_tensor_mib": exp,
                                 "overrides": overrides, "type_mismatches": bad}
        print(f"  built {out} ({os.path.getsize(out)} bytes), type mismatches: {len(bad)}")
    if not a.dry_run:
        json.dump(report, open(os.path.join(a.out, "build_report.json"), "w", encoding="utf-8"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
