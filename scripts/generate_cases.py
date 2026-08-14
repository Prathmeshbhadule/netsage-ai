"""
generate_cases.py
Builds cases.csv: 30 Packet-Tracer-style troubleshooting cases across
VLAN, Gateway, DHCP, DNS, Routing, ACL, NAT, and Wireless faults.

Each case has two layers of data:
  1. Narrative fields (symptom, topology_note, show_output, fix_steps...)
     -> what a human/AI reads.
  2. Structured technical fields (pc_ip, pc_mask, vlan_configured...)
     -> what the deterministic Python rule checker parses. These are
     independent of the narrative text on purpose, so rule_checker.py
     is really testing the config, not reading the answer off the page.

Run:  python3 generate_cases.py   -> writes ../cases.csv
"""
import csv
import os

FIELDS = [
    "case_id", "category", "symptom", "topology_note", "show_output",
    "expected_fault", "osi_layer", "concept_tag", "severity",
    # structured / deterministic fields used by rule_checker.py
    "pc_ip", "pc_mask", "pc_gateway_configured", "correct_gateway",
    "duplicate_ip_on_segment", "port_vlan_configured", "port_vlan_expected",
    "interface_status", "route_table_has_dest", "dns_server_reachable",
    "dhcp_pool_configured", "acl_blocks_traffic", "nat_configured",
    "next_command", "fix_steps",
]

cases = []


def add(case):
    case["case_id"] = f"C{len(cases)+1:03d}"
    cases.append(case)


# ---------------------------------------------------------------- VLAN (4)
add(dict(category="VLAN",
    symptom="PC in Sales office gets no IP address at all; link light is on.",
    topology_note="PC connects to Fa0/5 on SW1, which trunks to SW2 then to the router-on-a-stick.",
    show_output="SW1# show interfaces fa0/5 switchport\nAdministrative Mode: static access\nOperational Mode: down\nAccess Mode VLAN: 1 (default)",
    expected_fault="Port assigned to default VLAN 1 instead of VLAN 20 (Sales), so DHCP scope for VLAN 20 never reaches it.",
    osi_layer="Layer 2", concept_tag="vlan-membership", severity="High",
    pc_ip="0.0.0.0", pc_mask="0.0.0.0", pc_gateway_configured="0.0.0.0", correct_gateway="192.168.20.1",
    duplicate_ip_on_segment="no", port_vlan_configured="1", port_vlan_expected="20",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show vlan brief; show interfaces fa0/5 switchport",
    fix_steps="switchport access vlan 20 on Fa0/5; verify with show vlan brief; renew DHCP lease on PC."))

add(dict(category="VLAN",
    symptom="Two PCs on the same switch cannot ping each other even though both show IPs in 192.168.30.0/24.",
    topology_note="PC-A on Fa0/1, PC-B on Fa0/2, same access switch, no router involved.",
    show_output="SW1# show vlan brief\nFa0/1 -> VLAN 30\nFa0/2 -> VLAN 31",
    expected_fault="Ports placed in different VLANs (30 vs 31) despite being on the same intended subnet.",
    osi_layer="Layer 2", concept_tag="vlan-membership", severity="Medium",
    pc_ip="192.168.30.10", pc_mask="255.255.255.0", pc_gateway_configured="192.168.30.1", correct_gateway="192.168.30.1",
    duplicate_ip_on_segment="no", port_vlan_configured="31", port_vlan_expected="30",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show vlan brief; show mac address-table",
    fix_steps="Move Fa0/2 to VLAN 30 with switchport access vlan 30; re-test ping."))

