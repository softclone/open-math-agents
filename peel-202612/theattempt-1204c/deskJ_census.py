#!/usr/bin/env python3
"""deskJ_census.py -- stage 1: build the exhaustive interior-free lists n=1..9
from the FULL unlabeled census, recognize block chains, count tight.
Heavy part is filtering 183231 level-9 reps (~150s, light Python, n<=9)."""
import sys, time, json
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204c")
import deskJ_lib as J

t0 = time.time()
levels = J.all_posets(8)                 # regenerate census levels 1..8
lvl9 = J.load_level(J.BINS / "desk3-level9-reps.bin", 9)
assert len(lvl9) == 183231, len(lvl9)
levels[9] = lvl9
print(f"[census] loaded/regenerated levels 1..9 in {time.time()-t0:.1f}s", flush=True)

A000112 = {1:1,2:2,3:5,4:16,5:63,6:318,7:2045,8:16999,9:183231}
stats = {}
ifree = {}
for n in range(1, 10):
    posets = levels[n]
    assert len(posets) == A000112[n], (n, len(posets))
    ifl = J.interior_free_list(posets, n)
    # every interior-free poset must be a block chain (ground truth n<=12)
    nonbc = []
    tight = 0
    for P in ifl:
        comp = J.recognize(P)
        if comp is None:
            nonbc.append(P)
        if J.is_tight(P, n):
            tight += 1
    stats[str(n)] = {"posets": len(posets), "interior_free": len(ifl),
                     "tight": tight, "non_block_chain": len(nonbc)}
    ifree[str(n)] = [list(P) for P in ifl]
    print(f"[n={n}] posets={len(posets)} interior_free={len(ifl)} "
          f"tight={tight} nonBC={len(nonbc)}", flush=True)

J.save("deskJ_ifree.json", ifree)
J.save("deskJ_results.json", {"census": {"stats": stats,
       "seconds": round(time.time()-t0, 1),
       "supergolden_c": {str(n): stats[str(n)]["interior_free"] for n in range(1,10)}}})
print("[census] saved deskJ_ifree.json + deskJ_results.json", flush=True)
print(json.dumps(stats, indent=0))
