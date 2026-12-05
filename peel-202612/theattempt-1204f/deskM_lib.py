#!/usr/bin/env python3
"""deskM_lib.py -- the |Max|=2 brick-closing library (deskM, theattempt-1204f).

Targets the two named residuals of deskL (theattempt-1204e):
  K-2PT-A  : interior-free Q with |Max(Q)|=2 and a = the ~-least maximal
             => A := I_a \\ I_b = empty  (equivalently I_a subset I_b)
  K-2PT-U2 : A = empty and |U| >= 2  => Q has an interior pair.

Representation: `down` = tuple of n ints, down[x] = bitmask of elements strictly
below x (the desk1/deskJ/deskK/deskL disk format).  Exact integer arithmetic
throughout: #(linear extensions with x before y) and e(Q) are Python ints, and a
pair is interior iff 3*cnt > e and 3*cnt < 2*e (no Fractions in hot loops).

Reuses (read-only): scripts/ideal_dp.py, deskL_lib (which reuses deskK/deskJ/
desk1/deskF).  GP841: every number in the desk is produced by these rigs.
Writes ONLY to theattempt-1204f/.
"""
import sys, json, struct, time
from fractions import Fraction
from pathlib import Path
from itertools import combinations

HERE = Path(__file__).resolve().parent
SHOP = HERE.parent.parent
sys.path.insert(0, str(SHOP / "scripts"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204b"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204c"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204d"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204e"))

import ideal_dp as ID
import desk1_lib as L1
import deskL_lib as DL

if len(ID.BITS_CACHE) < (1 << 12):
    ID.BITS_CACHE = [tuple(i for i in range(m.bit_length()) if (m >> i) & 1)
                     for m in range(1 << 12)]

OUT = HERE
BINS = SHOP / "data" / "theattempt-1204"
BITS = ID.BITS_CACHE


# ------------------------------------------------------------------ basics
def up_masks(down, n):
    up = [0] * n
    for j in range(n):
        for i in BITS[down[j]]:
            up[i] |= 1 << j
    return up


def maximal(down, n):
    """maximal elements: x with no y > x, i.e. x not in any down[y]."""
    nm = 0
    for y in range(n):
        nm |= down[y]
    full = (1 << n) - 1
    return [x for x in BITS[full & ~nm]]


def minimal(down, n):
    return [x for x in range(n) if down[x] == 0]


def up_mask(down, n):
    """mask of elements that have something above them."""
    nm = 0
    for y in range(n):
        nm |= down[y]
    return nm


def bits_of(m):
    return BITS[m]


def mask_of(els):
    m = 0
    for e in els:
        m |= 1 << e
    return m


def delete(down, n, z):
    """delete label z; labels > z shift down by one (desk1 convention)."""
    return L1.ordinal_sum((), ()) if False else _delete(down, n, z)


def _delete(down, n, z):
    keep = [i for i in range(n) if i != z]
    idx = {v: k for k, v in enumerate(keep)}
    out = []
    for v in keep:
        m = 0
        for i in BITS[down[v]]:
            if i in idx:
                m |= 1 << idx[i]
        out.append(m)
    return tuple(out)


def induced(down, keep):
    idx = {v: k for k, v in enumerate(keep)}
    out = []
    for v in keep:
        m = 0
        for i in BITS[down[v]]:
            if i in idx:
                m |= 1 << idx[i]
        out.append(m)
    return tuple(out)


def is_chain(down, n):
    for x in range(n):
        for y in range(x + 1, n):
            if not ((down[x] >> y) & 1 or (down[y] >> x) & 1):
                return False
    return True


def comparables(down, n):
    lt = [[False] * n for _ in range(n)]
    for y in range(n):
        for x in BITS[down[y]]:
            lt[x][y] = True
    return lt


def incomparable_pairs(down, n):
    lt = comparables(down, n)
    out = []
    for x in range(n):
        for y in range(x + 1, n):
            if not lt[x][y] and not lt[y][x]:
                out.append((x, y))
    return out


# ------------------------------------------------------------------ exact p
def pmat(down, n):
    """(e, cnt) with cnt[x*n+y] = #LEs with x before y.  Exact ints."""
    f = ID.ideal_face2(down, n)
    return f["total"], f["cnt"]


def pfrac(down, n, x, y):
    e, cnt = pmat(down, n)
    return Fraction(cnt[x * n + y], e)


def interior_pairs(down, n, upto=None):
    """list of (x,y,p as (num,den)) interior incomparable pairs, x<y labels."""
    e, cnt = pmat(down, n)
    out = []
    for x in range(n):
        for y in range(x + 1, n):
            c = cnt[x * n + y]
            if c == 0 or c == e:
                continue                      # comparable
            if 3 * c > e and 3 * c < 2 * e:
                out.append((x, y, c, e))
    return out


def interior_free(down, n):
    return not interior_pairs(down, n)