add(dict(category="VLAN",
    symptom="New printer on VLAN 40 is unreachable from every other VLAN, but pingable from PCs on VLAN 40.",
    topology_note="Router-on-a-stick with sub-interfaces for VLAN 10/20/30/40 on Gi0/0.",
    show_output="R1# show ip interface brief\nGi0/0.40 unassigned administratively down",
    expected_fault="VLAN 40 sub-interface exists in the switch trunk but the router sub-interface was never brought up / IP not assigned.",
    osi_layer="Layer 3", concept_tag="router-on-a-stick", severity="High",
    pc_ip="192.168.40.50", pc_mask="255.255.255.0", pc_gateway_configured="192.168.40.1", correct_gateway="192.168.40.1",
    duplicate_ip_on_segment="no", port_vlan_configured="40", port_vlan_expected="40",
    interface_status="down", route_table_has_dest="no", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip interface brief; show running-config interface gi0/0.40",
    fix_steps="Assign ip address 192.168.40.1 255.255.255.0 on Gi0/0.40, no shutdown on Gi0/0, confirm encapsulation dot1Q 40."))

add(dict(category="VLAN",
    symptom="Voice VLAN phone registers but data PC behind it loses network access intermittently.",
    topology_note="Cisco IP phone with PC pass-through on Fa0/8, voice VLAN 50, data VLAN 10.",
    show_output="SW1# show interfaces fa0/8 switchport\nVoice VLAN: 50\nAccess Mode VLAN: none configured",
    expected_fault="Access (data) VLAN not set on the port, so the daisy-chained PC has no consistent VLAN membership.",
    osi_layer="Layer 2", concept_tag="voice-vlan", severity="Medium",
    pc_ip="192.168.10.77", pc_mask="255.255.255.0", pc_gateway_configured="192.168.10.1", correct_gateway="192.168.10.1",
    duplicate_ip_on_segment="no", port_vlan_configured="none", port_vlan_expected="10",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show interfaces fa0/8 switchport",
    fix_steps="switchport access vlan 10 and switchport voice vlan 50 on Fa0/8."))

# -------------------------------------------------------------- Gateway (4)
add(dict(category="Gateway",
    symptom="PC can ping other devices on its own subnet but nothing beyond it.",
    topology_note="PC static IP 10.10.5.20/24 in the Engineering VLAN.",
    show_output="C:\\>ipconfig\nIPv4 Address: 10.10.5.20\nSubnet Mask: 255.255.255.0\nDefault Gateway: 10.10.5.254",
    expected_fault="Default gateway typo (.254) instead of the router's real interface address (.1).",
    osi_layer="Layer 3", concept_tag="default-gateway", severity="High",
    pc_ip="10.10.5.20", pc_mask="255.255.255.0", pc_gateway_configured="10.10.5.254", correct_gateway="10.10.5.1",
    duplicate_ip_on_segment="no", port_vlan_configured="n/a", port_vlan_expected="n/a",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip interface brief on R1; ping 10.10.5.1 from PC",
    fix_steps="Correct PC gateway to 10.10.5.1 (or DHCP option 3 if scope-assigned); re-test."))

add(dict(category="Gateway",
    symptom="Entire VLAN 60 lost internet access after a router config change this morning.",
    topology_note="Router Gi0/1 is the gateway for VLAN 60 (172.16.6.0/24).",
    show_output="R1# show ip interface brief\nGigabitEthernet0/1  172.16.6.1  YES manual administratively down down",
    expected_fault="Gateway interface administratively shut down after the change window.",
    osi_layer="Layer 1/3", concept_tag="interface-down", severity="Critical",
    pc_ip="172.16.6.30", pc_mask="255.255.255.0", pc_gateway_configured="172.16.6.1", correct_gateway="172.16.6.1",
    duplicate_ip_on_segment="no", port_vlan_configured="n/a", port_vlan_expected="n/a",
    interface_status="down", route_table_has_dest="yes", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip interface brief; show interfaces gi0/1",
    fix_steps="no shutdown on Gi0/1; verify line protocol up/up."))

add(dict(category="Gateway",
    symptom="Half the PCs on a subnet reach the internet, half don't, no obvious pattern.",
    topology_note="Static IPs handed out inconsistently across a 50-host lab.",
    show_output="C:\\>ipconfig  (failing PC)\nDefault Gateway: 192.168.8.1\nSubnet Mask: 255.255.255.128",
    expected_fault="Subnet mask too small (/25 instead of /24) puts some hosts in a different broadcast domain than the real gateway.",
    osi_layer="Layer 3", concept_tag="subnet-mask-mismatch", severity="Medium",
    pc_ip="192.168.8.140", pc_mask="255.255.255.128", pc_gateway_configured="192.168.8.1", correct_gateway="192.168.8.1",
    duplicate_ip_on_segment="no", port_vlan_configured="n/a", port_vlan_expected="n/a",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show running-config interface (router); ipconfig /all on failing hosts",
    fix_steps="Standardize mask to 255.255.255.0 on all hosts and the DHCP scope; remove static overrides."))

