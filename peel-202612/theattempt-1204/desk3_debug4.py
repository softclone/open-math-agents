#!/usr/bin/env python3
"""desk3_debug4.py -- inspect level 1..3 outputs and accept decisions."""
import sys
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk3_orbit as O
import peel_memo as PM

level = [()]
for n in range(1, 4):
    out = []
    for P in level:
        k = n - 1
        auts = O.aut_perms(P, k) if k else [()]
        exts = O.extensions(P, k) if k else [(0, 0)]
        reps = O.orbit_reps(P, k, auts, exts)
        print(f"n={n} P={P} aut={auts} exts={len(exts)} orbits={len(reps)}")
        for (Dm, U) in reps:
            Q = O.make_child(P, k, Dm, U)
            ctr = O.Counter()
            ok = O.accept_child(Q, k, ctr)
            print(f"    (D,U)=({Dm},{U}) -> Q={Q} accept={ok} "
                  f"h1cmp={ctr.h1cmp} h2cmp={ctr.h2cmp} iso={ctr.isocalls}")
            if ok:
                out.append(Q)
    level = out
    print(f"  => level {n}: {level}  canon={sorted(PM.canonical(q, n) for q in level)}")
