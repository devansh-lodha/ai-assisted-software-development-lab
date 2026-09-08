#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx",
# ]
# ///
"""
Hackattic Challenge: Collision Course (MD5 Collision Generation)

================================================================================
1. PROBLEM DEFINITION & FORMAL SPECIFICATION
================================================================================
Given an arbitrary byte sequence or string S_include received from the challenge:
Find two distinct byte sequences F_1 and F_2 satisfying:
    1. F_1 != F_2                          (Distinctness)
    2. S_include in F_1                    (Substring inclusion in file 1)
    3. S_include in F_2                    (Substring inclusion in file 2)
    4. MD5(F_1) == MD5(F_2)                (Cryptographic collision)

System Constraints:
    - Hackattic requires submission within approximately 15 seconds from the
      moment the problem is fetched via GET /problem.
    - Solution payload must be formatted as:
          {"files": [base64(F_1), base64(F_2)]}

================================================================================
2. THE ARCHITECTURAL SHORTCUT: SUFFIX EXTENSION ATTACK (O(1) COMPLEXITY)
================================================================================
Notice the exact specification in the problem description:
    "each of them including the string you just received"

The prompt requires inclusion, but does NOT dictate position (offset).
Because position is unconstrained, we can place S_include as a SUFFIX:
    F_1 = M_1 || S_include
    F_2 = M_2 || S_include

Why this works via the Merkle-Damgård Extension Property:
    MD5 operates by iteratively transforming an internal state vector s in (Z_{2^32})^4
    across 512-bit (64-byte) blocks using a compression function f:
        s_i = f(s_{i-1}, Block_i)

    Let M_1 and M_2 be two distinct 128-byte (two 512-bit blocks) sequences
    precomputed to collide starting from the standard initial vector IV_0:
        IHV_1 = f*(IV_0, M_1)
        IHV_2 = f*(IV_0, M_2)
        where IHV_1 == IHV_2 == IHV_coll.

    When we append S_include to both messages:
        H(M_1 || S_include) = f*(IHV_1, S_include)
                            = f*(IHV_coll, S_include)
                            = f*(IHV_2, S_include)
                            = H(M_2 || S_include)

    Because IHV_1 == IHV_2, both computation paths start from the exact same
    internal state when processing S_include, and therefore produce the exact
    same final MD5 digest.

    Complexity of Suffix Extension:
        - Search time: O(1) (0 operations, pure byte concatenation).
        - Runtime: < 1 millisecond.
        - Tooling required: Zero compilers, pure Python standard library.

================================================================================
3. WHEN DOES SUFFIX EXTENSION FAIL? THE PREFIX COLLISION PROBLEM
================================================================================
If a protocol or system requires the injected string to appear at byte offset 0
(e.g., file magic numbers like '%PDF-1.4', ELF headers, or X.509 certificate
distinguished names), the string must be a PREFIX:
    F_1 = S_include || M_1
    F_2 = S_include || M_2

Why precomputed pairs (M_1, M_2) fail when used after a prefix:
    When S_include is hashed first, it updates the initial state to:
        IHV_S = f*(IV_0, S_include) != IV_0
    The precomputed blocks M_1 and M_2 were algebraically engineered to satisfy
    carry-cancellation conditions specifically for the numbers in IV_0.
    Under IHV_S, the non-linear functions F, G, H, I evaluate to different bits,
    triggering the avalanche effect. The differences diverge and produce completely
    different final digests:
        H(S_include || M_1) != H(S_include || M_2)

    To solve a prefix collision, one MUST dynamically generate new blocks
    tailored specifically to IHV_S using differential cryptanalysis (Stevens' fastcoll).

This script supports both:
    - Default mode (Suffix Extension): O(1), instantaneous, pure Python.
    - Prefix mode (--prefix): Dynamically compiles and runs fastcoll.

================================================================================
4. MATHEMATICAL CRYPTANALYSIS OF MD5 (FOR PREFIX GENERATION)
================================================================================
Birthday Bound Derivation:
    For an n-bit hash (n = 128), codomain size N = 2^128.
    Probability of collision among k uniformly random messages:
        P_coll(k) = 1 - prod_{i=0}^{k-1} (1 - i / N)
                  approx 1 - exp(- k^2 / (2 * N))
    For P_coll >= 0.5:
        k approx sqrt(2 * ln(2)) * 2^(n / 2) approx 1.1774 * 2^64 approx 2.17 * 10^19.
    Generic brute-force requires ~58 years at 10^10 hashes/sec.

Stevens' Fast Collision Generation (fastcoll):
    - Wang's 2-block near-collision:
      Block 0 introduces Delta IHV_1 = delta != 0.
      Block 1 introduces Delta IHV_2 = -delta.
      Davies-Meyer feedforward cancels: delta + (-delta) = 0 (mod 2^32).
    - Round 1 (Steps 0..15): Single-Message Modification solves for m_t directly:
      m_t = ((Q_{t+1} - Q_t) >>> s_t) - Q_{t-3} - F(Q_t, Q_{t-1}, Q_{t-2}) - T_t.
      Eliminates ~120 conditions deterministically (P = 1.0).
    - Round 2 (Steps 16..31): Multi-Message Modification algebraically neutralizes
      disturbance in Round 1 when correcting Round 2 conditions.
    - Rounds 3 & 4:
      Block 0: 25 uncontrolled conditions remain -> E[N_0] = 2^25 trials.
      Block 1: 30 uncontrolled conditions remain -> E[N_1] = 2^30 trials.
    - Early-abort tree search checks conditions sequentially, evaluating ~2 steps
      per candidate instead of 64 (32x speedup).
    - Effective work = 2^30 / 32 = 2^25 full MD5 equivalents (~0.5s in C++).
"""