add(dict(category="Gateway",
    symptom="New laptop can't get past its own subnet; older laptops on the same desk work fine.",
    topology_note="Same switch port profile, same VLAN, DHCP-assigned addressing.",
    show_output="C:\\>ipconfig /all (new laptop)\nDefault Gateway: (none)",
    expected_fault="DHCP-assigned address came from a rogue/backup scope with no default-router option configured.",
    osi_layer="Layer 3", concept_tag="dhcp-option-missing", severity="Medium",
    pc_ip="192.168.15.60", pc_mask="255.255.255.0", pc_gateway_configured="0.0.0.0", correct_gateway="192.168.15.1",
    duplicate_ip_on_segment="no", port_vlan_configured="15", port_vlan_expected="15",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip dhcp binding; show run | section dhcp",
    fix_steps="Add default-router 192.168.15.1 to the DHCP pool; release/renew on the laptop."))

# ---------------------------------------------------------------- DHCP (4)
add(dict(category="DHCP",
    symptom="Brand-new lab PCs never receive an IP address; ipconfig shows APIPA 169.254.x.x.",
    topology_note="DHCP relay (ip helper-address) configured on the VLAN 70 SVI.",
    show_output="R1# show ip dhcp pool\n%No DHCP pools configured",
    expected_fault="No DHCP pool exists for VLAN 70's subnet on the DHCP server/router.",
    osi_layer="Layer 3/7", concept_tag="dhcp-pool-missing", severity="High",
    pc_ip="169.254.12.4", pc_mask="255.255.0.0", pc_gateway_configured="0.0.0.0", correct_gateway="192.168.70.1",
    duplicate_ip_on_segment="no", port_vlan_configured="70", port_vlan_expected="70",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip dhcp pool; show run | section dhcp",
    fix_steps="Create ip dhcp pool VLAN70 with network 192.168.70.0 /24, default-router 192.168.70.1, dns-server; verify ip helper-address on SVI."))

add(dict(category="DHCP",
    symptom="Several PCs on VLAN 80 get IPs, but two report an 'IP address conflict' error.",
    topology_note="Lab has a statically-addressed print server inside the DHCP scope range.",
    show_output="Server# show ip dhcp conflict\nIP address 192.168.80.55  Detection method: Ping",
    expected_fault="Static device address overlaps the DHCP pool range, causing duplicate-IP conflicts.",
    osi_layer="Layer 3", concept_tag="duplicate-ip", severity="Medium",
    pc_ip="192.168.80.55", pc_mask="255.255.255.0", pc_gateway_configured="192.168.80.1", correct_gateway="192.168.80.1",
    duplicate_ip_on_segment="yes", port_vlan_configured="80", port_vlan_expected="80",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip dhcp conflict; show arp",
    fix_steps="Exclude the static range with ip dhcp excluded-address, or re-IP the print server outside the pool."))

add(dict(category="DHCP",
    symptom="Remote VLAN across a router hop gets no DHCP lease; local VLAN on the DHCP router works fine.",
    topology_note="DHCP server lives on R1; clients are on VLAN 90 behind R2, one hop away.",
    show_output="R2# show run interface vlan90\ninterface Vlan90\n ip address 192.168.90.1 255.255.255.0",
    expected_fault="Missing ip helper-address on the remote SVI, so DHCP broadcasts never reach the server across the router hop.",
    osi_layer="Layer 3", concept_tag="dhcp-relay-missing", severity="High",
    pc_ip="0.0.0.0", pc_mask="0.0.0.0", pc_gateway_configured="0.0.0.0", correct_gateway="192.168.90.1",
    duplicate_ip_on_segment="no", port_vlan_configured="90", port_vlan_expected="90",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show run interface vlan90; show ip dhcp binding on R1",
    fix_steps="Add ip helper-address <DHCP-server-IP> under interface Vlan90 on R2."))

