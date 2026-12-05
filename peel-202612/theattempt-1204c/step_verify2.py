"""step_verify2.py -- faces V10-V15 (the closing arguments of deskI).

V4c  max atom restricted to the theorem's range q>=5 (mode formula)
V10  E0/E1 criteria far outside the verified box (float harmonic sums), incl. huge q,r
V11  q=3,4: exactness of the gap-identity bounds for the B3 free element
V12  window-in-slack-range: every block window whose middle rank is interior lies in the slack range
V13  the two structural lemmas E1a (monotone in r) and E1b (minimised at i_min): polynomial
     inequalities checked exactly, plus a numeric sweep
V14  sharpness: a(i,2;q,6) -> 80/243 as q -> infinity with i/(q+1) -> 1/3
V15  the middle-case constant: max_{2<=t<=r-2} M(r,2) = 80/243 < 1/3 (exact rationals)
"""
import json, math, os, sys
from fractions import Fraction
from math import comb

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}
QR = int(sys.argv[1]) if len(sys.argv) > 1 else 130

def atom(i, t, q, r):
    return Fraction(comb(i - 1 + t, t) * comb(q - i + r - t, q - i), comb(q + r, q))

def slack(q):
    lo = Fraction(1, 3) - Fraction(1, q + 1)
    hi = Fraction(2, 3) + Fraction(1, q + 1)
    return [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]

