#!/usr/bin/env python3
"""opt_core.py — optimized census hot core (pure-Python stdlib deployable floor).

Complementary to the parallel desk's peel_memo.canonical / census_n8_lib
.expand_children (snapshotted in ref_snapshot/).  Verified EQUAL to those
references by verify.py on >=100k real level-8->9 children (GP841).

canonical2(down, n): same min-code (ordered relabeled down-mask tuple, newlabels
  laid out block-by-block in sorted (|down|,|up|) order) as peel_memo.canonical,
  with three SOUND accelerations the reference lacks:
  (1) TRUE-TWIN PRUNING.  Old labels oi,oj are true twins iff down[oi]==down[oj]
      AND up[oi]==up[oj].  Twins are interchangeable under relabeling (they occur
      together in every down-mask, so swapping their new labels leaves every
      relabeled row invariant).  Hence the min is unchanged if twins are assigned
      new labels in increasing old-label order.  We enforce: candidate oi is
      skipped unless its immediate-smaller twin prev_twin[oi] is already used.
      Inductively this explores exactly one ordering per twin class -> a twin
      class of size s collapses from s! leaves to 1.  Antichain-like blocks (the
      sparse-region factorial bomb at n=12) collapse entirely.
  (2) BITS-cache leaf code: no per-bit .bit_length() in the hot leaf.
  (3) all-singleton fast path: when every invariant block has size 1 there is
      exactly one block-respecting relabeling -> compute it directly, no search.

expand2(down_tuple, k): same child SET as census_n8_lib.expand_children (correct
  induced-subposet rule: child = down+(dd,), dd an ideal, U an upset,
  dd subset of inter(U)=AND_{i in U} down[i]; new label k gets down=dd and
  k->i for i in U).  Acceleration: HYBRID pair enumeration — for each upset U
  walk only the ideal submasks of inter(U) (O(1) ideal-table lookup) instead of
  the full |ideals| x |upsets| cross product.  For sparse/antichain parents this
  is ~2^(k+1) vs 4^k pair tests.  Ideal table uses the CORRECT direct test (the
  lowest-bit DP ok[m]=ok[m^low]&(down[i]⊆m^low) is WRONG: P:0->1, m={0,1} is an
  ideal but m^low={1} is not).

Self-contained caches (no dependency on the moving census_n8_lib at import).
"""
import sys, math
sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as _D

BITS = _D.BITS_CACHE
if len(BITS) < 4096:
    BITS.extend(tuple(_D.bits(m)) for m in range(len(BITS), 4096))
POPC = [0] * 4096
for _m in range(1, 4096):
    POPC[_m] = POPC[_m >> 1] + (_m & 1)
_FACT = [math.factorial(i) for i in range(13)]


def _up_masks(down, n):
    up = [0] * n
    for i in range(n):
        for j in BITS[down[i]]:
            up[j] |= 1 << i
    return up