add(dict(category="DHCP",
    symptom="PCs get an IP and gateway but no web pages load by name (IP addresses work fine).",
    topology_note="DHCP pool serves VLAN 100.",
    show_output="R1# show run | section dhcp\nip dhcp pool VLAN100\n network 192.168.100.0 255.255.255.0\n default-router 192.168.100.1",
    expected_fault="DHCP pool is missing the dns-server option, so clients have no resolver configured.",
    osi_layer="Layer 7", concept_tag="dhcp-dns-option-missing", severity="Medium",
    pc_ip="192.168.100.44", pc_mask="255.255.255.0", pc_gateway_configured="192.168.100.1", correct_gateway="192.168.100.1",
    duplicate_ip_on_segment="no", port_vlan_configured="100", port_vlan_expected="100",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="no",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show run | section dhcp; nslookup on PC",
    fix_steps="Add dns-server 8.8.8.8 (or internal DNS IP) to the DHCP pool; renew lease."))

# -------------------------------------------------------------- DNS (4)
add(dict(category="DNS",
    symptom="Ping to 8.8.8.8 works but ping to www.cisco.com fails with 'could not find host'.",
    topology_note="Client configured with a single DNS server statically.",
    show_output="C:\\>nslookup www.cisco.com\nDNS request timed out.",
    expected_fault="Configured DNS server address is unreachable / wrong IP, so name resolution fails while routing is fine.",
    osi_layer="Layer 7", concept_tag="dns-unreachable", severity="Medium",
    pc_ip="192.168.25.15", pc_mask="255.255.255.0", pc_gateway_configured="192.168.25.1", correct_gateway="192.168.25.1",
    duplicate_ip_on_segment="no", port_vlan_configured="25", port_vlan_expected="25",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="no",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="ping <dns-server-ip>; nslookup www.cisco.com",
    fix_steps="Correct the DNS server IP on the client/DHCP pool to a reachable resolver; re-test nslookup."))

add(dict(category="DNS",
    symptom="Internal server names resolve fine, but no internet domain names resolve.",
    topology_note="Internal DNS server has no forwarder configured for external lookups.",
    show_output="DNS1# show hosts (server config)\nForwarder: none configured",
    expected_fault="Internal DNS server lacks a forwarder to a public resolver for non-local domains.",
    osi_layer="Layer 7", concept_tag="dns-forwarder-missing", severity="Medium",
    pc_ip="192.168.35.20", pc_mask="255.255.255.0", pc_gateway_configured="192.168.35.1", correct_gateway="192.168.35.1",
    duplicate_ip_on_segment="no", port_vlan_configured="35", port_vlan_expected="35",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="yes",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="nslookup internal-host; nslookup www.cisco.com",
    fix_steps="Configure a forwarder (e.g., 8.8.8.8) on the internal DNS server for non-authoritative queries."))

add(dict(category="DNS",
    symptom="Browsing works from wired PCs, but wireless clients on the same building get 'server not found'.",
    topology_note="Wireless VLAN uses a separate DHCP pool from the wired VLAN.",
    show_output="R1# show run | section dhcp\nip dhcp pool WIFI\n network 192.168.45.0 255.255.255.0\n default-router 192.168.45.1",
    expected_fault="Wireless DHCP pool is missing the dns-server line that the wired pool has, so only wireless clients lack resolution.",
    osi_layer="Layer 7", concept_tag="dhcp-dns-option-missing", severity="Medium",
    pc_ip="192.168.45.90", pc_mask="255.255.255.0", pc_gateway_configured="192.168.45.1", correct_gateway="192.168.45.1",
    duplicate_ip_on_segment="no", port_vlan_configured="45", port_vlan_expected="45",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="no",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show run | section dhcp; compare wired vs wifi pools",
    fix_steps="Add dns-server option to the WIFI DHCP pool to match the wired pool."))

