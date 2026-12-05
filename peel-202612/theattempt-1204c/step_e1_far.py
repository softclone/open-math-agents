"""step_e1_far.py -- face W7: far-field sanity check of the t = 1 criterion.

Floats only (the rigorous certificates are W2 for 5 <= q <= 4000 and W6 for q > 4000);
this face is a wide sanity scan over q up to 1e6, r up to 1e5.
"""
import json, os, random
from math import fsum

OUT = os.path.dirname(os.path.abspath(__file__))


def slack(q):
    lo, hi = 1 / 3 - 1 / (q + 1), 2 / 3 + 1 / (q + 1)
    return [i for i in range(1, q + 1) if lo < i / (q + 1) < hi]


def X1f(i, q, r):
    s1 = fsum(1.0 / (q + j) for j in range(1, r))
    s2 = fsum(1.0 / (q + j) ** 2 for j in range(1, r))
    return i * s1 + 0.5 * i * i * s2


def Uf(y, K=5):
    t = (y - 1) / (y + 1)
    s = sum(t ** (2 * k + 1) / (2 * k + 1) for k in range(K))
    s += t ** (2 * K + 1) / ((2 * K + 1) * (1 - t * t))
    return 2 * s


random.seed(11)
cases = []
for q in (5, 6, 7, 13, 29, 30, 60, 130, 400, 1000, 5000, 20000, 100000, 1000000):
    for r in (6, 7, 10, 20, 60, 200, 1000, 5000, 20000, 100000):
        cases.append((q, r))
for _ in range(30):
    cases.append((random.randint(5, 10 ** 6), random.randint(6, 10 ** 5)))

worst = (1e9, None)
for (q, r) in cases:
    ii = slack(q)
    for i in (ii[0], ii[len(ii) // 2], ii[-1]):
        y = 3.0 * i * r / (q + r)
        m = X1f(i, q, r) - (Uf(y) if y >= 1 else -99)
        if m < worst[0]:
            worst = (m, (q, i, r))

print("W7 far field: %d cases, worst margin = %.5f at (q,i,r)=%s" % (len(cases), worst[0], worst[1]))
json.dump(dict(cases=len(cases), worst=worst[0], arg=worst[1]),
          open(os.path.join(OUT, "step_e1_far.json"), "w"), indent=2)
print("WROTE step_e1_far.json")