import argparse
import base64
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import httpx

CHALLENGE = "collision_course"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"

# Precomputed 128-byte colliding pair starting from standard IV_0:
# Both blocks produce intermediate hash: c24c1bb0c08c98ebd80ec93a3a9defb1
M1_PRECOMPUTED = bytes.fromhex(
    "44862bdd99b1b350795de5dfc87ce532ada35d3f10fba60f4a5a797eeda938d4"
    "641defcfe8aad9310bc4563cce3d437bfddef853125466c23c4daf63a5e189ab"
    "046c7927533b2223489bcea03b78f343babef6320be6461fd35aee3dec87fe65"
    "ce639e17020f0793d8224017f86462aed653e969409efd848664f425c9907a10"
)

M2_PRECOMPUTED = bytes.fromhex(
    "44862bdd99b1b350795de5dfc87ce532ada35dbf10fba60f4a5a797eeda938d4"
    "641defcfe8aad9310bc4563ccebd437bfddef853125466c23c4dafe3a5e189ab"
    "046c7927533b2223489bcea03b78f343babef6b20be6461fd35aee3dec87fe65"
    "ce639e17020f0793d8224017f8e461aed653e969409efd848664f4a5c9907a10"
)

BIN_DIR = Path(__file__).resolve().parent / "bin"
FASTCOLL_BIN = BIN_DIR / "fastcoll"
FASTCOLL_SRC = Path(__file__).resolve().parent / "fastcoll_src"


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


def ensure_fastcoll_binary() -> Path:
    """
    Ensure the compiled fastcoll executable exists in hackattic/bin.
    If missing, compiles from hackattic/fastcoll_src via clang++ or g++ with -O3.
    """
    if FASTCOLL_BIN.exists() and os.access(FASTCOLL_BIN, os.X_OK):
        return FASTCOLL_BIN

    BIN_DIR.mkdir(parents=True, exist_ok=True)
    compiler = shutil.which("clang++") or shutil.which("g++")
    if not compiler:
        print(
            "Error: C++ compiler required for prefix collision generation.",
            file=sys.stderr,
        )
        sys.exit(1)

    cpp_files = sorted(str(p) for p in FASTCOLL_SRC.glob("*.cpp"))
    if not cpp_files:
        print(
            f"Error: No C++ source files found in {FASTCOLL_SRC}",
            file=sys.stderr,
        )
        sys.exit(1)

    cmd = [compiler, "-O3", *cpp_files, "-o", str(FASTCOLL_BIN)]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(f"Error compiling fastcoll: {proc.stderr}", file=sys.stderr)
        sys.exit(1)

    return FASTCOLL_BIN


