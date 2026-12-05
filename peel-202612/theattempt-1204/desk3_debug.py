#!/usr/bin/env python3
"""desk3_debug.py -- find which class is lost at n=4 and why."""
import sys
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk3_orbit as O
import peel_memo as PM


def ref_level(n):
    lvl = {(): ()}
    for k in range(1, n + 1):
        nxt = {}
        for cf, rep in lvl.items():
            for ch in O.L.expand_children(rep, k - 1):
                c = PM.canonical(ch, k)
                if c not in nxt:
                    nxt[c] = ch
        lvl = nxt
    return lvl


faces, level = O.census(4, verbose=False)
got = {PM.canonical(Q, 4) for Q in level}
want = set(ref_level(4))
print("got", len(got), "want", len(want), "missing", len(want - got))
for cf in sorted(want - got):
    print("MISSING class", cf)
    # every construction of this class: x in 0..3
    for x in range(4):
        print("   x=", x, "key:",
              O.profile_hash(cf, 4, x, [O.PC[cf[i]] for i in range(4)],
                             [O.PC[m] for m in O.up_masks(cf, 4)]))
