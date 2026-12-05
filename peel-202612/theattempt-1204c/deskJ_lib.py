#!/usr/bin/env python3
"""deskJ_lib.py -- point-append induction library (deskJ, 2026-12-04).

Target: reduce GAP-MAIN (interior-free => block chain) to a single named
lemma and prove the terminal branches outright.  Reuses shop ideal_dp,
desk1_lib (constructors / recognize_blocks) and deskF_lib (F1 total order).
GP841: every number produced in-code.  Writes ONLY to theattempt-1204c/.
"""
import sys, json, struct
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204b")
import ideal_dp as ID
import desk1_lib as L
import deskF_lib as F

OUT = Path("C:/Users/user/shop4/data/theattempt-1204c")
BINS = Path("C:/Users/user/shop4/data/theattempt-1204")

# ---------------------------------------------------------------- basics
def up_masks(down, n):
    return L.up_masks(down, n)

def maximal(down, n):
    up = up_masks(down, n)
    return [x for x in range(n) if up[x] == 0]

def minimal(down, n):
    return [x for x in range(n) if down[x] == 0]

def delete(down, n, z):
    return F.L_delete(down, n, z)

def is_chain(down, n):
    # total order: every pair comparable
    for x in range(n):
        for y in range(x + 1, n):
            if not (((down[x] >> y) & 1) or ((down[y] >> x) & 1)):
                return False
    return True

def faces(down, n):
    return L.dp_faces(down, n)

def interior_free(down, n):
    return len(faces(down, n)["interior"]) == 0

def is_tight(down, n):
    f = faces(down, n)
    return f["tight"]

def recognize(down):
    return L.recognize_blocks(down)   # block-size list or None

def prob_matrix(down, n):
    return F.prob_matrix(down, n)

def prec_order(down, n):
    """F1 probability total order as a bottom->top list (interior-free P)."""
    total, p = prob_matrix(down, n)
    prec = F.build_prec(down, n, p)
    ok, _ = F.is_total_order(prec, n)
    if not ok:
        return None
    return F.order_list(prec, n)

def canonical_zstar(down, n):
    """z* = the ≺-least maximal element (F1 order).  For a block chain this is
    the D2-canonical good deletion (top B1 point / free point of top B3)."""
    ol = prec_order(down, n)
    if ol is None:
        return None
    mx = set(maximal(down, n))
    for x in ol:            # bottom->top; first maximal encountered = ≺-least
        if x in mx:
            return x
    return None

def ordinal_sum(dA, dB):
    return L.ordinal_sum(dA, dB)

def chain(n):
    return L.chain(n)

def block_chain(comp):
    return L.block_chain(comp)

# ---------------------------------------------------------------- census
def load_level(path, n):
    fmt = struct.Struct(f"<{n}H")
    data = open(path, "rb").read()
    assert len(data) % fmt.size == 0
    return [fmt.unpack_from(data, i) for i in range(0, len(data), fmt.size)]

def all_posets(nmax=8):
    """Regenerate the full unlabeled census levels 1..nmax with desk3_orbit."""
    import desk3_orbit as O
    levels = {}
    level = [()]
    for n in range(1, nmax + 1):
        f, level = O.census_one(level, n, verbose=False)
        assert f["ok"], f"census mismatch n={n}"
        levels[n] = level
    return levels

def interior_free_list(posets, n):
    return [P for P in posets if interior_free(P, n)]

# ---------------------------------------------------------------- J1 formula
def chain_point_probs(m):
    """p(z, y_j) in {z} ⊔ chain_m, j=1..m : exact j/(m+1)."""
    return [Fraction(j, m + 1) for j in range(1, m + 1)]

def J1_allowed_m(m):
    """m for which every j/(m+1) avoids the open middle third."""
    return all(not (Fraction(1, 3) < v < Fraction(2, 3))
               for v in chain_point_probs(m))

# ---------------------------------------------------------------- save/load
def save(name, obj):
    p = OUT / name
    old = {}
    if p.exists():
        try:
            old = json.load(open(p))
        except Exception:
            old = {}
    if isinstance(old, dict) and isinstance(obj, dict):
        old.update(obj)
        json.dump(old, open(p, "w"), indent=1, default=str)
    else:
        json.dump(obj, open(p, "w"), indent=1, default=str)
    return p
