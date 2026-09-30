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

Structural Parser Architecture (Correctness Guarantee):
    Binary serialization formats like RDB separate the control plane (opcodes)
    from the data plane (payload bytes). A naive substring/regex search can fail
    if payload bytes happen to contain opcode sequences like b'\\xfe' or b'\\xfc'.

    This implementation is a minimal, fully correct RDB finite state parser:
    1. Skips the tampered header (b'mySQL0009' at bytes 0..9).
    2. Decodes RDB length prefixes (6-bit, 14-bit, 32-bit big-endian).
    3. Handles integer and LZF-compressed string payloads.
    4. Evaluates opcodes only at valid record boundaries, advancing 'pos' by the
       exact length of each payload to ensure data bytes never trigger false opcodes.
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

# Single packed string types (ziplist, intset, listpack)
BLOB_TYPES = (0, 9, 10, 11, 12, 13, 16, 17, 20)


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
    """
    Parse raw RDB binary snapshot using a structural state machine.
    Jumps over payload lengths so payload bytes cannot be misread as opcodes.
    """
    pos = 9  # Skip tampered header (b'mySQL0009')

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

        if opcode == 0xFA:  # Auxiliary metadata
            read_string()
            read_string()
        elif opcode == 0xFE:  # SELECTDB
            current_db = read_length()[0]
        elif opcode == 0xFB:  # RESIZEDB
            read_length()
            read_length()
        elif opcode == 0xFC:  # EXPIRETIME_MS
            expiry_millis = int.from_bytes(data[pos : pos + 8], "little")
            pos += 8
        elif opcode == 0xFD:  # EXPIRETIME (seconds)
            expiry_millis = int.from_bytes(data[pos : pos + 4], "little") * 1000
            pos += 4
        elif opcode == 0xF9:  # LRU idle time
            read_length()
        elif opcode == 0xF8:  # LFU frequency
            pos += 1
        else:  # Key-value record
            key = read_string()
            non_empty_dbs.add(current_db)

            if opcode in BLOB_TYPES:
                val = read_string()
                # Emoji key is identified by non-ASCII UTF-8 bytes in the key
                if opcode == 0 and any(b > 0x7F for b in key):
                    emoji_value = val.decode("utf-8", errors="replace")
            elif opcode in (1, 2, 14):  # list, set, quicklist
                for _ in range(read_length()[0]):
                    read_string()
            elif opcode == 4:  # hash
                for _ in range(read_length()[0] * 2):
                    read_string()
            elif opcode == 3:  # zset with string scores
                for _ in range(read_length()[0]):
                    read_string()
                    n = data[pos]
                    pos += 1
                    if n < 253:
                        pos += n
            elif opcode == 5:  # zset with 8-byte double scores
                for _ in range(read_length()[0]):
                    read_string()
                    pos += 8
            elif opcode == 18:  # quicklist 2
                for _ in range(read_length()[0]):
                    read_length()
                    read_string()

            if key.decode("utf-8", errors="replace") == check_key:
                key_type = TYPE_MAP.get(opcode, "unknown")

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
