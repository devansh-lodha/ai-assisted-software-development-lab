#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx",
#     "websockets",
# ]
# ///
"""
Hackattic Challenge: WebSocket Chit Chat

Problem:
    1. Connect to Hackattic's WebSocket server using a one-time token.
    2. The server sends 'ping!' messages at random intervals chosen from a fixed
       set: [700, 1500, 2000, 2500, 3000] milliseconds.
    3. Measure the elapsed time between consecutive pings and reply with the
       detected interval before the next ping arrives.
    4. Server acknowledges correct answers with 'good!' (these must be ignored
       when measuring intervals).
    5. After enough correct rounds, the server sends a congratulations message
       containing a secret key.
    6. POST the extracted secret key to the solve endpoint.

Core Logic & Interval Classification:
    The server chooses interval I from:
        {700, 1500, 2000, 2500, 3000} ms.

    Notice the distance between any two adjacent intervals:
        1500 - 700  = 800 ms (tolerance: +-400 ms)
        2000 - 1500 = 500 ms (tolerance: +-250 ms)
        2500 - 2000 = 500 ms (tolerance: +-250 ms)
        3000 - 2500 = 500 ms (tolerance: +-250 ms)

    Because the minimum separation is 500 ms, any observed interval can be
    unambiguously classified by mapping to the nearest discrete candidate:
        detected = min(INTERVALS, key=lambda candidate: abs(candidate - elapsed_ms))

    As long as network latency jitter is under 250 ms (typical internet jitter is
    10-30 ms), nearest-neighbor classification achieves 100% accuracy.
"""

import argparse
import asyncio
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

import httpx
import websockets

CHALLENGE = "websocket_chit_chat"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"
WS_BASE_URL = "wss://hackattic.com/_/ws"

INTERVALS = [700, 1500, 2000, 2500, 3000]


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


async def chat_and_get_secret(ws_token: str) -> str:
    """
    Connect to the WebSocket server, respond to ping intervals,
    and return the secret phrase upon completion.
    """
    ws_url = f"{WS_BASE_URL}/{ws_token}"
    last_ping_time = None
    secret_phrase = None

    async with websockets.connect(ws_url) as ws:
        # Time begins as soon as the connection handshake completes
        last_ping_time = time.perf_counter()

        async for message in ws:
            now = time.perf_counter()
            msg_str = str(message).strip()

            if msg_str.startswith("hello!"):
                # Synchronize baseline timer on greeting
                last_ping_time = now
                print("Connected and synchronized with server greeting.")

            elif msg_str == "ping!":
                elapsed_ms = (now - last_ping_time) * 1000.0
                detected_interval = min(INTERVALS, key=lambda x: abs(x - elapsed_ms))

                print(
                    f"Received ping! Elapsed: {elapsed_ms:.1f}ms -> Responding: {detected_interval}ms"
                )
                await ws.send(str(detected_interval))
                last_ping_time = now

            elif "good!" in msg_str:
                # Confirmation message; does not affect ping timing
                pass

            elif "congratulations!" in msg_str:
                print(f"Server: {msg_str}")
                match = re.search(r'"([^"]+)"', msg_str)
                if match:
                    secret_phrase = match.group(1)
                else:
                    secret_phrase = msg_str.split("is")[-1].strip()
                break

            else:
                print(f"Server message: {msg_str}")

    if not secret_phrase:
        raise RuntimeError("WebSocket conversation ended without secret key.")

    return secret_phrase


def solve(problem_data: dict[str, Any]) -> dict[str, Any]:
    """Execute WebSocket conversation and format solution payload."""
    ws_token = problem_data["token"]
    secret = asyncio.run(chat_and_get_secret(ws_token))
    return {"secret": secret}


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
        # 1. Fetch WebSocket token
        problem_res = client.get(problem_url)
        problem_res.raise_for_status()
        problem_data = problem_res.json()

        # 2. Run WebSocket conversation
        solution = solve(problem_data)
        print(f"Extracted secret: {solution['secret']}")

        # 3. Submit solution
        solve_res = client.post(solve_url, json=solution)
        print("Status:", solve_res.status_code)
        print("Response:", solve_res.text)


if __name__ == "__main__":
    main()
