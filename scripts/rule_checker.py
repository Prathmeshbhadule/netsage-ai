"""
rule_checker.py
Deterministic (non-AI) validation pass over cases.csv.

This is the "safety net" required by the problem statement: before or
after the AI gives a diagnosis, these rule-based checks independently
flag common config mistakes so we're never relying on the AI alone.

Checks implemented:
  - duplicate IP on a segment
  - wrong / inconsistent subnet mask (looking for non-/24, non-standard masks
    where the case data marks the segment as intended to be /24)
  - gateway mismatch (configured gateway != correct gateway)
  - interface administratively down
  - VLAN mismatch (port's configured VLAN != expected VLAN)
  - missing route (destination not in the route table)

Usage:
    python3 rule_checker.py            # runs against ../cases.csv
    python3 rule_checker.py --out ../data/rule_checker_findings.csv
"""
import argparse
import csv
import os
import json

STANDARD_MASKS = {"255.255.255.0", "n/a"}


def check_case(row):
    findings = []

    # duplicate IP
    if row.get("duplicate_ip_on_segment", "").strip().lower() == "yes":
        findings.append({
            "check": "duplicate_ip",
            "detail": f"Duplicate IP detected on segment for {row['pc_ip']}.",
        })

    # subnet mask
    mask = row.get("pc_mask", "").strip()
    if mask and mask not in STANDARD_MASKS and mask != "0.0.0.0":
        findings.append({
            "check": "subnet_mask_mismatch",
            "detail": f"Non-standard mask {mask} found (expected 255.255.255.0 for this lab).",
        })

    # gateway mismatch
    configured_gw = row.get("pc_gateway_configured", "").strip()
    correct_gw = row.get("correct_gateway", "").strip()
    if configured_gw and correct_gw and configured_gw not in ("n/a", correct_gw):
        findings.append({
            "check": "gateway_mismatch",
            "detail": f"Configured gateway {configured_gw} does not match expected gateway {correct_gw}.",
        })
    if configured_gw in ("0.0.0.0",):
        findings.append({
            "check": "gateway_missing",
            "detail": "No default gateway / IP configured on the client (likely failed DHCP or missing static config).",
        })

    # interface down
    if row.get("interface_status", "").strip().lower() == "down":
        findings.append({
            "check": "interface_down",
            "detail": "Relevant interface is administratively/operationally down.",
        })

    # VLAN mismatch
    vconf = row.get("port_vlan_configured", "").strip()
    vexp = row.get("port_vlan_expected", "").strip()
    if vconf not in ("n/a", "") and vexp not in ("n/a", "") and vconf != vexp:
        findings.append({
            "check": "vlan_mismatch",
            "detail": f"Port VLAN is {vconf} but should be {vexp}.",
        })

    # missing route
    if row.get("route_table_has_dest", "").strip().lower() == "no":
        findings.append({
            "check": "missing_route",
            "detail": "Destination network is absent from the routing table.",
        })

    # DNS
    if row.get("dns_server_reachable", "").strip().lower() == "no":
        findings.append({
            "check": "dns_unreachable",
            "detail": "Configured DNS server is unreachable or missing.",
        })

    # DHCP pool
    if row.get("dhcp_pool_configured", "").strip().lower() == "no" and row.get("pc_ip") in ("0.0.0.0", "169.254.12.4"):
        findings.append({
            "check": "dhcp_pool_missing",
            "detail": "No DHCP pool configured for this subnet.",
        })

    # ACL blocking
    if row.get("acl_blocks_traffic", "").strip().lower() == "yes":
        findings.append({
            "check": "acl_blocking",
            "detail": "An ACL is actively blocking traffic relevant to this symptom.",
        })

    # NAT
    if row.get("nat_configured", "").strip().lower() in ("no", "partial"):
        findings.append({
            "check": "nat_incomplete",
            "detail": f"NAT configuration is {row.get('nat_configured')} for this segment.",
        })

    return findings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", default=os.path.join(os.path.dirname(__file__), "..", "cases.csv"))
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "data", "rule_checker_findings.csv"))
    args = parser.parse_args()

    results = []
    with open(args.cases, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            findings = check_case(row)
            results.append({
                "case_id": row["case_id"],
                "category": row["category"],
                "expected_fault": row["expected_fault"],
                "num_findings": len(findings),
                "findings": json.dumps(findings),
            })

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["case_id", "category", "expected_fault", "num_findings", "findings"])
        writer.writeheader()
        writer.writerows(results)

    flagged = sum(1 for r in results if r["num_findings"] > 0)
    print(f"Checked {len(results)} cases. {flagged} had at least one deterministic finding.")
    print(f"Findings written to {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
