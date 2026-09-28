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
    and numbers. Starting from 0, evaluate the operations from top to bottom
    sequentially. Division (÷) is integer floor division.

Solution Architecture:
    1. Row & Character Segmentation:
       - Convert image to grayscale and invert so text is foreground (1) and
         background is 0.
       - Vertical projection (sum along rows) detects the 8 distinct lines.
       - Horizontal projection (sum along columns) on each line separates the
         operator (first character) from the remaining 7 digits.

    2. Operator Classification:
       - Division (÷): Exactly 3 vertically disconnected components (top dot,
         bar, bottom dot).
       - Minus (-): Character with high aspect ratio (width / height > 1.8).
       - Plus (+): Vertical stroke touches the top-center edge.
       - Multiply (×): Diagonal cross leaves top-center edge empty.

    3. Digit Recognition:
       - Crop the digit block (from the start of digit 1 to the end of digit 7).
       - Invert to black-on-white image and pass to EasyOCR with digit allowlist.
       - Extract the 7-digit integer.

    4. Arithmetic Accumulation:
       - Start accumulator at 0.
       - Apply operators sequentially using Python arbitrary-precision integers.
       - Floor division uses Python's native '//' operator (e.g., -10 // 3 == -4).
"""

import argparse
import io
import os
import sys
from pathlib import Path
from typing import Any

import easyocr
import httpx
import numpy as np
from PIL import Image

CHALLENGE = "visual_basic_math"
BASE_URL = f"https://hackattic.com/challenges/{CHALLENGE}"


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


def classify_operator(crop: np.ndarray) -> str:
    """Classify arithmetic operator from its binary bounding-box crop."""
    h, w = crop.shape
    aspect = w / h

    # Division has 3 disconnected vertical components (dot, bar, dot)
    v_profile = (crop.sum(axis=1) > 0).astype(int)
    transitions = np.diff(np.pad(v_profile, (1, 1), "constant"))
    num_components = np.sum(transitions == 1)
    if num_components >= 3:
        return "÷"

    # Minus has a flat horizontal aspect ratio
    if aspect > 1.8:
        return "-"

    # Plus has a vertical stroke at top-center; multiply has diagonals leaving top-center empty
    mid_x = w // 2
    top_mid = crop[0:2, max(0, mid_x - 1) : mid_x + 2].max()
    return "+" if top_mid > 0 else "×"


def solve_image(image_bytes: bytes, reader: easyocr.Reader) -> int:
    """Extract operations from image and compute the final arithmetic result."""
    img = Image.open(io.BytesIO(image_bytes)).convert("L")
    binary = (np.array(img) < 250).astype(np.uint8)

    # 1. Segment rows via vertical projection
    v_proj = binary.sum(axis=1)
    rows: list[tuple[int, int]] = []
    in_row = False
    start_y = 0
    for y, count in enumerate(v_proj):
        if count > 0 and not in_row:
            in_row = True
            start_y = y
        elif count == 0 and in_row:
            in_row = False
            if y - start_y > 10:
                rows.append((start_y, y))

    result = 0

    # 2. Process each row
    for r_idx, (y1, y2) in enumerate(rows):
        row_bin = binary[y1:y2, :]
        h_proj = row_bin.sum(axis=0)

        # Segment characters horizontally
        chars: list[tuple[int, int]] = []
        in_char = False
        start_x = 0
        for x, count in enumerate(h_proj):
            if count > 0 and not in_char:
                in_char = True
                start_x = x
            elif count == 0 and in_char:
                in_char = False
                if x - start_x > 2:
                    chars.append((start_x, x))

        if len(chars) < 2:
            raise ValueError(f"Row {r_idx} did not segment into operator and digits")

        # Extract operator
        op_crop = row_bin[:, chars[0][0] : chars[0][1]]
        y_nz, x_nz = np.where(op_crop > 0)
        op_crop = op_crop[y_nz.min() : y_nz.max() + 1, x_nz.min() : x_nz.max() + 1]
        operator = classify_operator(op_crop)

        # Extract digits
        digit_crop = row_bin[:, chars[1][0] : chars[-1][1]]
        digit_img = (1 - digit_crop) * 255
        ocr_res = reader.readtext(digit_img, detail=0, allowlist="0123456789")
        digits_str = "".join(ocr_res).replace(" ", "")

        if not digits_str.isdigit():
            raise ValueError(f"Failed to read digits in row {r_idx}: {ocr_res}")

        number = int(digits_str)

        # Apply sequential operation
        if operator == "+":
            result += number
        elif operator == "-":
            result -= number
        elif operator == "×":
            result *= number
        elif operator == "÷":
            result //= number

        print(f"Row {r_idx}: {operator} {number:<10} -> accumulator: {result}")

    return result


def solve(
    problem_data: dict[str, Any], reader: easyocr.Reader | None = None
) -> dict[str, Any]:
    """Fetch image from problem payload and return solution."""
    if reader is None:
        reader = easyocr.Reader(["en"], gpu=False, verbose=False)

    image_url = problem_data["image_url"]
    with httpx.Client(timeout=30.0) as client:
        img_res = client.get(image_url)
        img_res.raise_for_status()
        image_bytes = img_res.content

    final_result = solve_image(image_bytes, reader)
    return {"result": final_result}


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

    # Initialize EasyOCR reader once
    reader = easyocr.Reader(["en"], gpu=False, verbose=False)

    with httpx.Client(timeout=30.0) as client:
        problem_res = client.get(problem_url)
        problem_res.raise_for_status()
        problem_data = problem_res.json()

        solution = solve(problem_data, reader=reader)
        print(f"Final calculated result: {solution['result']}")

        solve_res = client.post(solve_url, json=solution)
        print("Status:", solve_res.status_code)
        print("Response:", solve_res.text)


if __name__ == "__main__":
    main()
