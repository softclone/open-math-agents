"""gapx_dp_high.py -- shop ideal-DP cross-check of the shuffle formula at n = 15..17."""
import sys, json, os, random
from fractions import Fraction
from math import comb
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
sys.path.insert(0, ".")
import ideal_dp as ID
if len(ID.BITS_CACHE) < (1 << 18):
    ID.BITS_CACHE = [tuple(i for i in range(m.bit_length()) if (m >> i) & 1)
                     for m in range(1 << 18)]
from desk1_lib import disjoint_union, dp_faces
from gapx_lib import bc_down, cross_probs, comps_13, bc_size
OUT = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(424242)
rows=[]
for n in (15, 16, 17):
    pairs=[]
    for q in range(3, n-2):
        r = n-q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                pairs.append((cQ,cR))
    samp = rng.sample(pairs, min(4, len(pairs)))
    for cQ,cR in samp:
        q,r = bc_size(cQ), bc_size(cR)
        P = disjoint_union(bc_down(cQ), bc_down(cR))
        f = ID.ideal_face2(P, n)
        M,_,_ = cross_probs(cQ,cR)
        bad = sum(1 for x in range(q) for y in range(r)
                  if Fraction(f["cnt"][x*n+q+y], f["total"]) != M[x][y])
        rows.append((n, q, r, f["total"], bad))
        print("  n=%d q=%2d r=%2d  e=%d  cross-entry mismatches=%d" % (n,q,r,f["total"],bad))
print("total mismatches:", sum(b for *_, b in rows))
with open(os.path.join(OUT,"gapx_dp_high.json"),"w") as fh:
    json.dump(dict(rows=rows,total_mismatch=sum(b for *_,b in rows)),fh,indent=1)
