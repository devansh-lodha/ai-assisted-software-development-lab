#!/usr/bin/env python3
"""
Hackattic Serving DNS: Track A Conformance Test Harness

Evaluates a target nameserver (address, port) against a record set.
Reports failures only, as required by Class 11 specifications:
1. Answers from a different machine.
2. Answers with and without a trailing dot.
3. Answers the specific type asked, not other types held for that name.
4. Returns NXDOMAIN (RCODE 3) for a name it lacks, rather than silence/timeout.
5. Still answers on the tenth consecutive query.
6. Serves a wildcard match if the zone contains one.
"""

import argparse
import json
import sys
from typing import Any

import dnslib
from dnslib import QTYPE, RCODE, DNSRecord

DEFAULT_SAMPLE_RECORDS = [
    {"name": "test-zone.cz", "type": "A", "data": "1.2.3.4"},
    {"name": "test-zone.cz", "type": "TXT", "data": "sample text"},
    {"name": "test-zone.cz", "type": "AAAA", "data": "2001:db8::1"},
    {"name": "*.test-zone.cz", "type": "TXT", "data": "wildcard payload"},
]


class ConformanceTester:
    def __init__(self, host: str, port: int, records: list[dict[str, Any]]) -> None:
        self.host = host
        self.port = port
        self.records = records
        self.failures: list[str] = []

    def send_query(
        self, qname: str, qtype: str, timeout: float = 2.0
    ) -> DNSRecord | None:
        """Send UDP query and return parsed DNSRecord reply or None on timeout."""
        q = DNSRecord.question(qname, qtype)
        try:
            raw_reply = q.send(self.host, self.port, tcp=False, timeout=timeout)
            return DNSRecord.parse(raw_reply)
        except (OSError, ValueError, dnslib.DNSError):
            return None

    def check_remote_answer(self) -> None:
        """Check 1: Answers basic query."""
        r0 = self.records[0]
        reply = self.send_query(r0["name"], r0["type"])
        if not reply:
            self.failures.append(
                f"Check 1 Failed: Server at {self.host}:{self.port} did not answer query"
            )
        elif not reply.rr:
            self.failures.append(
                f"Check 1 Failed: Server answered but returned empty RR section for {r0['name']}"
            )

    def check_trailing_dot(self) -> None:
        """Check 2: Answers with and without trailing dot identically."""
        r0 = self.records[0]
        name = r0["name"].rstrip(".")
        reply_no_dot = self.send_query(name, r0["type"])
        reply_with_dot = self.send_query(name + ".", r0["type"])

        if not reply_no_dot or not reply_with_dot:
            self.failures.append(
                "Check 2 Failed: Server timed out on dot or non-dot query"
            )
            return

        answers_no_dot = [str(rr.rdata) for rr in reply_no_dot.rr]
        answers_with_dot = [str(rr.rdata) for rr in reply_with_dot.rr]
        if answers_no_dot != answers_with_dot:
            self.failures.append(
                f"Check 2 Failed: Trailing dot mismatch (no dot: {answers_no_dot}, with dot: {answers_with_dot})"
            )

    def check_type_filtering(self) -> None:
        """Check 3: Answers only the type asked."""
        # Find a name holding multiple types
        names = [r["name"].lower().rstrip(".") for r in self.records]
        multi_name = next((n for n in names if names.count(n) > 1), None)
        if not multi_name:
            return

        reply = self.send_query(multi_name, "A")
        if not reply:
            self.failures.append(
                f"Check 3 Failed: Timed out querying A record for {multi_name}"
            )
            return

        for rr in reply.rr:
            if QTYPE[rr.rtype] != "A":
                self.failures.append(
                    f"Check 3 Failed: Queried type A but server returned type {QTYPE[rr.rtype]} in answer section"
                )

    def check_nxdomain_enforcement(self) -> None:
        """Check 4: Returns NXDOMAIN (RCODE 3) for missing name, not silence."""
        bogus_name = "definitely-does-not-exist-xyz987123.org"
        reply = self.send_query(bogus_name, "A")
        if not reply:
            self.failures.append(
                "Check 4 Failed: Server remained silent on missing name instead of returning NXDOMAIN"
            )
        elif reply.header.rcode != RCODE.NXDOMAIN:
            self.failures.append(
                f"Check 4 Failed: Expected RCODE NXDOMAIN (3), got {RCODE.get(reply.header.rcode)} ({reply.header.rcode})"
            )

    def check_query_stability(self) -> None:
        """Check 5: Still answers on the tenth query."""
        r0 = self.records[0]
        for i in range(1, 11):
            reply = self.send_query(r0["name"], r0["type"])
            if not reply:
                self.failures.append(
                    f"Check 5 Failed: Server dropped packet or stopped answering on query #{i}"
                )
                return

    def check_wildcard_serving(self) -> None:
        """Check 6: Serves wildcard if present in record set."""
        wildcards = [r for r in self.records if r["name"].startswith("*.")]
        if not wildcards:
            return

        w = wildcards[0]
        base_domain = w["name"][2:].rstrip(".")
        test_subdomain = f"probe-sub-{w['type'].lower()}.{base_domain}"

        reply = self.send_query(test_subdomain, w["type"])
        if not reply:
            self.failures.append(
                f"Check 6 Failed: Timed out querying wildcard subdomain {test_subdomain}"
            )
        elif not reply.rr:
            self.failures.append(
                f"Check 6 Failed: Server returned no answers for wildcard query {test_subdomain}"
            )

    def run_all(self) -> list[str]:
        self.check_remote_answer()
        self.check_trailing_dot()
        self.check_type_filtering()
        self.check_nxdomain_enforcement()
        self.check_query_stability()
        self.check_wildcard_serving()
        return self.failures


def main() -> None:
    parser = argparse.ArgumentParser(description="Track A DNS Conformance Tester")
    parser.add_argument(
        "--host", default="204.168.202.138", help="Target nameserver IP"
    )
    parser.add_argument(
        "--port", type=int, required=True, help="Target nameserver port"
    )
    parser.add_argument(
        "--records", help="JSON string or file path containing expected records"
    )
    args = parser.parse_args()

    records = DEFAULT_SAMPLE_RECORDS
    if args.records:
        if args.records.startswith("[") or args.records.startswith("{"):
            records = json.loads(args.records)
        else:
            with open(args.records) as f:
                records = json.loads(f.read())

    tester = ConformanceTester(args.host, args.port, records)
    failures = tester.run_all()

    # Report failures only
    if failures:
        print(
            f"FAILED ({len(failures)} conformance issues found on {args.host}:{args.port}):"
        )
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print(f"ALL CONFORMANCE CHECKS PASSED on {args.host}:{args.port}")


if __name__ == "__main__":
    main()
