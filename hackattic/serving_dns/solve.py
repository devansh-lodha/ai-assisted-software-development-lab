#!/usr/bin/env python3
"""
Hackattic Challenge: Serving DNS

Problem:
    Run an authoritative DNS server on port 5301 at 204.168.202.138.
    Fetch the problem set containing required DNS records, serve them,
    and submit the server IP and port within 60 seconds.

DNS Server Mechanics:
    1. Bind: Start a UDP DNS server listening on 0.0.0.0:5301 before fetching.
    2. Dynamic Zone: Update zone records in memory upon receiving problem payload.
    3. Normalization: Query names are case-insensitive and normalized with trailing dots.
    4. Record Types: Supports A, AAAA, TXT, RP, CNAME, and MX.
    5. Wildcard Matching: Matches *.domain records when specific subdomain is absent.
    6. NXDOMAIN: Returns RCODE 3 (Name Error) when query name is not present.
"""

import argparse
import json
import os
import sys
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

from dnslib import AAAA, QTYPE, RCODE, RR, TXT, A
from dnslib.server import BaseResolver, DNSServer

CHALLENGE = "serving_dns"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"
SERVER_IP = "204.168.202.138"
SERVER_PORT = 5301


def get_token() -> str:
    """Resolve Hackattic API token from environment or parent directory .env."""
    token = os.environ.get("HACKATTIC_TOKEN")
    if token:
        return token

    for parent in Path(__file__).resolve().parents:
        env_path = parent / ".env"
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if line.startswith("HACKATTIC_TOKEN="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")

    print(
        "Error: HACKATTIC_TOKEN not found in environment or .env file",
        file=sys.stderr,
    )
    sys.exit(1)


class DynamicZoneResolver(BaseResolver):
    """Authoritative DNS resolver supporting dynamic records, wildcards, and NXDOMAIN."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.records: list[dict[str, Any]] = []

    def update_records(self, records: list[dict[str, Any]]) -> None:
        with self.lock:
            self.records = records
            print(f"[DNS] Loaded {len(records)} zone records:")
            for r in records:
                print(f"  {r.get('type'):<6} {r.get('name'):<30} {r.get('data')}")

    def resolve(self, request: Any, handler: Any) -> Any:
        reply = request.reply()
        qname = str(request.q.qname).lower().rstrip(".")
        qtype = QTYPE[request.q.qtype]

        with self.lock:
            matched_rrs = []
            name_exists = False

            # 1. Exact match search
            for r in self.records:
                r_name = r["name"].lower().rstrip(".")
                if r_name == qname:
                    name_exists = True
                    if r["type"] == qtype:
                        matched_rrs.append((r, request.q.qname))

            # 2. Wildcard match if no exact match
            if not name_exists:
                parts = qname.split(".")
                if len(parts) > 1:
                    wildcard = "*." + ".".join(parts[1:])
                    for r in self.records:
                        if r["name"].lower().rstrip(".") == wildcard:
                            name_exists = True
                            if r["type"] == qtype:
                                matched_rrs.append((r, request.q.qname))

        # 3. If domain is not found in zone, return NXDOMAIN (RCODE 3)
        if not name_exists:
            reply.header.rcode = RCODE.NXDOMAIN
            return reply

        # 4. Construct DNS resource records
        for r, owner_name in matched_rrs:
            rtype = r["type"]
            data = r["data"]
            try:
                if rtype == "A":
                    rr = RR(owner_name, QTYPE.A, rdata=A(data), ttl=60)
                elif rtype == "AAAA":
                    rr = RR(owner_name, QTYPE.AAAA, rdata=AAAA(data), ttl=60)
                elif rtype == "TXT":
                    rr = RR(owner_name, QTYPE.TXT, rdata=TXT(data), ttl=60)
                elif rtype == "RP":
                    # RFC 1183 Responsible Person: mbox-dname txt-dname
                    rr = RR.fromZone(f"{owner_name} 60 IN RP {data}. .")[0]
                else:
                    rr = RR.fromZone(f"{owner_name} 60 IN {rtype} {data}")[0]
                reply.add_answer(rr)
            except (KeyError, ValueError, IndexError) as e:
                print(
                    f"[DNS Error] Failed to construct RR for {r}: {e}", file=sys.stderr
                )

        return reply


def main() -> None:
    parser = argparse.ArgumentParser(description=f"Solve Hackattic '{CHALLENGE}'")
    parser.add_argument(
        "--playground", action="store_true", help="Submit in playground mode"
    )
    parser.add_argument(
        "--port", type=int, default=SERVER_PORT, help="Port to bind nameserver"
    )
    parser.add_argument("--ip", default=SERVER_IP, help="Public IP of the nameserver")
    args = parser.parse_args()

    token = get_token()
    problem_url = f"{BASE_URL}/problem?access_token={token}"
    solve_url = f"{BASE_URL}/solve?access_token={token}"
    if args.playground:
        solve_url += "&playground=1"

    # 1. Listen: Start DNS server on 0.0.0.0:<port>
    resolver = DynamicZoneResolver()
    dns_server = DNSServer(resolver, port=args.port, address="0.0.0.0")
    dns_server.start_thread()
    print(f"[DNS] Listening on 0.0.0.0:{args.port} (UDP)")

    try:
        # 2. Fetch: Request challenge problem set
        print("[HTTP] Fetching problem set from Hackattic...")
        req = urllib.request.Request(
            problem_url, headers={"User-Agent": "hackattic-solver"}
        )
        with urllib.request.urlopen(req, timeout=30.0) as resp:
            problem_data = json.loads(resp.read().decode())

        # 3. Load: Update zone records in memory
        records = problem_data.get("records", [])
        resolver.update_records(records)

        # 4. Submit: Send server IP and port to Hackattic
        solution = {"dns_ip": args.ip, "dns_port": args.port}
        print(f"[HTTP] Submitting solution: {solution}")
        post_data = json.dumps(solution).encode()
        post_req = urllib.request.Request(
            solve_url,
            data=post_data,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "hackattic-solver",
            },
        )
        with urllib.request.urlopen(post_req, timeout=30.0) as solve_resp:
            result_body = solve_resp.read().decode()
            print(f"[HTTP] Status: {solve_resp.status}")
            print(f"[HTTP] Response: {result_body}")

        print("[DNS] Keeping server alive for 15 seconds to finish verification...")
        time.sleep(15)

    finally:
        dns_server.stop()
        print("[DNS] Server stopped.")


if __name__ == "__main__":
    main()
