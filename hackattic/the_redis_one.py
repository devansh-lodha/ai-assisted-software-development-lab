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

RDB Format Overview & Solution:
    1. Tampered Header:
       The initial 9 bytes are tampered ('mySQL0009' instead of 'REDIS0009').
       We skip the first 9 bytes directly and parse binary opcodes from offset 9.

    2. Opcodes & State Transitions:
       - 0xFA: Auxiliary field (key-value strings to skip).
       - 0xFE: SELECTDB (followed by database index length).
       - 0xFB: RESIZEDB (database hash table size info).
       - 0xFC: EXPIRETIME_MS (8-byte unsigned little-endian integer in milliseconds).
       - 0xFD: EXPIRETIME (4-byte unsigned little-endian integer in seconds * 1000).
       - 0xFF: End of RDB file (followed by 8-byte CRC64 checksum).

    3. Value Types:
       Type bytes map directly to Redis user types (e.g. 0 -> string, 2/11 -> set,
       4/9/13/16 -> hash, 1/10/14/18 -> list, 3/5/12/17 -> zset).

    4. Self-Healing Re-fetch:
       If Hackattic dumps an RDB where the ephemeral key expired before export
       (leaving expiry_millis None), the script automatically fetches a fresh
       problem set before submitting.
"""

import argparse
import base64
import os
import sys
from pathlib import Path
from typing import Any

import httpx

CHALLENGE = "the_redis_one"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"

TYPES = {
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

BLOB_TYPES = (0, 9, 10, 11, 12, 13, 16, 17, 20)


def get_token() -> str:
    """Resolve Hackattic API token from environment or repo root .env."""
    token = os.environ.get("HACKATTIC_TOKEN")
    if token:
        return token

    env_path = Path(__file__).resolve().parent.parent / ".env"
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


def lzf_decompress(comp: bytes, expected: int) -> bytes:
    """Decompress LZF-compressed bytes used in Redis string encoding."""
    out = bytearray()
    i = 0
    while i < len(comp):
        ctrl = comp[i]
        i += 1
        if ctrl < 32:
            out += comp[i : i + ctrl + 1]
            i += ctrl + 1
        else:
            length = ctrl >> 5
            if length == 7:
                length += comp[i]
                i += 1
            ref = len(out) - ((ctrl & 0x1F) << 8) - comp[i] - 1
            i += 1
            for _ in range(length + 2):
                out.append(out[ref])
                ref += 1
    return bytes(out)


def parse_rdb(data: bytes, check_key: str) -> dict[str, Any]:
    """Parse raw RDB binary snapshot and extract challenge fields."""
    pos = 9  # Skip tampered header (e.g. 'mySQL0009')

    def read_length() -> tuple[int, bool]:
        nonlocal pos
        first = data[pos]
        pos += 1
        kind = first >> 6
        if kind == 0:
            return first & 0x3F, False
        if kind == 1:
            val = ((first & 0x3F) << 8) | data[pos]
            pos += 1
            return val, False
        if kind == 2:
            size = 4 if first == 0x80 else 8
            val = int.from_bytes(data[pos : pos + size], "big")
            pos += size
            return val, False
        return first & 0x3F, True

    def read_string() -> bytes:
        nonlocal pos
        length, is_special = read_length()
        if is_special:
            if length <= 2:
                size = 1 << length
                val = int.from_bytes(data[pos : pos + size], "little", signed=True)
                pos += size
                return str(val).encode("ascii")
            if length == 3:
                comp_len = read_length()[0]
                raw_len = read_length()[0]
                comp = data[pos : pos + comp_len]
                pos += comp_len
                return lzf_decompress(comp, raw_len)
        val = data[pos : pos + length]
        pos += length
        return val

    current_db = 0
    non_empty_dbs: set[int] = set()
    expiry_millis: int | None = None
    emoji_value: str | None = None
    key_type: str | None = None

    while pos < len(data) and data[pos] != 0xFF:
        opcode = data[pos]
        pos += 1

        if opcode == 0xFA:
            read_string()
            read_string()
        elif opcode == 0xFE:
            current_db = read_length()[0]
        elif opcode == 0xFB:
            read_length()
            read_length()
        elif opcode == 0xFC:
            expiry_millis = int.from_bytes(data[pos : pos + 8], "little")
            pos += 8
        elif opcode == 0xFD:
            expiry_millis = int.from_bytes(data[pos : pos + 4], "little") * 1000
            pos += 4
        elif opcode == 0xF9:
            read_length()
        elif opcode == 0xF8:
            pos += 1
        else:
            key = read_string()
            non_empty_dbs.add(current_db)

            if opcode in BLOB_TYPES:
                val = read_string()
                # Emoji keys contain non-ASCII UTF-8 bytes
                if opcode == 0 and any(b > 0x7F for b in key):
                    emoji_value = val.decode("utf-8", errors="replace")
            elif opcode in (1, 2, 14):
                for _ in range(read_length()[0]):
                    read_string()
            elif opcode == 4:
                for _ in range(read_length()[0] * 2):
                    read_string()
            elif opcode == 3:
                for _ in range(read_length()[0]):
                    read_string()
                    n = data[pos]
                    pos += 1
                    if n < 253:
                        pos += n
            elif opcode == 5:
                for _ in range(read_length()[0]):
                    read_string()
                    pos += 8
            elif opcode == 18:
                for _ in range(read_length()[0]):
                    read_length()
                    read_string()

            if key.decode("utf-8", errors="replace") == check_key:
                key_type = TYPES.get(opcode, "unknown")

    return {
        "db_count": len(non_empty_dbs),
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
        # Loop until problem payload contains all expected challenge items
        for attempt in range(5):
            problem_res = client.get(problem_url)
            problem_res.raise_for_status()
            problem_data = problem_res.json()

            check_key = problem_data["requirements"]["check_type_of"]
            rdb_bytes = base64.b64decode(problem_data["rdb"])

            solution = parse_rdb(rdb_bytes, check_key)
            print(f"Attempt {attempt}: {solution}")

            # Verify that all required fields were found
            missing = [k for k, v in solution.items() if v is None]
            if missing:
                print(f"RDB missing {missing}, fetching fresh snapshot...")
                continue

            solve_res = client.post(solve_url, json=solution)
            print("Status:", solve_res.status_code)
            print("Response:", solve_res.text)
            break


if __name__ == "__main__":
    main()
