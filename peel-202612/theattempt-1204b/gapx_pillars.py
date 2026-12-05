"""gapx_pillars.py -- verify the two quantitative pillars of the gap-X proof.

P1 (middle-third, corrected rank laws): every block chain Q with q>=3,
   Q != chain2, has an element x with E[rank(x)]/(q+1) in (1/3, 2/3).
P2 (atom/step bound): for integers q,r>=1 and 1<=k<=q with
   k/(q+1) in [1/4, 3/4], max_j P(t=j) < 1/3, where
   t = #{R-elements before the k-th Q-element} in a uniform shuffle,
   P(t=j) = C(k-1+j,j)C(q-k+r-j,q-k)/C(q+r,q).
"""
import sys, json, os
from fractions import Fraction
from math import comb
sys.path.insert(0, ".")
from gapx_lib import comps_13, bc_rank_laws, bc_size, count_13

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

# ---------------- P1: middle third with CORRECT rank laws ----------------
def mean_ranks(comp):
    q = bc_size(comp); out = []
    for law in bc_rank_laws(comp):
        s = Fraction(0)
        for i in range(q):
            if law[i]: s += Fraction(law[i], 3) * (i + 1)
        out.append(s)
    return out

p1_bad = []; p1_checked = 0
for q in range(3, 31):
    for comp in comps_13(q):
        p1_checked += 1
        M = (Fraction(q + 1, 3), Fraction(2 * (q + 1), 3))
        ms = mean_ranks(comp)
        if not any(M[0] < m / (q + 1) < M[1] for m in ms):
            p1_bad.append((q, comp, [str(m) for m in ms]))
print("P1 middle-third (corrected ranks): block chains=%d violations=%d" % (p1_checked, len(p1_bad)))
for b in p1_bad[:10]: print("   ", b)
rep["P1"] = dict(checked=p1_checked, violations=len(p1_bad), bad=[str(b) for b in p1_bad[:10]])

# ---------------- P2: atom bound ----------------
def atom(k, j, q, r):
    if j < 0 or j > r: return Fraction(0)
    return Fraction(comb(k - 1 + j, j) * comb(q - k + r - j, q - k), comb(q + r, q))

QM = 120; RM = 120
p2_worst = {}
p2_bad = []
for r in range(1, RM + 1):
    w = Fraction(0); arg = None
    for q in range(1, QM + 1):
        for k in range(1, q + 1):
            f = Fraction(k, q + 1)
            if not (Fraction(1, 4) <= f <= Fraction(3, 4)): continue
            mx = max(atom(k, j, q, r) for j in range(r + 1))
            if mx > w: w = mx; arg = (q, k)
    p2_worst[r] = (w, arg)
    if r >= 5 and w >= Fraction(1, 3):
        p2_bad.append((r, str(w), arg))
print("\nP2 atom bound: worst max-atom by r (q,k <= %d):" % QM)
for r in range(1, 13):
    print("   r=%2d  worst=%s  at (q,k)=%s" % (r, p2_worst[r][0], p2_worst[r][1]))
print("   r=20  worst=%s" % (p2_worst[20][0],))
print("   r=50  worst=%s" % (p2_worst[50][0],))
print("   r=120 worst=%s" % (p2_worst[120][0],))
print("P2 violations for r>=5: %d" % len(p2_bad))
for b in p2_bad[:10]: print("   ", b)
rep["P2"] = dict(worst_by_r={str(r): [str(v[0]), v[1]] for r, v in p2_worst.items()},
                 bad=[str(b) for b in p2_bad[:10]], QM=QM, RM=RM)
with open(os.path.join(OUT, "gapx_pillars.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("\nWROTE gapx_pillars.json")
