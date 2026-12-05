"""step_explore.py -- exploration for STEP (data/theattempt-1204c).

Facts checked here (all exact integers; GP841):
  F1  the atom is the beta-binomial / negative-hypergeometric point mass
  F2  exact max of a(i,t;q,r) on the slack range, q,r <= QMAX
  F3  where the doc's STEP fails (small q, extreme i)
  F4  the profile bound: for every t, a(i,t;q,r) <= M(r,t) := max_p Bin(r,t) atom
  F5  max_{2<=t<=r-2} M(r,t) = M(r,2) and M(r,2) <= 80/243
  F6  Lemma 6.2 (same-mean comparison) -- probe for counterexamples
"""
import json, os, sys
from math import comb
from fractions import Fraction

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}


def atom(i, t, q, r):
    """exact atom = C(i-1+t,t) C(q-i+r-t,q-i) / C(q+r,q)"""
    return Fraction(comb(i - 1 + t, t) * comb(q - i + r - t, q - i), comb(q + r, q))


def atom_num(i, t, q, r):
    return comb(i - 1 + t, t) * comb(q - i + r - t, q - i)


def run_den(q, r):
    return comb(q + r, q)


def slack_lo_hi(q):
    """integer i-range of the slack range  i/(q+1) in (1/3-1/(q+1), 2/3+1/(q+1))"""
    lo = Fraction(1, 3) - Fraction(1, q + 1)
    hi = Fraction(2, 3) + Fraction(1, q + 1)
    iis = [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]
    return iis


def M(r, t):
    """profile maximum over p of the binomial atom: C(r,t)(t/r)^t(1-t/r)^(r-t)"""
    if t == 0 or t == r:
        return Fraction(1)
    return Fraction(comb(r, t)) * Fraction(t, r) ** t * Fraction(r - t, r) ** (r - t)


# ---------------------------------------------------------------- F1: identity
# a(i,t;q,r) == C(r,t) B(t+i, r-t+q+1-i)/B(i,q+1-i)  (beta-binomial)
def bb_formula(i, t, q, r):
    # B(x,y) = (x-1)!(y-1)!/(x+y-1)! for integer args
    num = Fraction(comb(r, t))
    def B(x, y):
        return Fraction(__import__("math").factorial(x - 1) * __import__("math").factorial(y - 1),
                        __import__("math").factorial(x + y - 1))
    return num * B(t + i, r - t + q + 1 - i) / B(i, q + 1 - i)


bad1 = []
for q in range(1, 9):
    for r in range(1, 9):
        for i in range(1, q + 1):
            for t in range(r + 1):
                if atom(i, t, q, r) != bb_formula(i, t, q, r):
                    bad1.append((q, r, i, t))
rep["F1_beta_binomial_identity"] = dict(checks=sum((q) * 8 * 9 for q in range(1, 9)),
                                        violations=len(bad1), bad=bad1[:5])
print("F1 beta-binomial identity: violations =", len(bad1))

# ------------------------------------------------- F2: exact max, q,r <= QMAX
QMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 130
RMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 130
worst = Fraction(0); arg = None
over3 = []
for r in range(6, RMAX + 1):
    den = None
    for q in range(3, QMAX + 1):
        den = run_den(q, r)
        for i in slack_lo_hi(q):
            for t in range(r + 1):
                n = atom_num(i, t, q, r)
                if 3 * n >= den:
                    over3.append((q, i, r, t, n, den))
                v = Fraction(n, den)
                if v > worst:
                    worst = v; arg = (q, i, r, t)
print("F2 exact max on slack range q<=%d r<=%d : %s = %.6f at (q,i,r,t)=%s"
      % (QMAX, RMAX, worst, float(worst), arg))
print("   atoms >= 1/3 :", len(over3), over3[:12])
rep["F2_max"] = dict(QMAX=QMAX, RMAX=RMAX, worst=str(worst), float=float(worst), arg=arg,
                     n_over_third=len(over3), over_third=[list(map(str, x)) for x in over3[:40]])

# ------------------------------------- F3: which (q,i) violate, as function of r
rows = []
for q in range(3, 12):
    for i in slack_lo_hi(q):
        badr = []
        for r in range(6, 60):
            den = run_den(q, r)
            if any(3 * atom_num(i, t, q, r) >= den for t in range(r + 1)):
                badr.append(r)
        if badr:
            rows.append((q, i, badr[:6], len(badr)))
print("F3 (q,i) with some atom >= 1/3, r<=59:", rows)
rep["F3_small_q_violations"] = [[q, i, badr, n] for (q, i, badr, n) in rows]

# ------------------------------------------------- F4: profile bound, brute
bad4 = []
chk4 = 0
for r in range(1, 16):
    for q in range(1, 26):
        for i in range(1, q + 1):
            for t in range(r + 1):
                chk4 += 1
                if atom(i, t, q, r) > M(r, t):
                    bad4.append((q, i, r, t, float(atom(i, t, q, r)), float(M(r, t))))
print("F4 profile bound a(i,t) <= M(r,t): checks=%d violations=%d" % (chk4, len(bad4)))
rep["F4_profile"] = dict(checks=chk4, violations=len(bad4), bad=bad4[:5])

# ------------------------------------- F5: M(r,2) maximal on 2..r-2, <=80/243
bad5 = []
tbl = []
for r in range(6, 61):
    mid = [M(r, t) for t in range(2, r - 1)]
    mx = max(mid)
    if mx != M(r, 2):
        bad5.append((r, str(mx), str(M(r, 2))))
    tbl.append((r, float(M(r, 2)), float(mx)))
print("F5 M(r,2) is the max over 2<=t<=r-2 for r<=60: violations =", len(bad5))
print("   M(r,2): ", ", ".join("%d:%.5f" % (r, v) for r, v, _ in tbl[:10]))
print("   M(6,2) =", M(6, 2), "=", float(M(6, 2)), " 80/243 =", float(Fraction(80, 243)))
rep["F5_M"] = dict(violations=len(bad5), bad=bad5[:5],
                   M_r2=[(r, str(M(r, 2))) for r in range(6, 31)],
                   M6=str(M(6, 2)))

# ------------------------------------------------------ F6: Lemma 6.2 probe
bad6 = []
chk6 = 0
for r in range(6, 21):
    for q in range(1, 61):
        for i in range(1, q + 1):
            p = Fraction(i, q + 1)
            if not (Fraction(1, 4) < p < Fraction(3, 4)):
                continue
            chk6 += 1
            a = max(atom(i, t, q, r) for t in range(r + 1))
            b = max(Fraction(comb(r, t)) * p ** t * (1 - p) ** (r - t) for t in range(r + 1))
            if a > b:
                bad6.append((q, i, r, str(a), str(b)))
print("F6 Lemma 6.2 (max atom <= binomial at same mean): checks=%d violations=%d"
      % (chk6, len(bad6)))
rep["F6_lemma62"] = dict(checks=chk6, violations=len(bad6), bad=bad6[:10])

with open(os.path.join(OUT, "step_explore.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE step_explore.json")
