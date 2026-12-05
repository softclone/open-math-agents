"""gapx_residue.py -- where does the sweep argument close?

For block chain Q (size q) and length r, sweep A works if Q has an element x with
  (i) E[rank_x]/(q+1) in (1/3,2/3)                       [average in middle third]
  (ii) max_j P(t_x=j) < 1/3,  t_x = #R-elements before x  [step bound]
The atom is computed from the actual rank law (mixture) of x.
Sweep B is the mirror (roles swapped).  Report the residue: (q,r) with no working sweep.
"""
import sys, json, os
from fractions import Fraction
from math import comb
sys.path.insert(0, ".")
from gapx_lib import comps_13, bc_rank_laws, bc_size, describe
OUT = os.path.dirname(os.path.abspath(__file__))

def mean_of(law):
    s = Fraction(0)
    for i, w in enumerate(law):
        if w: s += Fraction(w, 3)*(i+1)
    return s

def sweepA_ok(compQ, r):
    """exists x in Q with mean in M and mixture atom max_j < 1/3"""
    q = bc_size(compQ); best = []
    for x, law in enumerate(bc_rank_laws(compQ)):
        mu = mean_of(law)
        if not (Fraction(1,3) < mu/(q+1) < Fraction(2,3)): continue
        den = comb(q+r, q)
        mx = Fraction(0)
        for j in range(r+1):
            s = Fraction(0)
            for k in range(1, q+1):
                if law[k-1]:
                    s += Fraction(law[k-1],3)*Fraction(comb(k-1+j,j)*comb(q-k+r-j,q-k), den)
            if s > mx: mx = s
        best.append((mx, x))
        if mx < Fraction(1,3): return True, (x, mx)
    return False, (best[0] if best else None)

QMAX, RMAX = 20, 60
rows = []
for q in range(1, QMAX+1):
    for compQ in comps_13(q):
        badA = []
        for r in range(1, RMAX+1):
            ok, info = sweepA_ok(compQ, r)
            if not ok: badA.append((r, info))
        if badA:
            rows.append((q, compQ, badA[:6], len(badA)))
print("block chains Q whose sweep A fails for some r<=%d (q<=%d):" % (RMAX, QMAX))
for q, comp, bad, n in rows:
    print("  q=%2d %-24s fails for %d r-values; first: %s" % (q, str(comp), n, bad))
print("\ncount:", len(rows), "of", sum(1 for q in range(1,QMAX+1) for _ in comps_13(q)))
