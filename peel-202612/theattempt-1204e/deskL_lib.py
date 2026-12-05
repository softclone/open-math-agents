#!/usr/bin/env python3
"""deskL_lib.py -- K-2PT desk library (theattempt-1204e).

Representation matches deskJ/deskK: `down` = tuple of n ints,
down[x] = bitmask of elements strictly below x.

Reuses read-only: deskK_lib (which reuses deskJ_lib / desk1_lib / deskF_lib /
ideal_dp).  GP841: every number computed in code.  Writes ONLY to
theattempt-1204e/.
"""
import sys, json, time
from fractions import Fraction
from pathlib import Path
from itertools import combinations, permutations

HERE = Path(__file__).resolve().parent
SHOP = HERE.parent.parent
sys.path.insert(0, str(SHOP / "scripts"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204b"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204c"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204d"))
import deskK_lib as K
import deskJ_lib as J
import desk1_lib as L
import deskF_lib as F
import ideal_dp as ID

OUT = HERE
BINS = J.BINS

# ------------------------------------------------------------------ basics
maximal = K.maximal
minimal = K.minimal
delete = K.delete
is_chain = K.is_chain
faces = K.faces
interior_free = K.interior_free
good_max_deletions = K.good_max_deletions
good_min_deletions = K.good_min_deletions
max_deletions = K.max_deletions
min_deletions = K.min_deletions
prob_matrix = K.prob_matrix
prec_order = K.prec_order
restrict = K.restrict
induced = K.induced
up_masks = K.up_masks
def width(down, n): return L.width(down, n)

def downset(down, x):
    """set of elements strictly below x"""
    out = set(); d = down[x]
    while d:
        b = d & -d; out.add(b.bit_length() - 1); d ^= b
    return out

def upset(down, n, x):
    up = up_masks(down, n); out = set(); d = up[x]
    while d:
        b = d & -d; out.add(b.bit_length() - 1); d ^= b
    return out

def comparables(down, x, y):
    return bool((down[x] >> y) & 1) or bool((down[y] >> x) & 1)

def incomparables(down, n):
    out = []
    for x in range(n):
        for y in range(x + 1, n):
            if not comparables(down, x, y):
                out.append((x, y))
    return out

def p_of(down, n, x, y):
    tot, p = prob_matrix(down, n)
    return p[x][y]

def interior_pairs(down, n):
    return faces(down, n)["interior"]

def extreme_pairs(down, n):
    return faces(down, n)["boundary"]

def is_interior(down, n, x, y):
    tot, p = prob_matrix(down, n)
    return (Fraction(1, 3) < p[x][y] < Fraction(2, 3)) or \
           (Fraction(1, 3) < p[y][x] < Fraction(2, 3))

# ------------------------------------------------------------------ census
def levels(nmax=8):
    return K.all_reps(nmax)

def iter_level(posets, n):
    for P in posets:
        yield tuple(P)

def two_max_cells(posets, n):
    """yield (P, a, b) with Max(P) = {a,b}"""
    for P in posets:
        mx = maximal(P, n)
        if len(mx) == 2:
            yield tuple(P), mx[0], mx[1]

# ------------------------------------------------------------------ structure
def two_max_structure(down, n):
    """Structure of a |Max|=2 poset.  Requires Max = {a,b}, a||b.
    Returns dict with I_a, I_b, A, B, C, R."""
    mx = maximal(down, n)
    assert len(mx) == 2, mx
    a, b = mx
    assert not comparables(down, a, b)
    Ia, Ib = downset(down, a), downset(down, b)
    R = set(range(n)) - {a, b}
    return dict(a=a, b=b, Ia=Ia, Ib=Ib, A=Ia - Ib, B=Ib - Ia, C=Ia & Ib, R=R)

def two_max_order(down, n):
    """For interior-free |Max|=2: return (a, b) with a = prec-least maximal."""
    mx = maximal(down, n)
    assert len(mx) == 2, mx
    tot, p = prob_matrix(down, n)
    x, y = mx
    if p[x][y] < p[y][x]:
        x, y = y, x
    return x, y, p[x][y]

# ------------------------------------------------------------------ helpers
def embed_two_max(Rposet, Ia_mask, Ib_mask):
    """Build Q = R + a + b where down(a) ∩ R = Ia_mask, down(b) ∩ R = Ib_mask.
    Rposet: down tuple on m elements.  a = m, b = m+1."""
    m = len(Rposet)
    return tuple(Rposet) + (Ia_mask, Ib_mask)

def parse_mask(m):
    out = set(); k = 0
    while m:
        if m & 1: out.add(k)
        m >>= 1; k += 1
    return out

def mask_of(s):
    out = 0
    for x in s: out |= 1 << x
    return out

def cnt_pairs(down, n):
    f = faces(down, n)
    return dict(total=f["total"], n_interior=len(f["interior"]),
                n_boundary=len(f["boundary"]), n_fair=len(f["fair"]))

def save(name, obj):
    p = OUT / name
    json.dump(obj, open(p, "w"), indent=1, default=str)
    return p

def canon(down, n):
    return K.canon(down, n)

def iso(d1, n1, d2, n2):
    return K.iso(d1, n1, d2, n2)
