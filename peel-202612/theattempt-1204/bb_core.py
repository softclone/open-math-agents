#!/usr/bin/env python3
"""bb_core.py — canonical3: incremental branch-and-bound min-code + twin pruning.

The canonical key is the lex-min ordered relabeled down-tuple over invariant-
block-respecting relabelings.  New labels are assigned in order pos=0..n-1.
Key soundness fact: along a search path, each partial row nd[ni] only GAINS bits
as deeper new labels are assigned (a predecessor assigned later contributes a
HIGHER bit).  So the current prefix (nd[0..pos]) is a componentwise LOWER BOUND
on the final prefix, hence lex-lower-bound.  If that prefix already exceeds the
best complete code's prefix, no completion can beat best -> prune.  This kills
the heavy-tail big-block searches that dominate total census work.

Plus true-twin pruning (prev_twin) and BITS-cache rows.  Verified equal to
peel_memo.canonical by bb_test.py.
"""
import sys
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import opt_core as O
BITS = O.BITS
POPC = O.POPC
_up_masks = O._up_masks


def canonical3(down, n):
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
    for cl in classes:
        seen = {}
        for oi in range(n):
            if dinv[oi] != cl:
                continue
            key = (down[oi], up[oi])
            if key in seen:
                prev_twin[oi] = seen[key]
            seen[key] = oi

    slot_block = []
    for bi, blk in enumerate(blocks):
        slot_block += [bi] * len(blk)
    perm = [-1] * n
    inv = [-1] * n
    used = [False] * n
    nd = [0] * n
    best = None

    def rec(pos):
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
            perm[pos] = oi
            inv[oi] = pos
            used[oi] = True
            # nd[pos]: bits from already-assigned predecessors of oi
            m = 0
            for j in bits[down[oi]]:
                ij = inv[j]
                if ij != -1:
                    m |= 1 << ij
            nd[pos] = m
            # earlier rows gain bit pos where oi is a predecessor
            uoi = up[oi]
            changed = []
            for ni in range(pos):
                if (uoi >> perm[ni]) & 1:
                    nd[ni] |= 1 << pos
                    changed.append(ni)
            # lower-bound prefix prune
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
                rec(pos + 1)
            for ni in changed:
                nd[ni] &= ~(1 << pos)
            nd[pos] = 0
            used[oi] = False
            inv[oi] = -1
            perm[pos] = -1

    rec(0)
    return best


if __name__ == "__main__":
    import pickle, random, time, sys
    sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
    import census_n8_lib as L, peel_memo as PM
    from pathlib import Path
    DATA = Path("C:/Users/user/shop4/data")
    reps = list(pickle.load(open(DATA/"peel-n10-level8.pkl","rb")).values())
    rng = random.Random(841)
    idx = rng.sample(range(len(reps)), 400)
    children = []
    for i in idx:
        children.extend(L.expand_children(reps[i], 8))
    print(f"children={len(children)}", flush=True)
    t0 = time.perf_counter(); mism = 0
    for c in children:
        if canonical3(c, 9) != PM.canonical(c, 9):
            mism += 1
    t_eq = time.perf_counter() - t0
    print(f"equality mismatches={mism} ({t_eq:.2f}s)", flush=True)
    assert mism == 0
    sub = children[:30000]
    t0 = time.perf_counter()
    for c in sub: PM.canonical(c, 9)
    tr = time.perf_counter() - t0
    t0 = time.perf_counter()
    for c in sub: O.canonical2(c, 9)
    t2 = time.perf_counter() - t0
    t0 = time.perf_counter()
    for c in sub: canonical3(c, 9)
    t3 = time.perf_counter() - t0
    print(f"[30k] ref {tr:.3f}s ({tr/len(sub)*1e6:.2f}us) | canon2 {t2:.3f}s "
          f"(x{tr/t2:.2f}) | canon3 {t3:.3f}s (x{tr/t3:.2f})", flush=True)
