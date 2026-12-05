"""gapx_atom_xsweep.py -- atom bound for the x-sweep (used when r<=5, q large).

For y in R (r<=5) with mean rank in the middle third, atoms of s_y = #{Q below y}:
  P(s_y=k) = sum_j sigma_y(j) C(j-1+k,k)C(r-j+q-k,q-k)/C(q+r,q)
Check max_k P(s_y=k) < 1/3 for all block chains R of size r<=5 and all q>=6.
"""
import sys, json, os
from fractions import Fraction
from math import comb
sys.path.insert(0, ".")
from gapx_lib import comps_13, bc_rank_laws, bc_size, describe
OUT = os.path.dirname(os.path.abspath(__file__))
rep = {"rows": [], "bad": []}

def atoms_sy(compR, y, q):
    r = bc_size(compR); law = bc_rank_laws(compR)[y]
    den = comb(q+r, q)
    out = [Fraction(0)]*(q+1)
    for j in range(r):
        if law[j] == 0: continue
        w = Fraction(law[j], 3)
        for k in range(q+1):
            out[k] += w*Fraction(comb(j+k, k)*comb(r-j-1+q-k, q-k), den)
    return out

QMAX = 60
worst_all = Fraction(0); arg = None
for r in range(1, 6):
    for compR in comps_13(r):
        if r in (1, 2) and compR not in [(1,), (3,)]: pass
        # elements with mean rank in middle third
        for y in range(r):
            law = bc_rank_laws(compR)[y]
            mu = sum(Fraction(law[i], 3)*(i+1) for i in range(r) if law[i])
            if not (Fraction(1, 3) < mu/(r+1) < Fraction(2, 3)): continue
            for q in range(6, QMAX+1):
                a = atoms_sy(compR, y, q)
                mx = max(a)
                if mx > worst_all: worst_all = mx; arg = (compR, describe(compR, y), q, str(mx))
                if mx >= Fraction(1, 3):
                    rep["bad"].append((compR, y, q, str(mx)))
print("x-sweep atoms (r<=5, y middle-third, 6<=q<=%d): worst = %s at %s" %
      (QMAX, worst_all, arg))
print("violations (>=1/3):", len(rep["bad"]))
for b in rep["bad"][:10]: print("   ", b)
# also record worst by r
for r in range(1, 6):
    w = Fraction(0); a0 = None
    for compR in comps_13(r):
        for y in range(r):
            law = bc_rank_laws(compR)[y]
            mu = sum(Fraction(law[i], 3)*(i+1) for i in range(r) if law[i])
            if not (Fraction(1, 3) < mu/(r+1) < Fraction(2, 3)): continue
            for q in range(6, QMAX+1):
                mx = max(atoms_sy(compR, y, q))
                if mx > w: w = mx; a0 = (compR, y, q)
    print("   r=%d worst=%s at %s" % (r, w, a0))
    rep["rows"].append((r, str(w), str(a0)))
with open(os.path.join(OUT, "gapx_atom_xsweep.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE gapx_atom_xsweep.json")
