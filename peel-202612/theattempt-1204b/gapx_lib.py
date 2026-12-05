"""gapx_lib.py -- exact machinery for Lemma X (parallel composition of block chains).

Everything exact (integer / Fraction).  GP841: every number in the proof doc is
produced by this file or by gapx_verify.py.

Representation
--------------
A block chain Q is given by a composition comp = (b_1,...,b_k), b_i in {1,3}.
Element order: blocks bottom->top; inside a B3 block the three elements are
local roles 0=p (bottom of the 2-chain), 1=q (top of the 2-chain), 2=r (free).

Rank distributions (Lemma R of desk1)
-------------------------------------
Within a block, a uniform linear extension of the block is used, and blocks are
concatenated (ordinal sum), so rank(x) = prefix_size + local_rank, with
  B1 : local rank 1 (deterministic)
  B3 : p -> 1 ; r -> uniform{1,2,3} ; q -> (1/3 at 2, 2/3 at 3)
All local distributions have denominator 3, so a rank law is an integer vector
of length |Q| with total 3 (units of 1/3).

Cross probability (shuffle/product formula)
-------------------------------------------
For Q ⊔ R with |Q|=q, |R|=r: a uniform linear extension is
  (uniform extension of Q, uniform extension of R, uniform interleaving),
these three choices independent.  Hence for x in Q, y in R,
  Pr[x<y] = sum_{i,j} rho_x(i) sigma_y(j) * g(i,j;q,r)
where g(i,j;q,r) = Pr[the i-th Q-element precedes the j-th R-element in a
uniform interleaving of a q-chain and an r-chain]
  = sum_{h=0}^{j-1} C(i-1+h,h) C(q-i+r-h, r-h) / C(q+r,q)
    (paths from (0,0) to (q,r) whose E-step out of column i-1 has height <= j-1).
"""
from fractions import Fraction
from math import comb

# ---------------------------------------------------------------- block chains

def bc_from_comp(comp):
    """Return (blocks, roles) where blocks = list of (type, [elem ids]),
    roles[e] = (block_index, type, local_role).  Elements numbered bottom->top."""
    blocks = []
    roles = []
    e = 0
    for bi, b in enumerate(comp):
        if b == 1:
            blocks.append((1, [e]))
            roles.append((bi, 1, 0))
            e += 1
        else:
            # local order p=0, q=1, r=2 with p<q
            ids = [e, e + 1, e + 2]
            blocks.append((3, ids))
            roles.append((bi, 3, 0))   # p
            roles.append((bi, 3, 1))   # q
            roles.append((bi, 3, 2))   # r
            e += 3
    return blocks, roles

def bc_size(comp):
    return sum(comp)

def bc_down(comp):
    """Down-set bitmask representation (down[i] = elements strictly below i)."""
    blocks, roles = bc_from_comp(comp)
    n = sum(comp)
    down = [0] * n
    prefix = 0
    for (typ, ids) in blocks:
        if typ == 3:
            p, q, r = ids
            down[q] |= (1 << p)
        for e in ids:
            down[e] |= prefix           # every earlier block is below
        prefix |= sum(1 << e for e in ids)
    return tuple(down)

def bc_rank_laws(comp):
    """rank law of every element: list (per element) of integer vector length n,
    summing to 3 (units of 1/3).  rank law[e][i] = 3*Pr[rank(e)=i+1]."""
    blocks, roles = bc_from_comp(comp)
    n = sum(comp)
    laws = []
    prefix = 0
    for (typ, ids) in blocks:
        if typ == 1:
            law = [0] * n
            law[prefix] = 3                      # rank = prefix+1
            laws.append(law)
        else:
            p, q, r = ids
            # local ranks over the 3 uniform extensions pqr, prq, rpq:
            #   p -> 1,1,2 ; q -> 2,3,3 ; r -> 3,2,1
            lp = [0] * n; lp[prefix] = 2; lp[prefix + 1] = 1
            lq = [0] * n; lq[prefix + 1] = 1; lq[prefix + 2] = 2
            lr = [0] * n; lr[prefix] = 1; lr[prefix + 1] = 1; lr[prefix + 2] = 1
            laws.extend([lp, lq, lr])
        prefix += len(ids)
    return laws

# ---------------------------------------------------------------- shuffle g

_G = {}

def g_num(i, j, q, r):
    """numerator of g(i,j;q,r) over C(q+r,q).  1<=i<=q, 1<=j<=r."""
    key = (i, j, q, r)
    if key in _G:
        return _G[key]
    tot = 0
    for h in range(0, j):
        tot += comb(i - 1 + h, h) * comb(q - i + r - h, r - h)
    _G[key] = tot
    return tot

def g(i, j, q, r):
    return Fraction(g_num(i, j, q, r), comb(q + r, q))

def g_table(q, r):
    return [[g(i + 1, j + 1, q, r) for j in range(r)] for i in range(q)]

# ---------------------------------------------------------------- cross probs

def cross_probs(compQ, compR):
    """Exact Pr[x<y] for every x in Q (rows) and y in R (cols): list of Fractions.
    Returns (probs, q, r) with probs[i][j]."""
    q, r = bc_size(compQ), bc_size(compR)
    lq = bc_rank_laws(compQ)
    lr = bc_rank_laws(compR)
    den = comb(q + r, q)
    # Precompute integer numerators gN[i][j] (denominator den).
    gN = [[g_num(i + 1, j + 1, q, r) for j in range(r)] for i in range(q)]
    out = []
    for x in range(q):
        row = []
        rx = lq[x]
        for y in range(r):
            ry = lr[y]
            s = 0
            # 9*den scaling: Pr = s / (9*den)
            for i in range(q):
                if rx[i] == 0:
                    continue
                gi = gN[i]
                for j in range(r):
                    if ry[j]:
                        s += rx[i] * ry[j] * gi[j]
            row.append(Fraction(s, 9 * den))
        out.append(row)
    return out, q, r

def interior_pairs(probs):
    """all (x,y,pr) with 1/3 < pr < 2/3"""
    out = []
    for x, row in enumerate(probs):
        for y, p in enumerate(row):
            if Fraction(1, 3) < p < Fraction(2, 3):
                out.append((x, y, p))
    return out

# ---------------------------------------------------------------- compositions

def comps_13(n):
    """all compositions of n into parts 1 and 3, bottom->top tuples"""
    if n == 0:
        yield ()
        return
    for first in (1, 3):
        if first <= n:
            for rest in comps_13(n - first):
                yield (first,) + rest

def count_13(n):
    c = [0] * (max(n, 0) + 4)
    c[0] = 1
    for k in range(1, n + 1):
        c[k] = c[k - 1] + (c[k - 3] if k >= 3 else 0)
    return c[n]

# ---------------------------------------------------------------- descriptions

def describe(comp, e):
    """human description of element e of block chain comp"""
    blocks, roles = bc_from_comp(comp)
    bi, typ, role = roles[e]
    names = {0: 'p', 1: 'q', 2: 'r'}
    if typ == 1:
        return "B1[%d]" % bi
    return "B3[%d].%s" % (bi, names[role])

def fmt_comp(comp):
    return "+".join("B1" if b == 1 else "B3" for b in comp)
