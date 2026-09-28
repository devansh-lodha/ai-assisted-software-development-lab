#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "easyocr",
#     "httpx",
#     "numpy",
#     "pillow",
# ]
# ///
"""
Hackattic Challenge: Visual Basic Math

Problem:
    Fetch an image containing 8 lines of arithmetic operations (+, -, ×, ÷)
    and numbers. Starting from 0, evaluate operations top-to-bottom.
    Division (÷) is integer floor division.

Solution:
    1. Binarize: threshold pixels at 250 to extract ink masks.
    2. Group consecutive non-empty rows to extract each line.
    3. Split each line at the first horizontal gap into operator and digits.
    4. Classify operator:
       - '÷': 3 vertically disconnected components.
       - '-': flat horizontal aspect ratio (> 1.8).
       - '+': top-center vertical stroke.
       - '×': diagonal crossing (empty top-center).
    5. Scale digit block 2x with padding for 100% OCR detection in EasyOCR.
    6. Accumulate result sequentially with Python integer floor division '//'.
"""

import argparse
import io
import os
import sys
from itertools import groupby
from pathlib import Path

import easyocr
import httpx
import numpy as np
from PIL import Image, ImageOps

CHALLENGE = "visual_basic_math"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"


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


def classify_op(crop: np.ndarray) -> str:
    """Classify arithmetic operator from its binary bounding-box crop."""
    y, x = np.where(crop)
    tight = crop[y.min() : y.max() + 1, x.min() : x.max() + 1]

    # Division has 3 vertical segments (top dot, bar, bottom dot)
    if sum(1 for k, _ in groupby(tight.any(axis=1)) if k) >= 3:
        return "÷"
    # Minus is flat horizontal
    if tight.shape[1] / tight.shape[0] > 1.8:
        return "-"
    # Plus has a solid vertical stroke at top-center; multiply has diagonals
    mid_x = tight.shape[1] // 2
    return "+" if tight[0:2, max(0, mid_x - 1) : mid_x + 2].any() else "×"


def solve_image(image_bytes: bytes, reader: easyocr.Reader) -> int:
    """Extract arithmetic operations and compute final result."""
    binary = np.array(Image.open(io.BytesIO(image_bytes)).convert("L")) < 250
    result = 0

    # Group consecutive non-empty rows to extract each line
    for is_ink, g in groupby(enumerate(binary.any(axis=1)), key=lambda x: x[1]):
        if not is_ink:
            continue
        rows = [idx for idx, _ in g]
        if len(rows) < 10:
            continue
        row_bin = binary[rows[0] : rows[-1] + 1, :]

        # Split operator and digits at the first horizontal gap
        ink_xs = np.where(row_bin.any(axis=0))[0]
        gap_idx = np.where(np.diff(ink_xs) > 1)[0][0]
        op = classify_op(row_bin[:, : ink_xs[gap_idx] + 1])

        # Scale digit block 2x with padding for 100% OCR detection
        digit_crop = ((1 - row_bin[:, ink_xs[gap_idx + 1] :]) * 255).astype(np.uint8)
        d_img = ImageOps.expand(Image.fromarray(digit_crop), 20, fill=255)
        d_img = d_img.resize(
            (d_img.width * 2, d_img.height * 2), Image.Resampling.BILINEAR
        )

        num_str = "".join(
            reader.readtext(np.array(d_img), detail=0, allowlist="0123456789")
        ).replace(" ", "")
        num = int(num_str)

        print(f"Row: {op} {num:<10} -> accumulator: {result}")
        if op == "+":
            result += num
        elif op == "-":
            result -= num
        elif op == "×":
            result *= num
        elif op == "÷":
            result //= num

    return result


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

    # Pre-initialize EasyOCR model in memory before starting the network timer
    reader = easyocr.Reader(["en"], gpu=False, verbose=False)

    with httpx.Client(timeout=30.0) as client:
        problem_res = client.get(problem_url)
        problem_res.raise_for_status()
        img_url = problem_res.json()["image_url"]

        img_bytes = client.get(img_url).content
        final_result = solve_image(img_bytes, reader)
        print(f"Final result: {final_result}")

        solve_res = client.post(solve_url, json={"result": final_result})
        print("Status:", solve_res.status_code)
        print("Response:", solve_res.text)


if __name__ == "__main__":
    main()
