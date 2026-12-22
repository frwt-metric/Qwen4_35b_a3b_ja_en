#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.0
# Copyright (c) 2026 frwt-metric
"""Build Qwen4-35B-A3B-FP8-ja-en from the official Qwen/Qwen4-35B-A3B-FP8 folder.

Sets the rows listed in zero_rows.txt (one token id per line) of the BF16 `lm_head.weight` to 0.
The base folder is only read. All other files in the output folder are symlinks to the base.
Python standard library only.

usage: apply_zero_rows.py BASE_DIR OUT_DIR
"""
import json
import os
import shutil
import struct
import sys

NAME, SHAPE = "lm_head.weight", [248320, 2048]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    base, out = (os.path.abspath(p) for p in sys.argv[1:])
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "zero_rows.txt")) as f:
        rows = [int(x) for x in f if x.strip()]
    if not rows or min(rows) < 0 or max(rows) >= SHAPE[0]:
        sys.exit("zero_rows.txt: bad row id")
    with open(os.path.join(base, "model.safetensors.index.json")) as f:
        shard = json.load(f)["weight_map"][NAME]
    with open(os.path.join(base, shard), "rb") as f:
        hlen = struct.unpack("<Q", f.read(8))[0]
        info = json.loads(f.read(hlen))[NAME]
    if info["dtype"] != "BF16" or info["shape"] != SHAPE:
        sys.exit(f"unexpected {NAME}: {info}")
    os.makedirs(out)  # fails if OUT_DIR exists
    for n in os.listdir(base):
        if n != shard:
            os.symlink(os.path.join(base, n), os.path.join(out, n))
    dst = os.path.join(out, shard)
    shutil.copyfile(os.path.join(base, shard), dst)
    size = SHAPE[1] * 2
    start = 8 + hlen + info["data_offsets"][0]
    with open(dst, "r+b") as f:
        for r in rows:
            f.seek(start + r * size)
            f.write(bytes(size))
    print(f"{len(rows)} rows set to 0 in {dst}")


if __name__ == "__main__":
    main()