add(dict(category="DNS",
    symptom="One specific site never loads for anyone, all other sites are fine.",
    topology_note="Firewall/ACL sits between the LAN and the internet edge router.",
    show_output="R1# show access-lists 110\n10 deny tcp any host 93.184.216.34 eq 443\n20 permit ip any any",
    expected_fault="An ACL entry explicitly blocks HTTPS to that one destination IP, unrelated to DNS itself (DNS resolves fine, TCP is filtered).",
    osi_layer="Layer 4", concept_tag="acl-blocking", severity="Low",
    pc_ip="192.168.55.10", pc_mask="255.255.255.0", pc_gateway_configured="192.168.55.1", correct_gateway="192.168.55.1",
    duplicate_ip_on_segment="no", port_vlan_configured="55", port_vlan_expected="55",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="yes",
    dhcp_pool_configured="no", acl_blocks_traffic="yes", nat_configured="n/a",
    next_command="show access-lists 110; nslookup <site>",
    fix_steps="Remove or scope the deny line in ACL 110 once the block is confirmed unintended."))

# ----------------------------------------------------------- Routing (4)
add(dict(category="Routing",
    symptom="Branch office can reach HQ servers but HQ users cannot reach branch servers.",
    topology_note="Static routes configured only on the branch router, none on HQ router for the branch subnet.",
    show_output="HQ-R1# show ip route\n(no entry for 10.20.0.0/24)",
    expected_fault="Missing static/return route on HQ router for the branch subnet — a one-way routing gap.",
    osi_layer="Layer 3", concept_tag="missing-static-route", severity="High",
    pc_ip="10.20.0.15", pc_mask="255.255.255.0", pc_gateway_configured="10.20.0.1", correct_gateway="10.20.0.1",
    duplicate_ip_on_segment="no", port_vlan_configured="n/a", port_vlan_expected="n/a",
    interface_status="up", route_table_has_dest="no", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip route on HQ-R1; traceroute from HQ to branch",
    fix_steps="Add ip route 10.20.0.0 255.255.255.0 <next-hop> on HQ-R1 (or enable the routing protocol on that link)."))

add(dict(category="Routing",
    symptom="OSPF neighbors never form between two directly-connected routers.",
    topology_note="Both routers configured for OSPF area 0 on the link.",
    show_output="R1# show ip ospf interface brief\nGi0/0  1  0  10.1.1.1/24  10  DOWN  0/0\nR2 Gi0/0 configured with area 1",
    expected_fault="OSPF area mismatch between the two routers on the same link (area 0 vs area 1).",
    osi_layer="Layer 3", concept_tag="ospf-area-mismatch", severity="High",
    pc_ip="n/a", pc_mask="n/a", pc_gateway_configured="n/a", correct_gateway="n/a",
    duplicate_ip_on_segment="no", port_vlan_configured="n/a", port_vlan_expected="n/a",
    interface_status="up", route_table_has_dest="no", dns_server_reachable="n/a",
    dhcp_pool_configured="n/a", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip ospf interface brief; show ip ospf neighbor",
    fix_steps="Correct the network statement/area on R2 so both sides advertise area 0 for that link."))

add(dict(category="Routing",
    symptom="Traffic to a remote subnet takes an unexpectedly slow path through a backup link.",
    topology_note="Two static routes exist to the same destination with different administrative distances.",
    show_output="R1# show ip route 172.20.0.0\nGateway of last resort via backup link, AD 1 (floating route active)",
    expected_fault="Primary route's administrative distance is higher than the intended backup route, so the backup is always preferred.",
    osi_layer="Layer 3", concept_tag="ad-misconfiguration", severity="Medium",
    pc_ip="n/a", pc_mask="n/a", pc_gateway_configured="n/a", correct_gateway="n/a",
    duplicate_ip_on_segment="no", port_vlan_configured="n/a", port_vlan_expected="n/a",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="n/a",
    dhcp_pool_configured="n/a", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip route 172.20.0.0; show run | include ip route",
    fix_steps="Set the backup static route's AD higher (e.g., 200) than the primary link's AD so it only activates on failover."))

