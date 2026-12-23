"""Verify three-tier VPC security group graph prevents public database exposure."""

from __future__ import annotations

import ipaddress
import re
from pathlib import Path
from typing import Dict, List


def verify_subnets_non_overlapping(cidrs: List[str]) -> List[str]:
    nets = [ipaddress.ip_network(c) for c in cidrs]
    issues: List[str] = []
    for i in range(len(nets)):
        for j in range(i + 1, len(nets)):
            if nets[i].overlaps(nets[j]):
                issues.append(f"Overlapping subnets: {nets[i]} and {nets[j]}")
    return issues


def audit_vpc_tf(tf_path: Path) -> Dict[str, object]:
    text = tf_path.read_text(encoding="utf-8")
    issues: List[str] = []

    subnet_cidrs = re.findall(r'resource\s+"aws_subnet"[^}]*cidr_block\s*=\s*"([^"]+)"', text, flags=re.S)
    issues.extend(verify_subnets_non_overlapping(subnet_cidrs))

    db_block = re.search(r'resource\s+"aws_security_group"\s+"db"\s*\{(.*?)\n\}', text, flags=re.S)
    if not db_block:
        issues.append("Missing db security group")
    else:
        body = db_block.group(1)
        if "0.0.0.0/0" in body or "::/0" in body:
            issues.append("Database security group exposes CIDR to the public internet")
        if "aws_security_group.app.id" not in body:
            issues.append("Database security group does not restrict ingress to app SG")

    alb_block = re.search(r'resource\s+"aws_security_group"\s+"alb"\s*\{(.*?)\n\}', text, flags=re.S)
    if alb_block and re.search(r"from_port\s*=\s*22\b", alb_block.group(1)):
        issues.append("ALB security group must not expose SSH port 22")

    return {"subnet_count": len(subnet_cidrs), "issues": issues, "passed": len(issues) == 0}
