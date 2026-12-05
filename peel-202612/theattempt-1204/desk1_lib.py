"""Shared library for T1 verification: constructors, block-chain recognizer,
faces.  Independent of shop peel_structure (which is constructor-only)."""
import sys
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as ID
# shop BITS_CACHE is sized for n<=8 (256); extend to n<=12 for Lemma X faces.
if len(ID.BITS_CACHE) < (1 << 12):
    ID.BITS_CACHE = [tuple(i for i in range(m.bit_length()) if (m >> i) & 1)
                     for m in range(1 << 12)]

def chain(n):
    return tuple(((1 << i) - 1) for i in range(n))

def ordinal_sum(dA, dB):
    a = len(dA); fullA = (1 << a) - 1
    return tuple(dA) + tuple((dB[i] << a) | fullA for i in range(len(dB)))

def disjoint_union(dA, dB):
    a = len(dA)
    return tuple(dA) + tuple(dB[i] << a for i in range(len(dB)))

B1 = chain(1)
B3 = disjoint_union(chain(2), chain(1))   # 0<1, 2 free

def block_chain(comp):
    d = ()
    for b in comp:
        d = ordinal_sum(d, B1 if b == 1 else B3)
    return d

def up_masks(down, n):
    up = [0]*n
    for i in range(n):
        d = down[i]
        while d:
            b = d & -d; j = b.bit_length()-1; d ^= b
            up[j] |= (1 << i)
    return up

_BLOCK_CACHE = {}
def _block_table(n):
    if n not in _BLOCK_CACHE:
        import peel_memo as PM, peel_structure as PS
        _BLOCK_CACHE[n] = {PM.canonical(PS.block_poset(c), n): list(c)
                           for c in PS.compositions_13(n)}
    return _BLOCK_CACHE[n]

def recognize_blocks(down):
    """Return block-size list (1/3) bottom->top if down is isomorphic to an
    ordinal sum of B1/B3, else None.  Canonical-form lookup against the
    constructor (independent of the DP tightness face)."""
    n = len(down)
    if n == 0:
        return []
    import peel_memo as PM
    return _block_table(n).get(PM.canonical(down, n))

def faces_from_cnt(total, cnt, n):
    fair, boundary, interior = [], [], []
    delta = Fraction(0)
    for x in range(n):
        for y in range(x+1, n):
            c = cnt[x*n+y]
            if c == 0 or c == total:
                continue
            lo = min(c, total-c)
            if Fraction(lo, total) > delta:
                delta = Fraction(lo, total)
            if total <= 3*c <= 2*total:
                fair.append((x, y, Fraction(c, total)))
                if 3*c == total or 3*c == 2*total:
                    boundary.append((x, y, Fraction(c, total)))
                else:
                    interior.append((x, y, Fraction(c, total)))
    return dict(total=total, fair=fair, boundary=boundary, interior=interior,
                delta=delta, tight=(len(fair) >= 1 and len(interior) == 0))

def dp_faces(down, n):
    f = ID.ideal_face2(down, n)
    return faces_from_cnt(f["total"], f["cnt"], n)

def width(down, n):
    up = up_masks(down, n)
    inc = [[False]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and (((down[i] >> j) & 1) or ((down[j] >> i) & 1)):
                inc[i][j] = True
    best = 0
    for mask in range(1 << n):
        els = [i for i in range(n) if (mask >> i) & 1]
        if all(not inc[i][j] for i in els for j in els if i != j):
            if len(els) > best: best = len(els)
    return best
