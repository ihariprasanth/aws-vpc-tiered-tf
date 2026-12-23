"""Unit tests for VPC CIDR overlap and security group isolation verifier."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from verify_vpc import audit_vpc_tf, verify_subnets_non_overlapping


class TestVpcVerifier(unittest.TestCase):
    def test_repo_vpc_passes(self) -> None:
        res = audit_vpc_tf(ROOT / "infra" / "main.tf")
        self.assertTrue(res["passed"], msg=str(res["issues"]))
        self.assertEqual(res["subnet_count"], 4)

    def test_detects_overlap(self) -> None:
        issues = verify_subnets_non_overlapping(["10.0.1.0/24", "10.0.1.128/25"])
        self.assertEqual(len(issues), 1)


if __name__ == "__main__":
    unittest.main()
