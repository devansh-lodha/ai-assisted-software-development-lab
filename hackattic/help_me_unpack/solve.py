#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx",
# ]
# ///

import argparse
import base64
import os
import struct
import sys
from pathlib import Path
from typing import Any

import httpx

CHALLENGE = "help_me_unpack"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"


def get_token() -> str:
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


def unpack_bytes(raw_bytes: bytes) -> dict[str, Any]:
    # Layout on 32-bit architecture:
    # 0..4:   signed 32-bit int (little-endian)
    # 4..8:   unsigned 32-bit int (little-endian)
    # 8..10:  signed 16-bit short (little-endian)
    # 10..12: 2 bytes alignment padding
    # 12..16: 32-bit float (little-endian)
    # 16..24: 64-bit double (little-endian)
    # 24..32: 64-bit double (big-endian)
    return {
        "int": struct.unpack_from("<i", raw_bytes, 0)[0],
        "uint": struct.unpack_from("<I", raw_bytes, 4)[0],
        "short": struct.unpack_from("<h", raw_bytes, 8)[0],
        "float": struct.unpack_from("<f", raw_bytes, 12)[0],
        "double": struct.unpack_from("<d", raw_bytes, 16)[0],
        "big_endian_double": struct.unpack_from(">d", raw_bytes, 24)[0],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description=f"Solve Hackattic '{CHALLENGE}' challenge"
    )
    parser.add_argument(
        "--playground",
        action="store_true",
        help="Submit in playground mode",
    )
    args = parser.parse_args()

    token = get_token()
    problem_url = f"{BASE_URL}/problem?access_token={token}"
    solve_url = f"{BASE_URL}/solve?access_token={token}"
    if args.playground:
        solve_url += "&playground=1"

    with httpx.Client(timeout=30.0) as client:
        problem_res = client.get(problem_url)
        problem_res.raise_for_status()
        problem_data = problem_res.json()

        raw_bytes = base64.b64decode(problem_data["bytes"])
        solution = unpack_bytes(raw_bytes)

        solve_res = client.post(solve_url, json=solution)
        print("Status:", solve_res.status_code)
        print("Response:", solve_res.text)


if __name__ == "__main__":
    main()
