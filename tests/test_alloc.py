# -*- coding: utf-8 -*-
"""Tests for the LowVRAM package: tensor allocations are complete and differ by one group per step; build_cards plans the
types of every published card (header parsing only; LOWVRAM_HEADER points at any card or the BF16 source)."""
import os
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
sys.path.insert(0, HERE)
from lowvram.build_cards import LAYOUTS, plan_types, read_header, BASE_TYPE   # noqa: E402

ALLOC = os.path.join(HERE, "tensor-allocation")
GROUPS = ("ffn", "attn", "conv", "fc", "selectors", "norms")
ALLOWED = {"F32", "Q8_0", "Q6_K", "Q5_K", "Q4_K", "Q3_K", "Q2_K", "IQ2_XXS", "IQ2_S", "IQ3_S", "IQ4_NL", "BF16"}


def load(name):
    rows = {}
    for line in open(os.path.join(ALLOC, name + ".txt"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        t, ty, dims, nb, grp = line.rstrip().split(chr(9))
        rows[t] = (ty, grp)
    return rows


class AllocationTests(unittest.TestCase):
    def test_every_card_lists_all_tensors_with_allowed_types(self):
        off = load("official-Q4_K")
        self.assertEqual(len(off), 81)
        for name in ("L1a", "L1b", "L2a", "L2b"):
            c = load(name)
            self.assertEqual(set(c), set(off), name)
            self.assertTrue(all(t in ALLOWED for t, _ in c.values()), name)
            self.assertTrue(all(g in GROUPS for _, g in c.values()), name)

    def test_tree_one_group_per_step(self):
        def changed(a, b):
            return sorted({a[n][1] for n in a if a[n][0] != b[n][0]})
        self.assertEqual(changed(load("L1a"), load("L1b")), ["selectors"])     # selectors only
        self.assertEqual(changed(load("L1a"), load("L2a")), ["ffn"])           # FFN only
        self.assertEqual(changed(load("L2a"), load("L2b")), ["attn"])          # attention only

    def test_plan_types_matches_allocations(self):
        header = os.environ.get("LOWVRAM_HEADER")
        if not header or not os.path.exists(header):
            self.skipTest("LOWVRAM_HEADER not set: set it to any LowVRAM card or the BF16 source")
        tensors, names, _ = read_header(header)
        for card in ("L1a", "L1b", "L2a", "L2b"):
            plan = plan_types(tensors, LAYOUTS[card][0], names)
            pub = load(card)
            self.assertEqual([n for n in plan if plan[n] != pub[n][0]], [], card)
        self.assertEqual(BASE_TYPE, "Q4_K")


if __name__ == "__main__":
    unittest.main()