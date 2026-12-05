#!/usr/bin/env python3
"""desk3_dump_levels.py -- dump canonical level reps from the saved pickles
into the packed <kH format the C core reads."""
import pickle, struct, sys
from pathlib import Path

DATA = Path("C:/Users/user/shop4/data")
OUT = DATA / "theattempt-1204"

for n, src in ((8, DATA / "peel-n10-level8.pkl"), (9, DATA / "peel-n10-level9.pkl")):
    d = pickle.load(open(src, "rb"))
    fmt = struct.Struct(f"<{n}H")
    rows = sorted(d.values())
    p = OUT / f"desk3-level{n}-canon.bin"
    with open(p, "wb") as f:
        for rep in rows:
            f.write(fmt.pack(*rep))
    print(f"n={n} classes={len(d)} -> {p} ({p.stat().st_size} bytes)")
