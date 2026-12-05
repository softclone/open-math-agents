#!/usr/bin/env python3
"""desk3_debug3.py -- extension-list check + trace of a missing class."""
import sys
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk3_orbit as O
import peel_memo as PM
import census_n8_lib as L

# --- 1. extensions() vs expand_children() at every class n<=5
lvl = {(): ()}
for n in range(1, 6):
    nxt = {}
    for cf, rep in lvl.items():
        k = n - 1
        a = [tuple(ch) for ch in L.expand_children(rep, k)]
        b = [O.make_child(rep, k, Dm, U) for (Dm, U) in O.extensions(rep, k)]
        if a != b:
            print(f"[EXT MISMATCH n={n}] rep={rep} len {len(a)} vs {len(b)}")
            print("  only in expand_children:", [x for x in a if x not in set(b)][:3])
            print("  only in mine:", [x for x in b if x not in set(a)][:3])
        for ch in a:
            c = PM.canonical(ch, n)
            if c not in nxt:
                nxt[c] = ch
    lvl = nxt
print("extension-list check done; classes n=5:", len(lvl))

# --- 2. trace: for each missing class at n=4, rebuild by hand
A = O.A000112
want = set(lvl)   # n=5 classes; recompute level3/4 subset
lvl3 = {(): ()}
for n in range(1, 4):
    nxt = {}
    for cf, rep in lvl3.items():
        for ch in L.expand_children(rep, n - 1):
            c = PM.canonical(ch, n)
            if c not in nxt:
                nxt[c] = ch
    lvl3 = nxt
print("ref level3:", len(lvl3))

mine3 = [()]
for n in range(1, 4):
    out = []
    for P in mine3:
        k = n - 1
        auts = O.aut_perms(P, k) if k else [()]
        exts = O.extensions(P, k) if k else [(0, 0)]
        for (Dm, U) in O.orbit_reps(P, k, auts, exts):
            Q = O.make_child(P, k, Dm, U)
            if O.accept_child(Q, k, O.Counter()):
                out.append(Q)
    mine3 = out
print("mine level3:", len(mine3),
      "canon:", sorted(PM.canonical(x, 3) for x in mine3))
print("ref  level3:", sorted(lvl3))
