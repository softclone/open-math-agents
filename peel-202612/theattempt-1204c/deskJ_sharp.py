#!/usr/bin/env python3
"""deskJ_sharp.py -- stage 3: sharpness of the residual GAP-PEEL.

PEEL: every interior-free Q with |Max|>=2 has a maximal z with Q-z
interior-free-or-chain.  Direct counterexample search on interior-free Q
(deskJ_lemmas PEEL) = 0.  Here we relax: among ALL posets n<=9 with |Max|>=2
and NO good maximal deletion, what is the MINIMUM number of interior pairs?
If 1, PEEL cannot be weakened to allow even a single interior pair -- the gap
is exactly one interior pair wide.  Full census n<=9 (light Python)."""
import sys, time, json
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204c")
import deskJ_lib as J

t0 = time.time()
levels = J.all_posets(8)
levels[9] = J.load_level(J.BINS / "desk3-level9-reps.bin", 9)

best = None
best_examples = []
hist = {}
cand = 0
for n in range(3, 10):
    for Q in levels[n]:
        up = J.up_masks(Q, n)
        mx = [x for x in range(n) if up[x] == 0]
        if len(mx) < 2:
            continue
        good = False
        for z in mx:
            P = J.delete(Q, n, z)
            if J.is_chain(P, n - 1) or J.interior_free(P, n - 1):
                good = True
                break
        if good:
            continue
        cand += 1
        f = J.faces(Q, n)
        d = len(f["interior"])
        hist[d] = hist.get(d, 0) + 1
        if best is None or d < best:
            best = d
            best_examples = [{"n": n, "down": list(Q), "defect": d,
                              "comp": J.recognize(Q),
                              "interior": [(a, b, str(p)) for a, b, p in f["interior"]]}]
        elif d == best and len(best_examples) < 6:
            best_examples.append({"n": n, "down": list(Q), "defect": d,
                                  "comp": J.recognize(Q)})
    print(f"[sharp n={n}] done cand-so-far={cand} best={best} "
          f"{time.time()-t0:.1f}s", flush=True)

res = {"GAP_PEEL_sharpness": {
    "scope": "all posets n=3..9, |Max|>=2, no good maximal deletion",
    "candidates": cand, "min_interior_defect": best,
    "defect_histogram": {str(k): hist[k] for k in sorted(hist)},
    "min_examples": best_examples,
    "seconds": round(time.time() - t0, 1)}}
J.save("deskJ_results.json", res)
print(json.dumps(res, indent=1), flush=True)