add(dict(category="Routing",
    symptom="Newly added subnet is reachable from directly-connected routers but not from two hops away.",
    topology_note="EIGRP running across three routers; new subnet was added on R3.",
    show_output="R3# show ip protocols\nRouting for Networks:\n  10.1.1.0/24 (missing 10.30.0.0/24)",
    expected_fault="New subnet was never added to the EIGRP network statement on R3, so it isn't advertised beyond directly-connected routers.",
    osi_layer="Layer 3", concept_tag="missing-network-statement", severity="High",
    pc_ip="10.30.0.20", pc_mask="255.255.255.0", pc_gateway_configured="10.30.0.1", correct_gateway="10.30.0.1",
    duplicate_ip_on_segment="no", port_vlan_configured="n/a", port_vlan_expected="n/a",
    interface_status="up", route_table_has_dest="no", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip protocols; show ip route eigrp",
    fix_steps="Add network 10.30.0.0 0.0.0.255 area/AS statement under EIGRP config on R3."))

# ---------------------------------------------------------------- ACL (3)
add(dict(category="ACL",
    symptom="Server admins can SSH to the server, but the helpdesk VLAN suddenly cannot, right after an ACL update.",
    topology_note="Extended ACL applied inbound on the server's gateway interface.",
    show_output="R1# show access-lists 101\n10 permit tcp 192.168.60.0 0.0.0.255 host 192.168.90.10 eq 22\n20 deny ip any any",
    expected_fault="ACL only permits SSH from the admin subnet (192.168.60.0/24); the helpdesk subnet isn't in any permit line and hits the implicit/explicit deny.",
    osi_layer="Layer 4", concept_tag="acl-scope-too-narrow", severity="Medium",
    pc_ip="192.168.65.12", pc_mask="255.255.255.0", pc_gateway_configured="192.168.65.1", correct_gateway="192.168.65.1",
    duplicate_ip_on_segment="no", port_vlan_configured="65", port_vlan_expected="65",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="yes", nat_configured="n/a",
    next_command="show access-lists 101; show ip interface gi0/1 | include access list",
    fix_steps="Add a permit line for 192.168.65.0/24 (helpdesk) before the deny, or restructure the ACL by role."))

add(dict(category="ACL",
    symptom="Guest Wi-Fi users can reach an internal file server they should never see.",
    topology_note="Guest VLAN intended to be isolated from internal VLANs by ACL on the core switch SVI.",
    show_output="Core# show access-lists GUEST_ISOLATE\n(access-list GUEST_ISOLATE not applied to any interface)",
    expected_fault="Guest-isolation ACL exists but was never applied to the guest VLAN's SVI — a security-relevant misconfiguration.",
    osi_layer="Layer 3", concept_tag="acl-not-applied", severity="Critical",
    pc_ip="192.168.99.50", pc_mask="255.255.255.0", pc_gateway_configured="192.168.99.1", correct_gateway="192.168.99.1",
    duplicate_ip_on_segment="no", port_vlan_configured="99", port_vlan_expected="99",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show ip interface vlan99 | include access list; show access-lists GUEST_ISOLATE",
    fix_steps="Apply ip access-group GUEST_ISOLATE in under interface Vlan99; verify guest traffic to internal subnets is now denied."))

add(dict(category="ACL",
    symptom="Remote management via HTTPS to a switch works from the NOC but times out from the new backup NOC subnet.",
    topology_note="Management ACL on the switch's vty/HTTPS access list was written before the backup NOC subnet existed.",
    show_output="SW1# show ip access-lists MGMT\n10 permit tcp host 192.168.1.10 any eq 443\n20 deny ip any any",
    expected_fault="Management ACL only allow-lists the primary NOC host; the new backup NOC subnet was never added.",
    osi_layer="Layer 4", concept_tag="acl-scope-too-narrow", severity="Medium",
    pc_ip="192.168.5.20", pc_mask="255.255.255.0", pc_gateway_configured="192.168.5.1", correct_gateway="192.168.5.1",
    duplicate_ip_on_segment="no", port_vlan_configured="5", port_vlan_expected="5",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="n/a",
    dhcp_pool_configured="no", acl_blocks_traffic="yes", nat_configured="n/a",
    next_command="show ip access-lists MGMT",
    fix_steps="Add permit tcp 192.168.5.0 0.0.0.255 any eq 443 above the deny; re-test HTTPS access."))