def mode_t(i, q, r):
    num = i * (r + 1) - r - q
    if num <= 0:
        return 0
    return min(r, -((-num) // (q - 1)))

def M(r, t):
    if t == 0 or t == r:
        return Fraction(1)
    return Fraction(comb(r, t)) * Fraction(t, r) ** t * Fraction(r - t, r) ** (r - t)

# ---------------------------------------------------------------- V4c
worst = Fraction(0); arg = None; cnt = 0
for q in range(5, QR + 1):
    for r in range(6, QR + 1):
        for i in slack(q):
            t0 = mode_t(i, q, r)
            v = atom(i, t0, q, r); cnt += 1
            if v > worst:
                worst = v; arg = (q, i, r, t0)
print("V4c max atom, q in [5,%d], r in [6,%d]: %s = %.6f at %s  (%d atoms)"
      % (QR, QR, worst, float(worst), arg, cnt))
rep["V4c_max_q_ge_5"] = dict(worst=str(worst), float=float(worst), arg=arg, atoms=cnt)

# ---------------------------------------------------------------- V10
def hsum(a, b):            # sum_{j=a..b} 1/j   (float)
    s = 0.0
    for j in range(a, b + 1):
        s += 1.0 / j
    return s

def hsum2(a, b):
    s = 0.0
    for j in range(a, b + 1):
        s += 1.0 / (j * j)
    return s

def margin1(i, q, r):
    s1 = hsum(q + 1, q + r - 1); s2 = hsum2(q + 1, q + r - 1)
    x = i * s1 + 0.5 * i * i * s2
    y = 3.0 * i * r / (q + r)
    return x - (2 * (y - 1) / (y + 1) if y >= 1 else -1.0), x

def x0(i, q, r):
    return i * hsum(q + 1, q + r) + 0.5 * i * i * hsum2(q + 1, q + r)

big = []
worst1 = (1e9, None); worst0 = (1e9, None)
cases = []
for q in [5, 6, 7, 13, 29, 30, 60, 130, 400, 1000, 5000, 20000, 100000]:
    for r in [6, 7, 10, 20, 60, 200, 1000, 5000, 20000, 100000]:
        cases.append((q, r))
import random
random.seed(7)
for _ in range(60):
    cases.append((random.randint(5, 300000), random.randint(6, 300000)))
for (q, r) in cases:
    ii = slack(q)
    for i in (ii[0], ii[len(ii) // 2], ii[-1]):
        m, x = margin1(i, q, r)
        if m < worst1[0]:
            worst1 = (m, (q, i, r))
        xv = x0(i, q, r)
        if xv < worst0[0]:
            worst0 = (xv, (q, i, r))
print("V10 E1 margin far outside box: worst %.5f at (q,i,r)=%s ; E0 X0 worst %.5f at %s"
      % (worst1[0], worst1[1], worst0[0], worst0[1]))
rep["V10_far"] = dict(E1_worst=worst1, E0_worst=worst0, n_cases=len(cases))

# ---------------------------------------------------------------- V11
rows = []
for q in [3, 4]:
    for r in range(6, 61):
        for t in range(r + 1):
            s = sum(atom(i, t, q, r) for i in range(1, q + 1))
            assert s == Fraction(q, r + 1), (q, r, t, s)
            rows.append(float(s))
print("V11 gap identity exact for q in {3,4}, r<=60, all t  (max value %s = %.4f)"
      % (Fraction(4, 7), 4 / 7))
rep["V11"] = dict(ok=True, max_sum=str(Fraction(4, 7)))

# ---------------------------------------------------------------- V12
bad = []
for q in range(3, 201):
    lo = Fraction(1, 3); hi = Fraction(2, 3)
    ii = slack(q)
    for nu in range(1, q - 1):
        # block window [nu,nu+2], free element rank nu+1 (mean nu+1)
        if lo < Fraction(nu + 1, q + 1) < hi:
            for i in (nu, nu + 1, nu + 2):
                if i not in ii: bad.append((q, nu, i))
        # p-element: ranks nu,nu+1, mean nu+1/3
        if lo < Fraction(3 * nu + 1, 3 * (q + 1)) < hi:
            for i in (nu, nu + 1):
                if i not in ii: bad.append((q, 'p', nu, i))
        # q-element: ranks nu+1,nu+2, mean nu+5/3
        if lo < Fraction(3 * nu + 5, 3 * (q + 1)) < hi:
            for i in (nu + 1, nu + 2):
                if i not in ii: bad.append((q, 'q', nu, i))
print("V12 every rank in the rank law of an interior-mean block element is in the slack range:",
      "violations =", len(bad), bad[:5])
rep["V12_window_in_slack"] = dict(violations=len(bad), bad=bad[:5])

# ---------------------------------------------------------------- V13
# E1a: 12q(q+6)^2 <= (q+7)(7q+6)^2  for q>=5 ;  G(q)=37q^3+283q^2+192q+252
G = lambda q: (q + 7) * (7 * q + 6) ** 2 - 12 * q * (q + 6) ** 2
print("V13a G(q) = 37q^3+283q^2+192q+252 ; G(q) at q=5..8:", [G(q) for q in range(5, 9)],
      "; identity holds:", all(G(q) == 37 * q**3 + 283 * q**2 + 192 * q + 252 for q in range(5, 200)))
# E1b: 5(7q+6)^2 >= 72(q+6)^2 for q>=6 ; H(q)=173q^2-444q-2412
H = lambda q: 5 * (7 * q + 6) ** 2 - 72 * (q + 6) ** 2
print("V13b H(q) = 173q^2-444q-2412 ; H(6)=%d H(7)=%d ; identity:" % (H(6), H(7)),
      all(H(q) == 173 * q**2 - 444 * q - 2412 for q in range(6, 200)),
      "; positive for q>=6:", all(H(q) > 0 for q in range(6, 5000)))
rep["V13"] = dict(G5=G(5), G6=G(6), H6=H(6), H7=H(7),
                  G_form_ok=all(G(q) == 37 * q**3 + 283 * q**2 + 192 * q + 252 for q in range(5, 500)),
                  H_form_ok=all(H(q) == 173 * q**2 - 444 * q - 2412 for q in range(6, 500)))

# ---------------------------------------------------------------- V14
print("V14 sharpness: a(i,2;q,6) for i = round((q+1)/3)")
tab = []
for q in [10, 100, 1000, 10000, 100000, 1000000]:
    i = round((q + 1) / 3)
    ii = slack(q)
    if i not in ii:
        i = min(ii, key=lambda x: abs(x - (q + 1) / 3))
    # exact for small q only; float via lgamma for large
    if q <= 10000:
        v = float(atom(i, 2, q, 6))
    else:
        lg = math.lgamma
        v = math.exp(lg(i + 1) - lg(i - 1) - lg(3) + lg(q - i + 4) - lg(q - i + 1)
                     - (lg(q + 6) - lg(q + 1) - lg(6)))
    tab.append((q, i, v))
    print("   q=%8d i=%8d a=%.7f   (80/243 = %.7f)" % (q, i, v, 80 / 243))
rep["V14"] = tab

# ---------------------------------------------------------------- V15
print("V15 middle-case constant: M(6,t) for t=0..6:",
      [str(M(6, t)) for t in range(7)])
assert M(6, 2) == Fraction(80, 243) and M(6, 2) < Fraction(1, 3)
print("   M(6,2)=80/243=%.7f < 1/3 ; 3*80=%d < 243" % (float(M(6, 2)), 3 * 80))
rep["V15"] = dict(M6=[str(M(6, t)) for t in range(7)], less=bool(M(6, 2) < Fraction(1, 3)))

with open(os.path.join(OUT, "step_verify2.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE step_verify2.json")
