#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx",
# ]
# ///
"""
Hackattic Challenge: Collision Course (MD5 Collision Generation)

Problem:
    Receive a random string from Hackattic and return two different files that:
    1. Are distinct (file1 != file2).
    2. Both include the received string.
    3. Produce the exact same MD5 hash.
    4. Are submitted within the ~15 second deadline.

Core Solution Logic (Merkle-Damgard Extension Property):
    MD5 is an iterative hash function that processes data in 64-byte blocks.
    It updates an internal state after each block.

    If two distinct 128-byte blocks M1 and M2 produce the exact same internal
    state (an intermediate hash collision), then appending any identical data S
    to both blocks will continue from that same internal state:
        MD5(M1 + S) == MD5(M2 + S)

    Because the challenge only asks that each file includes the target string
    (without requiring it at a specific offset), we can simply append the target
    string as a suffix:
        file1 = M1 + target_string
        file2 = M2 + target_string

    This satisfies all constraints instantly:
    - file1 != file2 (since M1 != M2)
    - target_string is in both files
    - MD5(file1) == MD5(file2)
    - Execution time is O(1) (< 1 millisecond), well within the 15-second window.
"""

import argparse
import base64
import hashlib
import os
import sys
import time
from pathlib import Path
from typing import Any

import httpx

CHALLENGE = "collision_course"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"

# Precomputed 128-byte colliding block pair (standard IV)
# Both blocks produce identical intermediate state: c24c1bb0c08c98ebd80ec93a3a9defb1
M1 = bytes.fromhex(
    "44862bdd99b1b350795de5dfc87ce532ada35d3f10fba60f4a5a797eeda938d4"
    "641defcfe8aad9310bc4563cce3d437bfddef853125466c23c4daf63a5e189ab"
    "046c7927533b2223489bcea03b78f343babef6320be6461fd35aee3dec87fe65"
    "ce639e17020f0793d8224017f86462aed653e969409efd848664f425c9907a10"
)

M2 = bytes.fromhex(
    "44862bdd99b1b350795de5dfc87ce532ada35dbf10fba60f4a5a797eeda938d4"
    "641defcfe8aad9310bc4563ccebd437bfddef853125466c23c4dafe3a5e189ab"
    "046c7927533b2223489bcea03b78f343babef6b20be6461fd35aee3dec87fe65"
    "ce639e17020f0793d8224017f8e461aed653e969409efd848664f4a5c9907a10"
)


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


def generate_collision(include_str: str) -> tuple[bytes, bytes]:
    """
    Generate two distinct files containing include_str with identical MD5 hashes.
    Appends include_str as a suffix to precomputed colliding blocks M1 and M2.
    """
    suffix = include_str.encode("utf-8")
    file1 = M1 + suffix
    file2 = M2 + suffix

    # Verify constraints
    assert file1 != file2, "Files must be distinct"
    assert suffix in file1, "Target string must be present in file 1"
    assert suffix in file2, "Target string must be present in file 2"
    assert hashlib.md5(file1).hexdigest() == hashlib.md5(file2).hexdigest()

    return file1, file2


def solve(problem_data: dict[str, Any]) -> dict[str, Any]:
    """Transform problem payload into solution payload."""
    include_str = problem_data["include"]
    file1, file2 = generate_collision(include_str)

    return {
        "files": [
            base64.b64encode(file1).decode("ascii"),
            base64.b64encode(file2).decode("ascii"),
        ]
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

    start_time = time.time()
    with httpx.Client(timeout=30.0) as client:
        problem_res = client.get(problem_url)
        problem_res.raise_for_status()
        problem_data = problem_res.json()
        include_str = problem_data["include"]

        solution = solve(problem_data)

        solve_res = client.post(solve_url, json=solution)
        elapsed = time.time() - start_time

        print(f"Target string: {include_str}")
        print(f"Elapsed time: {elapsed:.2f}s")
        print("Status:", solve_res.status_code)
        print("Response:", solve_res.text)


if __name__ == "__main__":
    main()