# ---------------------------------------------------------------------------
# canonical2
# ---------------------------------------------------------------------------
def canonical2(down, n):
    if n == 0:
        return ()
    up = _up_masks(down, n)
    dinv = [(POPC[down[i]], POPC[up[i]]) for i in range(n)]
    classes = sorted(set(dinv))
    blocks = [[i for i in range(n) if dinv[i] == cl] for cl in classes]
    bits = BITS

    # (3) all-singleton fast path: unique block-respecting relabeling
    if all(len(b) == 1 for b in blocks):
        perm = [b[0] for b in blocks]          # newlabel -> oldlabel
        inv = [0] * n
        for ni, oi in enumerate(perm):
            inv[oi] = ni
        nd = [0] * n
        for ni in range(n):
            m = 0
            for j in bits[down[perm[ni]]]:
                m |= 1 << inv[j]
            nd[ni] = m
        return tuple(nd)

    # (1) true-twin predecessor: largest oj<oi with identical down AND up
    prev_twin = [-1] * n
    for cl in classes:
        seen = {}
        for oi in range(n):
            if dinv[oi] != cl:
                continue
            key = (down[oi], up[oi])
            if key in seen:
                prev_twin[oi] = seen[key]      # immediate smaller twin
            seen[key] = oi

    slot_block = []
    for bi, blk in enumerate(blocks):
        slot_block += [bi] * len(blk)
    perm = [-1] * n
    inv = [-1] * n
    used = [False] * n
    best = None

    def rec(pos):
        nonlocal best
        if pos == n:
            nd = [0] * n
            for ni in range(n):
                m = 0
                for j in bits[down[perm[ni]]]:
                    m |= 1 << inv[j]
                nd[ni] = m
            code = tuple(nd)
            if best is None or code < best:
                best = code
            return
        for oi in blocks[slot_block[pos]]:
            if used[oi]:
                continue
            pt = prev_twin[oi]
            if pt != -1 and not used[pt]:
                continue                       # twin: smaller twin must go first
            perm[pos] = oi
            inv[oi] = pos
            used[oi] = True
            rec(pos + 1)
            used[oi] = False
            inv[oi] = -1
            perm[pos] = -1

    rec(0)
    return best


# ---------------------------------------------------------------------------
# canonical_opt — RECOMMENDED: hybrid twin-pruning + incremental branch & bound
# ---------------------------------------------------------------------------
def canonical_opt(down, n):
    """Min-code identical to canonical2/peel_memo.canonical, fastest variant.

    Adds INCREMENTAL BRANCH-AND-BOUND on top of twin-pruning for large searches:
    along a path each partial row nd[ni] only GAINS bits as deeper new labels are
    assigned, so the current prefix is a componentwise (hence lexicographic) LOWER
    BOUND on any completion -> prune the subtree once the prefix exceeds `best`.
    This collapses the big NON-twin invariant blocks (the n=12 factorial bomb the
    reference cannot finish).  A cheap twin-collapsed search-space estimate Lt
    selects the low-overhead twin-only enumeration for small searches (Lt<=48,
    the common dense case) and B&B for large ones.  Measured (verify_final.py):
    EQUAL to reference on 110,076 real children; n=12 large-block x4672.
    """
    if n == 0:
        return ()
    up = _up_masks(down, n)
    dinv = [(POPC[down[i]], POPC[up[i]]) for i in range(n)]
    classes = sorted(set(dinv))
    blocks = [[i for i in range(n) if dinv[i] == cl] for cl in classes]
    bits = BITS

    if all(len(b) == 1 for b in blocks):
        perm = [b[0] for b in blocks]
        inv = [0] * n
        for ni, oi in enumerate(perm):
            inv[oi] = ni
        nd = [0] * n
        for ni in range(n):
            m = 0
            for j in bits[down[perm[ni]]]:
                m |= 1 << inv[j]
            nd[ni] = m
        return tuple(nd)

    prev_twin = [-1] * n
    Lt = 1
    for cl in classes:
        seen = {}
        cnt = 0
        for oi in range(n):
            if dinv[oi] != cl:
                continue
            key = (down[oi], up[oi])
            if key in seen:
                prev_twin[oi] = seen[key]
            else:
                cnt += 1
            seen[key] = oi
        Lt *= _FACT[cnt] if cnt < 13 else math.factorial(cnt)

    slot_block = []
    for bi, blk in enumerate(blocks):
        slot_block += [bi] * len(blk)
    perm = [-1] * n
    inv = [-1] * n
    used = [False] * n
    best = None

    if Lt <= 48:
        def rec(pos):
            nonlocal best
            if pos == n:
                nd = [0] * n
                for ni in range(n):
                    m = 0
                    for j in bits[down[perm[ni]]]:
                        m |= 1 << inv[j]
                    nd[ni] = m
                code = tuple(nd)
                if best is None or code < best:
                    best = code
                return
            for oi in blocks[slot_block[pos]]:
                if used[oi]:
                    continue
                pt = prev_twin[oi]
                if pt != -1 and not used[pt]:
                    continue
                perm[pos] = oi; inv[oi] = pos; used[oi] = True
                rec(pos + 1)
                used[oi] = False; inv[oi] = -1; perm[pos] = -1
        rec(0)
        return best

    nd = [0] * n

    def recbb(pos):
        nonlocal best
        if pos == n:
            code = tuple(nd)
            if best is None or code < best:
                best = code
            return
        for oi in blocks[slot_block[pos]]:
            if used[oi]:
                continue
            pt = prev_twin[oi]
            if pt != -1 and not used[pt]:
                continue
            perm[pos] = oi; inv[oi] = pos; used[oi] = True
            m = 0
            for j in bits[down[oi]]:
                ij = inv[j]
                if ij != -1:
                    m |= 1 << ij
            nd[pos] = m
            uoi = up[oi]
            changed = []
            for ni in range(pos):
                if (uoi >> perm[ni]) & 1:
                    nd[ni] |= 1 << pos
                    changed.append(ni)
            prune = False
            if best is not None:
                for ni in range(pos + 1):
                    a = nd[ni]; b = best[ni]
                    if a < b:
                        break
                    if a > b:
                        prune = True
                        break
            if not prune:
                recbb(pos + 1)
            for ni in changed:
                nd[ni] &= ~(1 << pos)
            nd[pos] = 0
            used[oi] = False; inv[oi] = -1; perm[pos] = -1
    recbb(0)
    return best


