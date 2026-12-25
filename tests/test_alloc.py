# -*- coding: utf-8 -*-
"""Tests for the LowVRAM package: tensor allocations are complete and differ by one group per step; build_cards plans the
types of every published card (header parsing only; LOWVRAM_HEADER points at any card or the BF16 source)."""
import os
import re
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
sys.path.insert(0, HERE)
from lowvram.build_cards import LAYOUTS, plan_types, read_header, BASE_TYPE   # noqa: E402

ALLOC = os.path.join(HERE, "tensor-allocation")
GROUPS = ("ffn", "attn", "conv", "fc", "selectors", "norms")
ALLOWED = {"F32", "Q8_0", "Q6_K", "Q5_K", "Q4_K", "Q3_K", "Q2_K", "IQ2_XXS", "IQ2_XS", "IQ3_XXS", "IQ2_S", "IQ3_S", "IQ4_NL", "BF16"}
SENSITIVITY = ("tested-A1-attn-Q3_K", "tested-A2-fc-Q3_K", "tested-A3-conv-Q3_K", "tested-A4-selectors-Q6_K", "tested-A5-selectors-Q5_K")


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
        for name in ("L1a", "L1b", "L2a", "L2b", "L3") + SENSITIVITY:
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

    def test_l3_changes_exactly_five_groups_from_l1b(self):
        def changed(a, b):
            return sorted({a[n][1] for n in a if a[n][0] != b[n][0]})
        self.assertEqual(changed(load("L1b"), load("L3")), ["attn", "conv", "fc", "ffn", "selectors"])
        l3 = load("L3")
        self.assertEqual({t for n, (t, _) in l3.items() if re.search(r"ffn_(gate|up|down)\.weight$", n)}, {"IQ2_XXS"})
        self.assertEqual({t for n, (t, _) in l3.items() if re.search(r"selector_(predecessor|successor)\.weight$", n)}, {"Q6_K"})
        self.assertEqual({t for n, (t, _) in l3.items() if re.search(r"attn_(q|k|v|output)\.weight$", n)}, {"Q3_K"})
        for name in SENSITIVITY:                           # each sensitivity-map card differs from L1b in one group only
            self.assertEqual(len(changed(load("L1b"), load(name))), 1, name)

    def test_plan_types_matches_allocations(self):
        header = os.environ.get("LOWVRAM_HEADER")
        if not header or not os.path.exists(header):
            self.skipTest("LOWVRAM_HEADER not set: set it to any LowVRAM card or the BF16 source")
        tensors, names, _ = read_header(header)
        for card in ("L1a", "L1b", "L2a", "L2b", "L3"):
            plan = plan_types(tensors, LAYOUTS[card][0], names)
            pub = load(card)
            self.assertEqual([n for n in plan if plan[n] != pub[n][0]], [], card)
        self.assertEqual(BASE_TYPE, "Q4_K")


if __name__ == "__main__":
    unittest.main()