# ---------------------------------------------------------------- NAT (3)
add(dict(category="NAT",
    symptom="Internal PCs can ping the ISP-side router interface but no internet websites load.",
    topology_note="Edge router configured for PAT (NAT overload) to the ISP.",
    show_output="R1# show ip nat translations\n(no translations present)\nR1# show run | include ip nat\n(no output)",
    expected_fault="NAT/PAT is not configured at all on the edge router, so internal private addresses are never translated to the public IP.",
    osi_layer="Layer 3", concept_tag="nat-not-configured", severity="Critical",
    pc_ip="192.168.2.25", pc_mask="255.255.255.0", pc_gateway_configured="192.168.2.1", correct_gateway="192.168.2.1",
    duplicate_ip_on_segment="no", port_vlan_configured="2", port_vlan_expected="2",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="yes",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="no",
    next_command="show ip nat translations; show run | include ip nat",
    fix_steps="Configure ip nat inside/outside on the correct interfaces, an inside-source list, and overload; verify translations build."))

add(dict(category="NAT",
    symptom="Internet worked yesterday, today every internal host fails to browse; internal routing is fine.",
    topology_note="Edge router NAT config was present but the inside interface was re-cabled during maintenance.",
    show_output="R1# show ip nat statistics\nInside interfaces: (none)\nOutside interfaces: Gi0/1",
    expected_fault="No interface is marked 'ip nat inside' anymore (likely removed or moved during maintenance), so NAT never triggers.",
    osi_layer="Layer 3", concept_tag="nat-interface-missing", severity="High",
    pc_ip="192.168.3.40", pc_mask="255.255.255.0", pc_gateway_configured="192.168.3.1", correct_gateway="192.168.3.1",
    duplicate_ip_on_segment="no", port_vlan_configured="3", port_vlan_expected="3",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="yes",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="no",
    next_command="show ip nat statistics; show run interface gi0/0",
    fix_steps="Re-apply ip nat inside on the LAN-facing interface (e.g., Gi0/0); confirm ip nat outside remains on Gi0/1."))

add(dict(category="NAT",
    symptom="One department's PCs can't reach the internet while every other department can, same edge router.",
    topology_note="NAT inside-source access-list defines which subnets get translated.",
    show_output="R1# show access-lists 1\n10 permit 192.168.10.0 0.0.0.255\n20 permit 192.168.20.0 0.0.0.255\n(192.168.30.0/24 absent)",
    expected_fault="The affected department's subnet (192.168.30.0/24) is missing from the NAT inside-source ACL, so it's never translated.",
    osi_layer="Layer 3", concept_tag="nat-acl-incomplete", severity="Medium",
    pc_ip="192.168.30.15", pc_mask="255.255.255.0", pc_gateway_configured="192.168.30.1", correct_gateway="192.168.30.1",
    duplicate_ip_on_segment="no", port_vlan_configured="30", port_vlan_expected="30",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="yes",
    dhcp_pool_configured="no", acl_blocks_traffic="no", nat_configured="partial",
    next_command="show access-lists 1; show ip nat translations",
    fix_steps="Add permit 192.168.30.0 0.0.0.255 to ACL 1 used by the NAT overload statement."))

# ------------------------------------------------------------ Wireless (4)
add(dict(category="Wireless",
    symptom="Laptop shows connected to the corporate SSID with full signal but has no network access.",
    topology_note="WLAN mapped to VLAN 110 on the WLC; AP is on a trunk to the access switch.",
    show_output="SW1# show interfaces gi0/1 trunk\nVlans allowed on trunk: 1,10,20,30,100\n(VLAN 110 not listed)",
    expected_fault="VLAN 110 (the WLAN's VLAN) is not permitted on the AP's trunk link, so wireless traffic is dropped at the switch.",
    osi_layer="Layer 2", concept_tag="trunk-vlan-pruned", severity="High",
    pc_ip="192.168.110.5", pc_mask="255.255.255.0", pc_gateway_configured="192.168.110.1", correct_gateway="192.168.110.1",
    duplicate_ip_on_segment="no", port_vlan_configured="pruned", port_vlan_expected="110",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show interfaces gi0/1 trunk; show interfaces gi0/1 switchport",
    fix_steps="switchport trunk allowed vlan add 110 on the AP-facing trunk port."))

