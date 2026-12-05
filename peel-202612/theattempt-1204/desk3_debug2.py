#!/usr/bin/env python3
"""desk3_debug2.py -- find which class is lost at n=4 and why."""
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


level = [()]
for n in range(1, 4):
    nxt = []
    for P in level:
        k = n - 1
        auts = O.aut_perms(P, k) if k else [()]
        exts = O.extensions(P, k) if k else [(0, 0)]
        for (Dm, U) in O.orbit_reps(P, k, auts, exts):
            Q = O.make_child(P, k, Dm, U)
            ctr = O.Counter()
            if O.accept_child(Q, k, ctr):
                nxt.append(Q)
    level = nxt
print("my level3:", len(level), "ref:", O.A000112[3])

nxt = []
ctr = O.Counter()
for P in level:
    auts = O.aut_perms(P, 3)
    exts = O.extensions(P, 3)
    reps = O.orbit_reps(P, 3, auts, exts)
    for (Dm, U) in reps:
        Q = O.make_child(P, 3, Dm, U)
        ok = O.accept_child(Q, 3, ctr)
        if ok:
            nxt.append(Q)
print("my level4:", len(nxt), "ref:", O.A000112[4])
got = {PM.canonical(Q, 4) for Q in nxt}
want = set(ref_level(4))
print("missing", len(want - got), "extra", len(got - want))
for cf in sorted(want - got):
    ds = [O.PC[cf[i]] for i in range(4)]
    ups = O.up_masks(cf, 4)
    us = [O.PC[m] for m in ups]
    ss = [sum(ds[j] for j in O.bits(cf[i])) for i in range(4)]
    ks = []
    for x in range(4):
        h1 = O.profile_hash(cf, 4, x, ds, us)
        h2 = O.profile_hash2(cf, 4, x, ds, us, ss, ups)
        ks.append((h1, h2, x))
    ks.sort()
    print("MISSING", cf, "min-first keys:",
          [(hex(h1)[:8], hex(h2)[:8], x) for h1, h2, x in ks])