def generate_suffix_collision(include_str: str) -> tuple[bytes, bytes]:
    """
    O(1) Suffix Extension Attack:
    Appends include_str as a suffix to precomputed colliding blocks M1 and M2.
    Because f*(IV_0, M1) == f*(IV_0, M2), any identical suffix preserves the collision.
    """
    suffix_bytes = include_str.encode("utf-8")
    data1 = M1_PRECOMPUTED + suffix_bytes
    data2 = M2_PRECOMPUTED + suffix_bytes

    # Assertions
    assert data1 != data2, "Files must be distinct"
    assert suffix_bytes in data1, "File 1 must contain common string"
    assert suffix_bytes in data2, "File 2 must contain common string"
    assert hashlib.md5(data1).hexdigest() == hashlib.md5(data2).hexdigest()

    return data1, data2


def generate_prefix_collision(include_str: str) -> tuple[bytes, bytes]:
    """
    Identical-Prefix Collision Attack via fastcoll:
    Used when include_str must appear at offset 0 (as a prefix).
    Computes IHV_S and dynamically searches for colliding blocks.
    """
    binary = ensure_fastcoll_binary()

    with tempfile.TemporaryDirectory() as tmpdir:
        prefix_path = Path(tmpdir) / "prefix.bin"
        prefix_path.write_text(include_str, encoding="utf-8")

        proc = subprocess.run(
            [str(binary), str(prefix_path)],
            cwd=tmpdir,
            capture_output=True,
            text=True,
            check=True,
        )

        file1_path = Path(tmpdir) / "msg1.jpg"
        file2_path = Path(tmpdir) / "msg2.jpg"

        if not file1_path.exists() or not file2_path.exists():
            raise RuntimeError(
                f"fastcoll did not generate expected output. stdout: {proc.stdout}"
            )

        data1 = file1_path.read_bytes()
        data2 = file2_path.read_bytes()

    assert data1 != data2, "Files must be distinct"
    assert include_str.encode("utf-8") in data1
    assert include_str.encode("utf-8") in data2
    assert hashlib.md5(data1).hexdigest() == hashlib.md5(data2).hexdigest()

    return data1, data2


def solve(
    problem_data: dict[str, Any], use_prefix_mode: bool = False
) -> dict[str, Any]:
    """
    Transform problem payload into valid solution payload.
    Uses O(1) Suffix Extension by default, or fastcoll if prefix mode is requested.
    """
    include_str = problem_data["include"]
    if use_prefix_mode:
        file1, file2 = generate_prefix_collision(include_str)
    else:
        file1, file2 = generate_suffix_collision(include_str)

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
    parser.add_argument(
        "--prefix",
        action="store_true",
        help="Use dynamic prefix collision (fastcoll) instead of O(1) suffix extension",
    )
    args = parser.parse_args()

    token = get_token()
    problem_url = f"{BASE_URL}/problem?access_token={token}"
    solve_url = f"{BASE_URL}/solve?access_token={token}"
    if args.playground:
        solve_url += "&playground=1"

    mode_name = (
        "Prefix Collision (fastcoll)" if args.prefix else "Suffix Extension (O(1))"
    )
    print(f"Solving via mode: {mode_name}")

    start_time = time.time()
    with httpx.Client(timeout=30.0) as client:
        # 1. Fetch problem payload
        t0 = time.time()
        problem_res = client.get(problem_url)
        problem_res.raise_for_status()
        problem_data = problem_res.json()
        include_str = problem_data["include"]
        fetch_time = time.time() - t0

        # 2. Compute collision
        t1 = time.time()
        solution = solve(problem_data, use_prefix_mode=args.prefix)
        solve_time = time.time() - t1

        # 3. Submit solution
        t2 = time.time()
        solve_res = client.post(solve_url, json=solution)
        submit_time = time.time() - t2
        total_time = time.time() - start_time

        print(f"Target include string: {include_str}")
        print(
            f"Timings: fetch={fetch_time:.2f}s, solve={solve_time:.4f}s, submit={submit_time:.2f}s, total={total_time:.2f}s"
        )
        print("Status:", solve_res.status_code)
        print("Response:", solve_res.text)


if __name__ == "__main__":
    main()
