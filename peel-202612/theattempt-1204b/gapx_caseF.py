"""gapx_caseF.py -- closes CASE F (Q = chain2, r >= 6) for r >= R0.

For Q = chain2 = {a<b} and R = chain_r, exact:
    Pr[a<y_j] = 1 - (r+1-j)(r+2-j)/((r+1)(r+2)).
This is increasing in j, so the set of ranks j with Pr[a<y_j] in (1/3,2/3) is an
interval.  If that interval contains 5 consecutive integers, then SOME block
window of R (windows tile [1,r], sizes 1 and 3) lies inside it, and every element
of that block has rank law supported in the window, hence
    Pr[a<y] = sum_j sigma_y(j) Pr[a<y_j] in (1/3,2/3).
So CASE F follows for every r whose valid interval has >= 5 integers.
"""
import sys, json, os
from fractions import Fraction
sys.path.insert(0, ".")
OUT = os.path.dirname(os.path.abspath(__file__))

def valid_set(r):
    out = []
    for j in range(1, r+1):
        p = 1 - Fraction((r+1-j)*(r+2-j), (r+1)*(r+2))
        if Fraction(1,3) < p < Fraction(2,3): out.append(j)
    return out

print("r  valid ranks j (Pr[a<y_j] in (1/3,2/3)), count, longest run")
rows = []
for r in range(2, 41):
    V = valid_set(r)
    # longest run of consecutive integers
    best = 0; cur = 0; prev = None
    for j in V:
        cur = cur+1 if (prev is not None and j == prev+1) else 1
        best = max(best, cur); prev = j
    rows.append((r, V, best))
    print("  r=%2d  count=%2d longest_run=%2d  V=%s" % (r, len(V), best, V if r <= 14 else (V[:4]+["..."] if V else [])))
r0 = min(r for r, V, best in rows if best >= 5)
print("\nCASE F closes (window argument) for all r >= %d" % r0)
print("face A covers total size <= 17, i.e. chain2 ⊔ R with r <= 15")
print("residue after this: r in [%d, 14]?" % r0, "-> r0-1 =", r0-1)
with open(os.path.join(OUT, "gapx_caseF.json"), "w") as fh:
    json.dump(dict(r0=r0, rows=[(r, len(V), best) for r, V, best in rows]), fh, indent=1)