def faces(down, n):
    """(e, list of all pairs with (x,y,num,den,kind)) kind in interior/boundary/comparable."""
    e, cnt = pmat(down, n)
    out = []
    for x in range(n):
        for y in range(x + 1, n):
            c = cnt[x * n + y]
            if c == 0 or c == e:
                out.append((x, y, c, e, "comp"))
            elif 3 * c > e and 3 * c < 2 * e:
                out.append((x, y, c, e, "int"))
            else:
                out.append((x, y, c, e, "bnd"))
    return e, out


# ------------------------------------------------------------------ structure
def two_max(down, n):
    """(a,b) if |Max|==2 (a,b in label order), else None."""
    mx = maximal(down, n)
    if len(mx) != 2:
        return None
    return mx[0], mx[1]


def structure(down, n, a, b):
    """Down-set structure of the |Max|=2 slice, orientation (a,b)."""
    Ia = down[a]          # mask of elements < a, all inside R since a maximal
    Ib = down[b]
    full = (1 << n) - 1
    Rmask = full & ~((1 << a) | (1 << b))
    A = Ia & ~Ib & Rmask
    Bm = Ib & ~Ia & Rmask
    C = Ia & Ib & Rmask
    U = Rmask & ~Ia
    return dict(a=a, b=b, Ia=Ia & Rmask, Ib=Ib & Rmask, A=A, B=Bm, C=C,
                U=U, R=Rmask, m=bin(Rmask).count("1"))


def downsets(down, n):
    """all down-set masks of the poset (ideals), ascending."""
    f = ID.ideal_face2(down, n)
    return f["ideals"]


def order_orient(down, n):
    """Return (a,b,p_ab_num,p_ab_den) with p(a,b) >= 1/2, plus reversal flag."""
    e, cnt = pmat(down, n)
    a, b = two_max(down, n)
    c = cnt[a * n + b]
    if 2 * c >= e:
        return a, b, c, e
    return b, a, e - c, e


# ------------------------------------------------------------------ builders
def chain(n):
    return L1.chain(n)


def antichain(n):
    return tuple(0 for _ in range(n))


def ordinal_sum(d1, d2):
    return L1.ordinal_sum(d1, d2)


def disjoint_union(d1, d2):
    return L1.disjoint_union(d1, d2)


def block_chain(comp):
    return L1.block_chain(comp)


def is_block_chain(down, n):
    return L1.recognize_blocks(down) is not None


def B3():
    """chain2 (+) chain1: {0<1} with 2 incomparable to both."""
    return (0, 1, 0)


def add_max_above(R, Imask):
    """Q = R + maximal a above exactly Imask (a = m)."""
    m = len(R)
    return tuple(R) + (Imask,)


def two_slot(down, n):
    """Q = R + a + b, a=m above Ia, b=m+1 above Ib (both maximal)."""
    m = len(down)
    return tuple(down) + (0, 0)


def build_two_max(Rposet, Ia_mask, Ib_mask):
    m = len(Rposet)
    return tuple(Rposet) + (Ia_mask, Ib_mask)


def as_int_list(down):
    return list(down)


# ------------------------------------------------------------------ census
def load_level(n):
    """unlabeled poset representatives at level n from the desk3 bins."""
    if n == 9:
        path, want = BINS / "desk3-level9-reps.bin", 183231
    elif n == 10:
        path, want = BINS / "desk3-level10-reps.bin", 2567284
    elif n == 8:
        path, want = BINS / "desk3-level8-canon.bin", 16999
    else:
        raise ValueError(n)
    fmt = struct.Struct(f"<{n}H")
    data = path.read_bytes()
    assert len(data) % fmt.size == 0, (len(data), fmt.size)
    out = [fmt.unpack_from(data, i) for i in range(0, len(data), fmt.size)]
    assert len(out) == want, (len(out), want)
    return out


def iter_level(n, chunk=200000):
    """stream level-n representatives (memory-light)."""
    if n == 9:
        path = BINS / "desk3-level9-reps.bin"
    elif n == 10:
        path = BINS / "desk3-level10-reps.bin"
    elif n == 8:
        path = BINS / "desk3-level8-canon.bin"
    else:
        for P in load_level(n):
            yield P
        return
    fmt = struct.Struct(f"<{n}H")
    size = fmt.size
    with open(path, "rb") as fh:
        while True:
            blob = fh.read(size * chunk)
            if not blob:
                break
            for i in range(0, len(blob), size):
                yield fmt.unpack_from(blob, i)


def levels_upto(nmax=8):
    return DL.levels(nmax)


# ------------------------------------------------------------------ io
def save(name, obj):
    p = OUT / name
    json.dump(obj, open(p, "w"), indent=1, default=str)
    return p


def load(name):
    return json.load(open(OUT / name))


class Timer:
    def __init__(self, label=""):
        self.label = label

    def __enter__(self):
        self.t0 = time.time()
        return self

    def __exit__(self, *a):
        print(f"[{self.label}] {time.time()-self.t0:.1f}s", flush=True)
