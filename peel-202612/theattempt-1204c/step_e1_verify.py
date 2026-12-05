"""step_e1_verify.py -- the corrected (and now rigorous) t = 1 certificate.

Criterion (Lemma 4.2 of deskI-STEP-close.md):
    a(i,1;q,r) <= (y/3) exp(-X1),   y = 3 i r/(q+r),  X1 = i S1' + (i^2/2) S2'
    so  a(i,1) < 1/3  <==  X1 > log y.
log y is replaced by the RATIONAL upper bound (atanh series, t = (y-1)/(y+1))
    log y = 2 sum_{k>=0} t^{2k+1}/(2k+1)  <=  2 sum_{k=0}^{4} t^{2k+1}/(2k+1)
                                            + 2 t^{11}/(11 (1-t^2))   =:  U(y).
Only used at r = 6 (where y < 6, so the truncation error is < 0.007).

Faces:
  W1  U(y) >= log y on a grid, and U's truncation error at r = 6
  W2  the criterion X1 > U(y) on the r = 6 line, i = i_min, all q <= Q1 (exact)
  W3  i-monotonicity: X1 - log y non-decreasing in i on the slack range (exact/floats)
  W4  r-monotonicity: X1 - log y non-decreasing in r >= 6
  W5  the q <= 11 enumeration (all r = 6, all i)
  W6  the analytic tail q > 4000: numeric certificate of the chain
"""
import json, math, os, sys
from fractions import Fraction
from math import comb, log

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}
Q1 = int(sys.argv[1]) if len(sys.argv) > 1 else 4000

def slack(q):
    lo = Fraction(1, 3) - Fraction(1, q + 1); hi = Fraction(2, 3) + Fraction(1, q + 1)
    return [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]

def S1(q, r):  return sum(Fraction(1, q + j) for j in range(1, r))
def S2(q, r):  return sum(Fraction(1, (q + j) ** 2) for j in range(1, r))

def X1(i, q, r): return i * S1(q, r) + Fraction(i * i, 2) * S2(q, r)

def U(y, K=5):
    t = Fraction(y - 1, y + 1)
    s = sum(t ** (2 * k + 1) / (2 * k + 1) for k in range(K))
    s += t ** (2 * K + 1) / ((2 * K + 1) * (1 - t * t))
    return 2 * s

def y_of(i, q, r): return Fraction(3 * i * r, q + r)

# ---------------------------------------------------------------- W1
err = 0.0
for k in range(1, 2000):
    yy = 1 + k * 0.01
    d = log(yy) - float(U(Fraction(yy).limit_denominator(10**9)))
    err = max(err, d)
print("W1 max(log y - U(y)) on a grid = %.3e  (<=1e-12 required; U >= log y is proved by the atanh series)"
      % err)
assert err <= 1e-12
# truncation error at r = 6: y = 18 i/(q+6) <= 6
worst_err = 0.0
for q in range(5, 4001):
    i = slack(q)[0]
    yy = y_of(i, q, 6)
    worst_err = max(worst_err, float(U(yy)) - log(float(yy)))
print("W1 max(U - log y) at r=6, i=i_min, q<=%d : %.5f" % (Q1, worst_err))
rep["W1"] = dict(grid_err=err, trunc_at_r6=worst_err)

# ---------------------------------------------------------------- W2
bad = []; worst = (1e9, None)
for q in range(5, Q1 + 1):
    i = slack(q)[0]
    y = y_of(i, q, 6)
    m = float(X1(i, q, 6) - U(y)) if y >= 1 else float(X1(i, q, 6))
    if m < worst[0]:
        worst = (m, (q, i))
    if m <= 0:
        bad.append((q, i, m))
print("W2 criterion at r=6, i=i_min: worst margin %.5f at (q,i)=%s ; violations=%d"
      % (worst[0], worst[1], len(bad)))
rep["W2"] = dict(worst=worst[0], arg=worst[1], violations=len(bad))

# ---------------------------------------------------------------- W3
bad3 = []
for q in range(5, 401):
    ii = slack(q)
    for r in range(6, 31):
        vals = []
        for i in ii:
            y = y_of(i, q, r)
            vals.append(float(X1(i, q, r)) - (log(float(y)) if y >= 1 else -99))
        if any(vals[k + 1] < vals[k] - 1e-12 for k in range(len(vals) - 1)):
            bad3.append((q, r))
print("W3 i-monotonicity of X1 - log y (q<=400, r<=30): violations =", len(bad3), bad3[:5])
rep["W3"] = dict(violations=len(bad3), bad=bad3[:10])

# ---------------------------------------------------------------- W4
bad4 = []
for q in range(5, 301):
    ii = slack(q)
    for i in ii:
        prev = None
        for r in range(6, 61):
            y = y_of(i, q, r)
            v = float(X1(i, q, r)) - (log(float(y)) if y >= 1 else -99)
            if prev is not None and v < prev - 1e-12:
                bad4.append((q, i, r))
            prev = v
print("W4 r-monotonicity of X1 - log y (q<=300, r<=60): violations =", len(bad4), bad4[:5])
rep["W4"] = dict(violations=len(bad4), bad=bad4[:10])

# ---------------------------------------------------------------- W5
bad5 = []; w5 = (1e9, None)
for q in range(5, 12):
    for i in slack(q):
        y = y_of(i, q, 6)
        m = float(X1(i, q, 6) - U(y)) if y >= 1 else float(X1(i, q, 6))
        if m < w5[0]:
            w5 = (m, (q, i))
        if m <= 0:
            bad5.append((q, i, m))
print("W5 q in [5,11], r=6, all i: worst margin %.5f at %s ; violations=%d"
      % (w5[0], w5[1], len(bad5)))
rep["W5"] = dict(worst=w5[0], arg=w5[1], violations=len(bad5))

# ---------------------------------------------------------------- W6 (analytic tail certificate)
# for q > 4000: i0 >= (q-1)/3,  X1 >= i0*5/(q+6) + 5 i0^2/(2(q+1)(q+6)),
# and 18 i0/(q+6) <= 6(q+1)/(q+6) < 6, so it suffices that e^{1.94} > 6.
def exp_lb(x, n=14):     # partial exponential, rational lower bound for e^x (x>=0)
    s = Fraction(0)
    term = Fraction(1)
    for k in range(n):
        s += term
        term = term * x / (k + 1)
    return s
lb = exp_lb(Fraction(19405, 10000))
rhs = Fraction(6)
print("W6 tail certificate: partial exp(1.9405) >= %s = %.6f  > 6 ? %s"
      % (lb, float(lb), lb > rhs))
# and the two lower bounds at q = 4000  (S1' >= 5/(q+6), S2' >= 5/(q+6)^2)
q = 4000; i0 = (q + 1) // 3
b1 = Fraction(i0 * 5, q + 6)
b2 = Fraction(5 * i0 * i0, 2 * (q + 6) ** 2)
print("    at q=4000: i0=%d  i0*5/(q+6) = %.6f ; 5i0^2/(2(q+6)^2) = %.6f ; sum = %.6f"
      % (i0, float(b1), float(b2), float(b1 + b2)))
assert b1 + b2 >= Fraction(19405, 10000)
rep["W6"] = dict(exp_lb=str(lb), exp_lb_float=float(lb), gt6=bool(lb > rhs),
                 q4000_i0=i0, b1=float(b1), b2=float(b2), sum=float(b1 + b2))

json.dump(rep, open(os.path.join(OUT, "step_e1_verify.json"), "w"), indent=2, default=str)
print("WROTE step_e1_verify.json")
