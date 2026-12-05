"""step_e1_fix.py -- the correct t=1 criterion and its landscape.

a(i,1) = (y/3) * prod_{j=1..r-1}(1 - i/(q+j)),   y = 3 i r/(q+r)
       <= (y/3) * exp(-X1),  X1 = i S1' + (i^2/2) S2'
so  a(i,1) < 1/3  <==  X1 > log y.

log y is transcendental, so the certificate uses a RATIONAL upper bound:
  for y >= 1:  log y = 2*atanh(t), t=(y-1)/(y+1)
               log y <= 2*( t + t^3/3 + t^5/5 + t^7/7 + t^9/(9(1-t^2)) )  =: U(y)
(the tail of  sum t^{2k+1}/(2k+1)  after k=4 is <= t^9/(9(1-t^2))).
  for y < 1: X1 > 0 > log y, nothing to check.

This file measures  margin = X1 - U(y)  and  margin2 = X1 - log y  (float) everywhere.
"""
import json, math, os, sys
from fractions import Fraction
from math import comb, log

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

def slack(q):
    lo = Fraction(1, 3) - Fraction(1, q + 1); hi = Fraction(2, 3) + Fraction(1, q + 1)
    return [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]

def U(y, terms=5):
    """rational upper bound for log y, y >= 1 (atanh series with geometric tail)"""
    t = Fraction(y - 1, y + 1)
    s = sum(t ** (2 * k + 1) / (2 * k + 1) for k in range(terms))
    s += t ** (2 * terms + 1) / ((2 * terms + 1) * (1 - t * t))
    return 2 * s

def X1(i, q, r):
    s1 = sum(Fraction(1, q + j) for j in range(1, r))
    s2 = sum(Fraction(1, (q + j) ** 2) for j in range(1, r))
    return i * s1 + Fraction(i * i, 2) * s2

def y_of(i, q, r):
    return Fraction(3 * i * r, q + r)

print("checking U(y) >= log y for y in a grid (rational U vs float log)")
mx = 0.0
for k in range(1, 400):
    yy = 1 + k * 0.05
    d = float(U(Fraction(yy).limit_denominator(10**6))) - log(yy)
    mx = max(mx, -d) if d < 0 else mx
print("   max (log y - U(y)) =", mx, " (must be <= 0)")

worst = (1e9, None); worst_true = (1e9, None)
tab = []
for r in range(6, 41):
    for q in range(5, 161):
        ii = slack(q)
        for i in ii:
            m = float(X1(i, q, r) - U(y_of(i, q, r))) if y_of(i, q, r) >= 1 else float(X1(i, q, r))
            mt = float(X1(i, q, r)) - log(float(y_of(i, q, r))) if y_of(i, q, r) >= 1 else 1e9
            if m < worst[0]:
                worst = (m, (q, i, r))
            if mt < worst_true[0]:
                worst_true = (mt, (q, i, r))
print("worst margin with rational U : %.5f at (q,i,r)=%s" % (worst[0], worst[1]))
print("worst margin with exact log  : %.5f at (q,i,r)=%s" % (worst_true[0], worst_true[1]))
rep["worst_U"] = dict(m=worst[0], arg=worst[1])
rep["worst_log"] = dict(m=worst_true[0], arg=worst_true[1])

# where does the margin sit as a function of q, at i=i_min, r=6 (the binding line)?
print("\nmargin (rational U) along i=i_min, r=6:")
for q in range(5, 41):
    i = ii = slack(q)[0]
    m = float(X1(i, q, 6) - U(y_of(i, q, 6)))
    print("   q=%3d i=%3d margin=%.5f" % (q, i, m))

# scan larger r at i=i_min for a few q to see monotonicity in r
print("\nmargin vs r at i=i_min, several q:")
for q in (5, 7, 13, 30, 60, 130):
    i = slack(q)[0]
    row = [(r, round(float(X1(i, q, r) - U(y_of(i, q, r))) if y_of(i, q, r) >= 1 else float(X1(i, q, r)), 5))
           for r in (6, 7, 8, 10, 15, 20, 30, 50, 100)]
    print("   q=%3d i=%3d  %s" % (q, i, row))
    rep["q%d" % q] = row

json.dump(rep, open(os.path.join(OUT, "step_e1_fix.json"), "w"), indent=2, default=str)
print("WROTE step_e1_fix.json")
