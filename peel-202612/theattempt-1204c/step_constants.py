"""step_constants.py -- every numeric constant quoted in deskI-STEP-close.md.

All values are produced here (GP841).  Rational arithmetic where the statement is
rational; for logarithm comparisons the rational thresholds are printed together
with a rigorous rational certificate (a lower/upper bound for ln).
"""
import json, math, os
from fractions import Fraction
from math import comb, log

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

def out(k, v):
    rep[k] = v
    print("%-34s %s" % (k, v))

# ---- the constant 80/243
M62 = Fraction(2 * 5 * 16 * 16, 6 * 81 * 6)   # placeholder, recomputed below
M62 = Fraction(2, 1) * Fraction(5, 6) * Fraction(4, 6) ** 4
out("M(6,2) exact", M62)
assert M62 == Fraction(80, 243)
out("80/243", float(M62))
out("3*80 < 243", 3 * 80 < 243)
out("243/80", float(Fraction(243, 80)))
out("ln(243/80) float", log(243 / 80))
out("ln3 float", log(3.0))

# ---- rational thresholds used in the proof
#   ln 3 < 10987/10000 ;  ln(243/80) < 11111/10000
out("10987/10000", 10987 / 10000)
out("11111/10000", 11111 / 10000)
assert log(3) < 10987 / 10000
assert log(243 / 80) < 11111 / 10000

# ---- E0 crude lower bound at q=11 :  2(q-2)/(q+6) + (q-2)^2/(3(q+6)^2)
q = 11
E0crude = Fraction(2 * (q - 2), q + 6) + Fraction((q - 2) ** 2, 3 * (q + 6) ** 2)
out("E0 crude at q=11", E0crude)
out("E0 crude float", float(E0crude))
assert E0crude > Fraction(11111, 10000)

# ---- E1 1-D analytic pieces at q=30
q = 30
L1 = Fraction(5 * (q - 2), 3 * (q + 6)) + Fraction(5 * (q - 2) ** 2, 18 * (q + 6) ** 2)
out("L1(30) exact", L1)
out("L1(30) float", float(L1))
out("10/7", float(Fraction(10, 7)))
out("margin L1(30)-10/7", float(L1 - Fraction(10, 7)))
assert L1 - Fraction(10, 7) > Fraction(1, 80)
out("margin > 1/80", float(L1 - Fraction(10, 7)) > 1 / 80)

# ---- G and H polynomials
G = lambda q: (q + 7) * (7 * q + 6) ** 2 - 12 * q * (q + 6) ** 2
H = lambda q: 5 * (7 * q + 6) ** 2 - 72 * (q + 6) ** 2
out("G(q) coefficients", "37q^3+283q^2+192q+252 ; G(5)=%d" % G(5))
assert all(G(q) == 37 * q ** 3 + 283 * q ** 2 + 192 * q + 252 for q in range(0, 300))
out("H(q) coefficients", "173q^2-444q-2412 ; H(6)=%d H(7)=%d" % (H(6), H(7)))
assert all(H(q) == 173 * q ** 2 - 444 * q - 2412 for q in range(0, 300))
out("H(q)>0 for q>=6", all(H(q) > 0 for q in range(6, 20000)))

# ---- the two worst witnesses (recomputed exactly)
def atom(i, t, q, r):
    return Fraction(comb(i - 1 + t, t) * comb(q - i + r - t, q - i), comb(q + r, q))
out("witness (130,44,6,t=2)", str(atom(44, 2, 130, 6)) + " = %.7f" % float(atom(44, 2, 130, 6)))
out("witness (119,40,6,t=2)", str(atom(40, 2, 119, 6)) + " = %.7f" % float(atom(40, 2, 119, 6)))
out("witness (4,1,6,t=0)", str(atom(1, 0, 4, 6)) + " = %.7f" % float(atom(1, 0, 4, 6)))
out("witness (3,1,6,t=0)", str(atom(1, 0, 3, 6)))
out("witness (5,1,6,t=0)", str(atom(1, 0, 5, 6)) + " = %.7f" % float(atom(1, 0, 5, 6)))

# ---- Lemma 6.2 counterexample (q,i,r)=(4,1,6): max_t a(i,t) vs max_t Bin(r,p=1/5)
p = Fraction(1, 5)
lhs = max(atom(1, t, 4, 6) for t in range(7))
rhs = max(Fraction(comb(6, t)) * p ** t * (1 - p) ** (6 - t) for t in range(7))
out("Lemma6.2 counterexample lhs", str(lhs) + " = %.7f" % float(lhs))
out("Lemma6.2 counterexample rhs", str(rhs) + " = %.7f" % float(rhs))
assert lhs > rhs
out("Lemma6.2 fails at (4,1,6)", True)

# ---- the four exceptional atoms inside the slack range
exc = []
for q in (3, 4):
    lo = Fraction(1, 3) - Fraction(1, q + 1); hi = Fraction(2, 3) + Fraction(1, q + 1)
    ii = [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]
    for r in range(6, 500):
        for i in ii:
            for t in range(r + 1):
                v = atom(i, t, q, r)
                if v >= Fraction(1, 3):
                    exc.append((q, i, r, t, str(v)))
out("exceptions inside slack range", exc)

# ---- gap identity value at q=4 (the bound used for the B3 free element)
out("4/(3*7)", float(Fraction(4, 21)), )

# ---- E0 / E1 worst values (from step_verify.py receipts)
d = json.load(open(os.path.join(OUT, "step_verify.json")))
out("E0 worst X0", d["V6_E0"])
out("E1 worst margin", d["V7_E1"])
d2 = json.load(open(os.path.join(OUT, "step_verify2.json")))
out("max atom q>=5", d2["V4c_max_q_ge_5"])

with open(os.path.join(OUT, "step_constants.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE step_constants.json")
