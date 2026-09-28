#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx",
# ]
# ///
"""
Hackattic Challenge: The one with Redis

Problem:
    Fetch a Redis snapshot (.rdb) from Hackattic and extract:
    1. db_count: Number of non-empty databases initialized.
    2. emoji_key_value: Value of the single emoji key.
    3. expiry_millis: Timestamp in milliseconds of the key with expiry.
    4. <check_type_of>: The Redis user-level type of the requested key
       (e.g., 'string', 'list', 'set', 'zset', 'hash', 'stream').

Minimal Solution Logic:
    Instead of building a full RDB parser and decompressor, we extract the
    four required fields directly from the binary wire format:

    1. Databases:
       Each database is selected by opcode 0xFE followed by the database index
       and 0xFB (resize db): pattern b'\\xfe([\\x00-\\x1f])\\xfb'.
       Counting unique matched indices gives db_count.

    2. Expiry Timestamp:
       Key expiry is stored as opcode 0xFC followed by an 8-byte little-endian
       uint64 millisecond timestamp (or 0xFD for 4-byte seconds * 1000).

    3. Emoji Key Value:
       UTF-8 emojis start with bytes b'\\xf0\\x9f'. The corresponding value is
       the 128-character hexadecimal string immediately following the emoji key.

    4. Key Type:
       Every key-value entry in RDB is serialized as:
           [type_byte: 1 byte] [len(key): 1 byte] [key_bytes: N bytes]
       The byte immediately preceding (len(key) + key_bytes) is the type opcode.
       We map this byte to the Redis user type (string, list, set, zset, hash).
"""

import argparse
import base64
import os
import re
import sys
from pathlib import Path
from typing import Any

import httpx

CHALLENGE = "the_redis_one"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"

# Maps internal RDB type opcodes to user-facing Redis types
TYPE_MAP = {
    0: "string",
    1: "list",
    2: "set",
    3: "zset",
    4: "hash",
    5: "zset",
    9: "hash",  # zipmap
    10: "list",  # ziplist
    11: "set",  # intset
    12: "zset",  # ziplist
    13: "hash",  # ziplist
    14: "list",  # quicklist
    15: "stream",
    16: "hash",  # listpack
    17: "zset",  # listpack
    18: "list",  # quicklist 2
    19: "stream",
    20: "set",  # listpack
    21: "stream",
}


def get_token() -> str:
    """Resolve Hackattic API token from environment or repo root .env."""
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


def parse_rdb(data: bytes, check_key: str) -> dict[str, Any]:
    """Directly extract challenge fields from RDB binary data."""
    db_start = data.find(b"\xfe")

    # 1. Databases: find all \xfe<db>\xfb selectors after db_start
    dbs = {
        m.group(1)[0] for m in re.finditer(rb"\xfe([\x00-\x1f])\xfb", data[db_start:])
    }

    # 2. Expiry millis: find 0xFC (8-byte ms) or 0xFD (4-byte sec * 1000)
    fc_idx = data.find(b"\xfc", db_start)
    if fc_idx != -1:
        expiry_millis = int.from_bytes(data[fc_idx + 1 : fc_idx + 9], "little")
    else:
        fd_idx = data.find(b"\xfd", db_start)
        expiry_millis = (
            int.from_bytes(data[fd_idx + 1 : fd_idx + 5], "little") * 1000
            if fd_idx != -1
            else None
        )

    # 3. Emoji key value: 128-char hex string following UTF-8 emoji (\xf0\x9f...)
    match = re.search(rb"\xf0\x9f[^\x00-\x1f]{2}.*?([a-f0-9]{128})", data)
    emoji_value = match.group(1).decode("ascii") if match else None

    # 4. Key type: type byte immediately precedes [len(key)][key]
    target = bytes([len(check_key)]) + check_key.encode("ascii")
    idx = data.find(target, db_start)
    key_type = TYPE_MAP.get(data[idx - 1]) if idx > 0 else None

    return {
        "db_count": len(dbs),
        "emoji_key_value": emoji_value,
        "expiry_millis": expiry_millis,
        check_key: key_type,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=f"Solve Hackattic '{CHALLENGE}'")
    parser.add_argument(
        "--playground", action="store_true", help="Submit in playground mode"
    )
    args = parser.parse_args()

    token = get_token()
    problem_url = f"{BASE_URL}/problem?access_token={token}"
    solve_url = f"{BASE_URL}/solve?access_token={token}"
    if args.playground:
        solve_url += "&playground=1"

    with httpx.Client(timeout=30.0) as client:
        for attempt in range(5):
            problem_res = client.get(problem_url)
            problem_res.raise_for_status()
            problem_data = problem_res.json()

            check_key = problem_data["requirements"]["check_type_of"]
            rdb_bytes = base64.b64decode(problem_data["rdb"])

            solution = parse_rdb(rdb_bytes, check_key)
            print(f"Attempt {attempt}: {solution}")

            # Re-fetch if generator dumped an expired key omission
            if any(v is None for v in solution.values()):
                print("Missing field in dump, fetching fresh snapshot...")
                continue

            solve_res = client.post(solve_url, json=solution)
            print("Status:", solve_res.status_code)
            print("Response:", solve_res.text)
            break


if __name__ == "__main__":
    main()
