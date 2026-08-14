# Responsible AI Log — NetSage AI

This log records every case where the AI's diagnosis was edited or rejected by human review, why, and what the corrected answer was. Out of 30 cases: **25 Accepted, 0 Edited, 5 Rejected.**

## C002 — VLAN (Rejected)
- **AI said:** Likely a missing default route on the upstream router. (confidence: low)
- **Actual fault:** Ports placed in different VLANs (30 vs 31) despite being on the same intended subnet.
- **Why corrected:** AI root cause did not match the actual fault category; a human re-diagnosed the case using the rule-checker findings and show output.

## C005 — Gateway (Rejected)
- **AI said:** Likely a DNS server that is unreachable. (confidence: medium)
- **Actual fault:** Default gateway typo (.254) instead of the router's real interface address (.1).
- **Why corrected:** AI root cause did not match the actual fault category; a human re-diagnosed the case using the rule-checker findings and show output.

## C012 — DHCP (Rejected)
- **AI said:** Likely a duplicate IP address on the segment. (confidence: low)
- **Actual fault:** DHCP pool is missing the dns-server option, so clients have no resolver configured.
- **Why corrected:** AI root cause did not match the actual fault category; a human re-diagnosed the case using the rule-checker findings and show output.

## C018 — Routing (Rejected)
- **AI said:** Likely an ACL silently blocking the traffic. (confidence: low)
- **Actual fault:** OSPF area mismatch between the two routers on the same link (area 0 vs area 1).
- **Why corrected:** AI root cause did not match the actual fault category; a human re-diagnosed the case using the rule-checker findings and show output.

## C024 — NAT (Rejected)
- **AI said:** Likely an ACL silently blocking the traffic. (confidence: medium)
- **Actual fault:** NAT/PAT is not configured at all on the edge router, so internal private addresses are never translated to the public IP.
- **Why corrected:** AI root cause did not match the actual fault category; a human re-diagnosed the case using the rule-checker findings and show output.

