# -*- coding: utf-8 -*-
"""核心不变量测试（stdlib unittest，不依赖 pytest）。

    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rs_agent.candidates import search_transfers  # noqa: E402
from rs_agent.checks import aggregate, gate_g2_ampacity  # noqa: E402
from rs_agent.model import load_case  # noqa: E402
from rs_agent.opendss_engine import solve  # noqa: E402
from rs_agent.topology import (  # noqa: E402
    energized_buses,
    find_path,
    has_cycle,
    isolation_check,
)

CASE = ROOT / "cases" / "demo_feeder"


class ModelTest(unittest.TestCase):
    def setUp(self):
        self.net, self.status, self.fault, self.rules = load_case(CASE)

    def test_case_shape(self):
        self.assertEqual(len(self.net.buses), 7)
        self.assertEqual(len(self.net.ties()), 2)
        self.assertEqual(len(self.net.sources), 2)

    def test_fault_isolated(self):
        g1 = isolation_check(self.net, self.status, self.fault)
        self.assertEqual(g1["verdict"], "pass", g1)

    def test_fault_closed_is_violation(self):
        st = dict(self.status)
        st["L23"] = True
        g1 = isolation_check(self.net, st, self.fault)
        self.assertEqual(g1["verdict"], "violation")
        self.assertIn("FAULT_BRANCH_CLOSED", [r["code"] for r in g1["reasons"]])

    def test_must_open_violation(self):
        """规定必须断开的支路被闭合 → 拒绝。"""
        st = dict(self.status)
        st["L23"] = True
        g1 = isolation_check(self.net, st, {"branch": "L23", "must_open": ["L23"]})
        codes = [r["code"] for r in g1["reasons"]]
        self.assertIn("FAULT_BRANCH_CLOSED", codes)
        self.assertIn("MUST_OPEN_CLOSED", codes)

    def test_loop_detected_when_tie_and_fault_closed(self):
        all_closed = {b: True for b in self.net.branches}
        cyclic, _ = has_cycle(self.net, all_closed)
        self.assertTrue(cyclic)

    def test_dead_zone(self):
        live = energized_buses(self.net, self.status)
        self.assertEqual(sorted(self.net.buses.keys() - live), ["B3"])

    def test_path_found(self):
        p = find_path(self.net, self.status, "B3", "B9")
        self.assertIsNone(p)  # 联络断开时不可达
        st = dict(self.status)
        st["T1"] = True
        p = find_path(self.net, st, "B3", "B9")
        self.assertIsNotNone(p)
        self.assertIn("T1", p)


class CandidateTest(unittest.TestCase):
    def setUp(self):
        self.net, self.status, self.fault, self.rules = load_case(CASE)

    def test_two_candidates(self):
        cands = search_transfers(self.net, self.status, self.fault, self.rules)
        self.assertEqual(len(cands), 2)
        self.assertEqual({c.tie_id for c in cands}, {"T1", "T2"})

    def test_no_candidate_when_loop(self):
        st = dict(self.status)
        st["L23"] = True
        cands = search_transfers(self.net, st, {"branch": "L23"}, self.rules)
        self.assertEqual(cands, [])

    def test_ampacity_gate_rejects_small_tie(self):
        cands = {c.tie_id: c for c in search_transfers(self.net, self.status, self.fault, self.rules)}
        c2 = cands["T2"]
        sim = solve(self.net, c2.target_status)
        gate = gate_g2_ampacity(self.net, sim, self.rules)
        self.assertEqual(gate["verdict"], "violation")
        self.assertIn("T2", gate["reasons"][0]["detail"])

    def test_good_tie_passes_ampacity(self):
        cands = {c.tie_id: c for c in search_transfers(self.net, self.status, self.fault, self.rules)}
        c1 = cands["T1"]
        sim = solve(self.net, c1.target_status)
        self.assertTrue(sim["converged"])
        self.assertEqual(gate_g2_ampacity(self.net, sim, self.rules)["verdict"], "pass")

    def test_aggregate_conditional_when_protection_missing(self):
        cands = {c.tie_id: c for c in search_transfers(self.net, self.status, self.fault, self.rules)}
        sim = solve(self.net, cands["T1"].target_status)
        from rs_agent.checks import gate_g2_powerflow, gate_g3_protection, gate_g4_operation

        gates = [
            gate_g2_powerflow(sim, self.rules),
            gate_g2_ampacity(self.net, sim, self.rules),
            gate_g3_protection(self.net, self.rules),
            gate_g4_operation(self.net, self.status, cands["T1"].target_status),
        ]
        conclusion, _ = aggregate(gates)
        self.assertEqual(conclusion, "conditional")


if __name__ == "__main__":
    unittest.main()
