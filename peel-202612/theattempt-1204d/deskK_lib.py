#!/usr/bin/env python3
"""deskK_lib.py -- shared library for the GAP-PEEL desk (theattempt-1204d).

Representation (matches deskJ_lib on disk): a poset on n labelled points is a
tuple `down` of n ints, down[x] = bitmask of elements strictly below x.

Reuses (read-only): deskJ_lib / desk1_lib / deskF_lib / desk3_orbit / ideal_dp.
ALL numbers computed in code (GP841).  Light Python only: n<=9 rigs.
Writes ONLY to theattempt-1204d/.
"""
import sys, json, struct, time, os
from fractions import Fraction
from pathlib import Path
from itertools import combinations, permutations

HERE = Path(__file__).resolve().parent
SHOP = HERE.parent.parent
sys.path.insert(0, str(SHOP / "scripts"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204b"))
sys.path.insert(0, str(SHOP / "data" / "theattempt-1204c"))
import deskJ_lib as J
import desk1_lib as L
import deskF_lib as F
import ideal_dp as ID

OUT = HERE
BINS = J.BINS

# ---------------------------------------------------------------- basics
def maximal(down, n):  return J.maximal(down, n)
def minimal(down, n):  return J.minimal(down, n)
def delete(down, n, z): return J.delete(down, n, z)
def is_chain(down, n): return J.is_chain(down, n)
def faces(down, n):    return J.faces(down, n)
def interior_pairs(down, n): return faces(down, n)["interior"]
def interior_free(down, n):  return J.interior_free(down, n)
def recognize(down):   return J.recognize(down)
def prob_matrix(down, n): return J.prob_matrix(down, n)
def prec_order(down, n):  return J.prec_order(down, n)
def canonical_zstar(down, n): return J.canonical_zstar(down, n)
def width(down, n):    return L.width(down, n)
def up_masks(down, n): return L.up_masks(down, n)

def height(down, n):
    """longest chain length (number of elements)."""
    memo = {}
    def h(x):
        if x in memo: return memo[x]
        d = down[x]; best = 0
        while d:
            b = d & -d; j = b.bit_length() - 1; d ^= b
            best = max(best, h(j))
        memo[x] = best + 1
        return memo[x]
    return max((h(x) for x in range(n)), default=0)

def restrict(down, keep):
    """induced subposet on the kept label list (order preserved)."""
    idx = {v: k for k, v in enumerate(keep)}
    out = []
    for v in keep:
        m = 0; d = down[v]
        while d:
            b = d & -d; j = b.bit_length() - 1; d ^= b
            if j in idx: m |= 1 << idx[j]
        out.append(m)
    return tuple(out)

def induced(down, S):
    return restrict(down, sorted(S))

def comparable(down, n):
    return [[bool((down[x] >> y) & 1) or bool((down[y] >> x) & 1)
             for y in range(n)] for x in range(n)]

def down_ideal(down, z): return down[z]
def up_ideal(down, n, z): return up_masks(down, n)[z]

def max_deletions(down, n):
    return [(z, delete(down, n, z)) for z in maximal(down, n)]

def min_deletions(down, n):
    return [(z, delete(down, n, z)) for z in minimal(down, n)]

def good_max_deletions(down, n):
    """maximal z with Q-z interior-free or a chain."""
    out = []
    for z, dz in max_deletions(down, n):
        if is_chain(dz, n - 1) or interior_free(dz, n - 1):
            out.append(z)
    return out

def good_min_deletions(down, n):
    out = []
    for z, dz in min_deletions(down, n):
        if is_chain(dz, n - 1) or interior_free(dz, n - 1):
            out.append(z)
    return out

def aut_count(down, n):
    return F.aut_count_brute(down, n)

def aut_perms(down, n):
    import desk3_orbit as O
    return O.aut_perms(down, n)

def canon(down, n):
    """complete canonical invariant under relabeling, n<=9 light.
    min over pins of desk3_orbit.canon_pinned (a complete marked invariant);
    the min over all pins is a complete unmarked invariant."""
    import desk3_orbit as O
    if n == 0: return ()
    return min(O.canon_pinned(down, n, z) for z in range(n))

def iso(d1, n1, d2, n2):
    return n1 == n2 and canon(d1, n1) == canon(d2, n2)

def parallel_sum(d1, n1, d2, n2):
    """disjoint union (parallel sum) of two down-mask posets."""
    return tuple(d1) + tuple(x << n1 for x in d2)

# ---------------------------------------------------------------- N / SP
N_DOWN = (0, 5, 0, 4)   # 0<1, 2<1, 2<3, 0<2  (desk1 convention a<b>c<d, a<c)

def _relabel4(down, perm):
    # perm: new_label -> old_label
    out = [0] * 4
    for i in range(4):
        m = 0
        for j in range(4):
            if (down[perm[j]] >> perm[i]) & 1:
                m |= 1 << j
        out[i] = m
    return tuple(out)

N_ORBIT = sorted({_relabel4(N_DOWN, p) for p in permutations(range(4))})
N_ORBIT_SET = set(N_ORBIT)

def has_induced_N(down, n):
    if n < 4: return False
    for S in combinations(range(n), 4):
        if induced(down, S) in N_ORBIT_SET:
            return True
    return False

def is_SP(down, n):
    """N-free recognition (exact, via induced-N scan; n<=9 light)."""
    return not has_induced_N(down, n)

def components(down, n):
    """connected components of the comparability graph, as sorted label lists."""
    comp = comparable(down, n)
    seen = [False] * n; out = []
    for s in range(n):
        if seen[s]: continue
        stack = [s]; seen[s] = True; c = []
        while stack:
            u = stack.pop(); c.append(u)
            for v in range(n):
                if comp[u][v] and not seen[v]:
                    seen[v] = True; stack.append(v)
        out.append(sorted(c))
    return out

def series_split(down, n):
    """find a proper nonempty I with everything in I below everything outside
    => Q = I (+) (Q\\I).  Returns (I, C) or None."""
    for mask in range(1, (1 << n) - 1):   # proper nonempty I, nonempty C
        I = [i for i in range(n) if (mask >> i) & 1]
        C = [i for i in range(n) if not ((mask >> i) & 1)]
        if all((down[j] >> i) & 1 for i in I for j in C):
            return I, C
    return None

# ---------------------------------------------------------------- F1 faces
def adjacent_incomparable(down, n, order=None, p=None):
    """pairs (x,y,p) adjacent in the F1 order with x || y (x before y)."""
    if order is None: order = prec_order(down, n)
    if order is None: return None
    if p is None: _, p = prob_matrix(down, n)
    out = []
    for k in range(n - 1):
        x, y = order[k], order[k + 1]
        if not ((down[y] >> x) & 1) and not ((down[x] >> y) & 1):
            out.append((x, y, p[x][y]))
    return out

def fair_components(down, n, order=None, p=None):
    """graph on F1 positions with edges = adjacent incomparable pairs.
    Returns list of components (lists of positions); runs of consecutive
    fair edges merge into one component."""
    if order is None: order = prec_order(down, n)
    adj = adjacent_incomparable(down, n, order, p)
    if adj is None: return None
    pos = {x: k for k, x in enumerate(order)}
    edges = {pos[x] for x, y, _ in adj}   # edge k joins positions k, k+1
    comps = []; k = 0
    while k < n:
        if k in edges:
            run = [k, k + 1]
            while k + 1 in edges:
                k += 1; run.append(k + 1)
            comps.append(run)
            k = run[-1] + 1
        else:
            comps.append([k]); k += 1
    return comps

# ---------------------------------------------------------------- deletion reweighting
def reweight_identity(down, n, z):
    """Exact deletion-reweighting identity for maximal z, P = Q-z:
        p_Q(x,y) = lam * p_P(x,y) + (1-lam) * mu(x,y),
        lam = e(P)/e(Q) = Pr[z last],  mu = Pr_Q[x<y | z not last].
    Enumerates extensions of P (m = n-1 <= 8) with insertion-slot weights.
    Returns dict; asserts the identity for every incomparable-in-P pair."""
    assert z in maximal(down, n)
    keep = [i for i in range(n) if i != z]
    m = n - 1
    P = delete(down, n, z)
    eQ = faces(down, n)["total"]
    eP = faces(P, m)["total"]
    lam = Fraction(eP, eQ)
    _, pQ = prob_matrix(down, n)
    _, pP = prob_matrix(P, m)
    downz = [keep.index(i) for i in range(n) if (down[z] >> i) & 1]
    downset = set(downz)
    cnt_nl = [[0] * m for _ in range(m)]
    tot_w = 0
    for perm in permutations(range(m)):
        pos = [0] * m
        for k, x in enumerate(perm): pos[x] = k
        if any(pos[i] > pos[j] for i in range(m) for j in range(m)
               if (P[j] >> i) & 1):
            continue
        lastdown = max((pos[i] for i in downset), default=-1)
        w = m - lastdown          # valid slots incl. the z-last slot
        tot_w += w
        wnl = w - 1               # slots with z NOT last (final slot excluded)
        for a in range(m):
            for b in range(m):
                if pos[a] < pos[b]:
                    cnt_nl[a][b] += wnl
    assert tot_w == eQ, (tot_w, eQ)
    out = {"lam": lam, "eQ": eQ, "eP": eP, "pairs": {}}
    for a in range(m):
        for b in range(m):
            if not ((P[b] >> a) & 1) and not ((P[a] >> b) & 1):
                x, y = keep[a], keep[b]
                mu = Fraction(cnt_nl[a][b], eQ - eP) if eQ > eP else None
                out["pairs"][(x, y)] = (pQ[x][y], pP[a][b], mu)
                if mu is not None:
                    assert pQ[x][y] == lam * pP[a][b] + (1 - lam) * mu
    return out

# ---------------------------------------------------------------- census
def load_ifree():
    return {int(k): [tuple(P) for P in v]
            for k, v in json.load(open(J.OUT / "deskJ_ifree.json")).items()}

def census_levels(nmax=8, cache=True):
    """full unlabeled census levels 1..nmax (desk3_orbit regeneration)."""
    cdir = OUT / "census_cache"
    cdir.mkdir(exist_ok=True)
    levels = {}
    todo = []
    for n in range(1, nmax + 1):
        p = cdir / f"level{n}.json"
        if cache and p.exists():
            levels[n] = [tuple(x) for x in json.load(open(p))]
        else:
            todo.append(n)
    if todo:
        t0 = time.time()
        fresh = J.all_posets(max(todo))
        for n in todo:
            levels[n] = fresh[n]
            if cache:
                json.dump([list(x) for x in fresh[n]], open(cdir / f"level{n}.json", "w"))
        print(f"[census] regenerated levels {todo} in {time.time()-t0:.1f}s", flush=True)
    return levels

def load_level9():
    lv = J.load_level(BINS / "desk3-level9-reps.bin", 9)
    assert len(lv) == 183231, len(lv)
    return lv

def all_reps(nmax=9):
    levels = census_levels(min(nmax, 8))
    if nmax >= 9: levels[9] = load_level9()
    return levels

def save(name, obj):
    p = OUT / name
    json.dump(obj, open(p, "w"), indent=1, default=str)
    return p