# ---------------------------------------------------------------------------
# expand2
# ---------------------------------------------------------------------------
def _ideal_table(down, k):
    """ok[m]=1 iff m is an ideal (down-closed).  Correct direct test."""
    size = 1 << k
    ok = bytearray(size)
    ok[0] = 1
    bits = BITS
    for m in range(1, size):
        good = 1
        for i in bits[m]:
            if down[i] & ~m:
                good = 0
                break
        ok[m] = good
    return ok


def expand2(down_tuple, k):
    """Yield child down-tuples (length k+1).  Same SET as expand_children."""
    full = (1 << k) - 1
    bitk = 1 << k
    down = tuple(down_tuple)
    up = _up_masks(down, k)
    ok_ideal = _ideal_table(down, k)
    bits = BITS
    for U in range(1 << k):
        ok = True
        inter = full
        for i in bits[U]:
            if up[i] & ~U:
                ok = False
                break
            inter &= down[i]
        if not ok:
            continue
        d = inter
        while True:
            if ok_ideal[d]:
                nd = list(down)
                nd.append(d)
                for i in bits[U]:
                    nd[i] |= bitk
                yield tuple(nd)
            if d == 0:
                break
            d = (d - 1) & inter


# ---------------------------------------------------------------------------
# self-test against the snapshotted reference on a small real sample
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import pickle, random, time
    sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
    import census_n8_lib as L
    import peel_memo as PM
    from pathlib import Path
    DATA = Path("C:/Users/user/shop4/data")
    with open(DATA / "peel-n10-level8.pkl", "rb") as f:
        l8 = pickle.load(f)
    reps = list(l8.values())
    rng = random.Random(841)
    idx = sorted(rng.sample(range(len(reps)), 200))
    for i in idx[:60]:
        a = set(L.expand_children(reps[i], 8))
        b = set(expand2(reps[i], 8))
        assert a == b, (i, len(a), len(b))
    children = []
    for i in idx:
        for c in L.expand_children(reps[i], 8):
            children.append(c)
    t0 = time.time()
    for c in children:
        ref = PM.canonical(c, 9)
        assert canonical2(c, 9) == ref
        assert canonical_opt(c, 9) == ref
    t = time.time() - t0
    print(f"self-test OK: {len(children)} children canonical2==canonical_opt==canonical "
          f"({t:.2f}s); expand2 set-equal on 60 parents")
