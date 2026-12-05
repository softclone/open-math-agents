"""step_theorem_check.py -- face V16: brute force of Theorem STEP, every t.

No structural lemma is used: for every q in [5,QMAX], r in [6,RMAX], every i in the
slack range and EVERY t in [0,r] we test 3*num < den with integers.
Writes step_theorem_check.json.
"""
import json, os, sys
from math import comb

OUT = os.path.dirname(os.path.abspath(__file__))
QMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 60
RMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 40

bad = []
n = 0
wr = (0.0, None)
wnum = (0, 1)
for q in range(5, QMAX + 1):
    ii = [i for i in range(1, q + 1) if 3 * i > (q + 1) - 3 and 3 * i < 2 * (q + 1) + 3]
    for r in range(6, RMAX + 1):
        den = comb(q + r, q)
        for i in ii:
            for t in range(r + 1):
                num = comb(i - 1 + t, t) * comb(q - i + r - t, q - i)
                n += 1
                if 3 * num >= den:
                    bad.append((q, i, r, t, num, den))
                if num / den > wr[0]:
                    wr = (num / den, (q, i, r, t))
                    wnum = (num, den)
print("V16 brute force of Theorem STEP: q<=%d, r<=%d, all i in slack, all t" % (QMAX, RMAX))
print("   atoms checked = %d ; violations (3*num >= den) = %d" % (n, len(bad)))
print("   worst atom = %d/%d = %.6f at (q,i,r,t)=%s" % (wnum[0], wnum[1], wr[0], wr[1]))
if bad:
    print("   first bad:", bad[:5])
json.dump(dict(QMAX=QMAX, RMAX=RMAX, atoms=n, violations=len(bad),
               worst="%d/%d" % (wnum[0], wnum[1]), worst_float=wr[0], arg=wr[1], bad=bad[:10]),
          open(os.path.join(OUT, "step_theorem_check.json"), "w"), indent=2)
print("WROTE step_theorem_check.json")