add(dict(category="Wireless",
    symptom="Guest Wi-Fi clients can reach the internet but also an internal server they shouldn't see.",
    topology_note="Guest WLAN was supposed to be isolated by the ACL from case C020, revisited from the wireless side.",
    show_output="WLC# show wlan 2\nInterface/Interface Group: management (expected: guest)",
    expected_fault="Guest WLAN is bound to the management interface/VLAN instead of the dedicated guest VLAN, bypassing isolation entirely.",
    osi_layer="Layer 2/3", concept_tag="wlan-interface-mapping", severity="Critical",
    pc_ip="192.168.1.201", pc_mask="255.255.255.0", pc_gateway_configured="192.168.1.1", correct_gateway="192.168.99.1",
    duplicate_ip_on_segment="no", port_vlan_configured="1", port_vlan_expected="99",
    interface_status="up", route_table_has_dest="yes", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show wlan 2; show interface group",
    fix_steps="Rebind the guest WLAN's interface/interface group to VLAN 99 (guest); confirm the GUEST_ISOLATE ACL from C020 is applied there."))

add(dict(category="Wireless",
    symptom="Devices connect to Wi-Fi and get an IP, but disconnect and reconnect every few minutes.",
    topology_note="Two APs with overlapping coverage on the same channel and similar signal strength.",
    show_output="AP1# show channel\nChannel 6, Power 20dBm\nAP2# show channel\nChannel 6, Power 20dBm",
    expected_fault="Co-channel interference: adjacent APs on the same channel causing repeated roaming/disassociation.",
    osi_layer="Layer 1/2", concept_tag="rf-channel-overlap", severity="Medium",
    pc_ip="192.168.110.40", pc_mask="255.255.255.0", pc_gateway_configured="192.168.110.1", correct_gateway="192.168.110.1",
    duplicate_ip_on_segment="no", port_vlan_configured="110", port_vlan_expected="110",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show channel on both APs; site survey",
    fix_steps="Stagger channels (e.g., AP1 on 1, AP2 on 11) or enable RRM/auto channel assignment."))

add(dict(category="Wireless",
    symptom="Only one specific laptop model fails to join the WPA2-Enterprise SSID; others join fine.",
    topology_note="RADIUS/802.1X authentication against a shared secret on the WLC.",
    show_output="WLC# show client detail <mac>\nStatus: 802.1X auth failed, EAP timeout",
    expected_fault="Client-side certificate/profile issue on that laptop model (expired or mismatched cert), not an infrastructure fault.",
    osi_layer="Layer 2", concept_tag="8021x-client-cert", severity="Low",
    pc_ip="0.0.0.0", pc_mask="0.0.0.0", pc_gateway_configured="0.0.0.0", correct_gateway="192.168.110.1",
    duplicate_ip_on_segment="no", port_vlan_configured="110", port_vlan_expected="110",
    interface_status="up", route_table_has_dest="n/a", dns_server_reachable="n/a",
    dhcp_pool_configured="yes", acl_blocks_traffic="no", nat_configured="n/a",
    next_command="show client detail <mac>; check RADIUS auth logs",
    fix_steps="Reissue/renew the client certificate or Wi-Fi profile on the affected laptop; confirm RADIUS accepts retry."))

os.makedirs(os.path.dirname(os.path.dirname(__file__)) + "/out", exist_ok=True)
out_path = os.path.join(os.path.dirname(__file__), "..", "cases.csv")
with open(out_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(cases)

print(f"Wrote {len(cases)} cases to {os.path.abspath(out_path)}")
