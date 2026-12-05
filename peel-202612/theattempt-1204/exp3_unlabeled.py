#!/usr/bin/env python3
"""Experiment 3 (T3/T5): exhaustive UNLABELED census over ALL posets n=7,8(,9).

For every isomorphism class (canonical augmentation, A000112 gate):
  e(P), width, layer vector (if layered), #interior / #boundary pairs,
  tight?, and membership in the block model {ordinal sums of B1,B3, >=1 B3}.
Records the "all-extreme" dichotomy: all-extreme  <=>  tight or chain?

usage: exp3_unlabeled.py N [outfile]
"""
import sys, json, time
from collections import Counter, defaultdict
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk2_lib as L
import peel_memo as PM
import peel_explore as PE
from fractions import Fraction


def block_model_classes(n):
    """canonical forms of ordinal sums of B1/B3 blocks with >=1 B3"""
    out = {}
    for comp in L.compositions_13(n):
        if 3 not in comp:
            continue
        P = L.block_poset(comp)
        out[PE.canonical(P, n)] = comp
    return out


def main():
    n = int(sys.argv[1])
    t0 = time.time()
    classes = PM.gen_unlabeled(n)
    tgen = time.time() - t0
    print(f"[gen n={n}] classes={len(classes)} ({tgen:.1f}s)", flush=True)
    bm = block_model_classes(n)
    stats = Counter()
    all_extreme_rows = []
    tight_rows = []
    escape_rows = defaultdict(list)
    t1 = time.time()
    for k, (cf, rep) in enumerate(classes.items()):
        tot, P = L.profile(rep, n)
        fair, boundary, interior, tight = L.classify(tot, P)
        w = L.width_of(rep, n) if n <= 8 else None
        all_extreme = not interior
        if w is None:
            # width via Dilworth on the complement (only needed for flagged rows)
            pass
        stats["classes"] += 1
        stats[f"ext{tot}"] += 0
        if all_extreme:
            stats["all_extreme"] += 1
            if w is not None:
                stats[f"all_extreme_width{w}"] += 1
            all_extreme_rows.append((cf, rep, tot, w, tight, len(boundary)))
        if tight:
            stats["tight"] += 1
            stats["tight_in_block_model" if cf in bm else "tight_not_block"] += 1
            tight_rows.append((cf, rep, tot, w))
        else:
            if interior:
                stats["nontight_with_interior"] += 1
                escape_rows[len(interior)].append((rep, tot, len(boundary),
                                                   L.layers_of_layered(rep, n)))
        if (k + 1) % 20000 == 0:
            print(f"  [{k+1}/{len(classes)}] {time.time()-t1:.0f}s", flush=True)
    out = {
        "n": n, "classes": len(classes), "gen_s": round(tgen, 1),
        "stats": dict(stats),
        "all_extreme_widths": {k: v for k, v in stats.items() if k.startswith("all_extreme_width")},
        "all_extreme_rows": [[list(r[1]), r[2], r[3], r[4], r[5]] for r in all_extreme_rows],
        "tight_not_in_block_model": [[list(r[1]), r[2]] for r in all_extreme_rows if r[4] and r[3] is not None and False],
        "interior_hist": {str(k): len(v) for k, v in sorted(escape_rows.items())},
    }
    # tight rows not in block model (explicit)
    bad = [[list(r[1]), r[2]] for r in tight_rows if PE.canonical(r[1], n) not in bm]
    out["tight_not_in_block_model"] = bad
    out["tight_count"] = stats["tight"]
    out["block_model_classes"] = len(bm)
    # escape detail: classes with the minimum nonzero #interior pairs
    mn = min(escape_rows) if escape_rows else None
    out["escape_min_interior"] = mn
    out["escape_rows_min"] = [[list(r[0]), r[1], r[2], r[3]] for r in escape_rows.get(mn, [])]
    print(json.dumps({k: v for k, v in out.items() if not isinstance(v, list)}, indent=1))
    print(f"[n={n}] all_extreme={stats['all_extreme']} tight={stats['tight']} "
          f"block_model={len(bm)} tight_not_block={len(bad)}")
    print(f"[n={n}] interior-pair histogram (n_interior: #classes): {out['interior_hist']}")
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w") as f:
            json.dump(out, f, indent=1)
        print("wrote", sys.argv[2])


if __name__ == "__main__":
    main()
