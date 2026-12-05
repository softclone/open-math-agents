#!/usr/bin/env python3
"""final_core.py — canonical_opt: hybrid twin-pruning + incremental B&B.

Combines the two complementary levers measured on real data:
  * TRUE-TWIN PRUNING collapses twin classes (s! -> 1).  Dominates the mid-size
    n=12 children (twin blocks): measured x9899 vs reference there.
  * INCREMENTAL BRANCH-AND-BOUND on the ordered down-tuple code collapses the
    big NON-twin blocks (the factorial bomb, ref search space >=1e6, intractable
    for the reference): measured ~34us/call vs ref seconds.  Sound because each
    partial row nd[ni] only gains bits deeper in the path, so the current prefix
    is a lex lower bound on any completion; prune when it exceeds best.

A cheap search-space estimate picks the low-overhead twin-only enumeration for
small searches (Lt <= 48, the common dense case -> minimal per-node cost) and the
B&B enumeration for large searches.  Both share setup and are verified EQUAL to
peel_memo.canonical by verify_final.py on >=100k real children.  GP841.
"""
import sys, math
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import opt_core as O
BITS = O.BITS
POPC = O.POPC
_up_masks = O._up_masks
_FACT = [math.factorial(i) for i in range(13)]


def canonical_opt(down, n):
    if n == 0:
        return ()
    up = _up_masks(down, n)
    dinv = [(POPC[down[i]], POPC[up[i]]) for i in range(n)]
    classes = sorted(set(dinv))
    blocks = [[i for i in range(n) if dinv[i] == cl] for cl in classes]
    bits = BITS

    # all-singleton fast path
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

    # true-twin predecessor + twin-collapsed search space estimate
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
        # ---- low-overhead twin-only enumeration (small search) ----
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

    # ---- incremental B&B (large search / factorial bomb) ----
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


expand2 = O.expand2
