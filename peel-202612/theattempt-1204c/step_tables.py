"""step_tables.py -- small exact tables quoted in deskI-STEP-close.md (GP841)."""
import json, math, os
from fractions import Fraction
from math import comb

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}

def atom(i, t, q, r):
    return Fraction(comb(i - 1 + t, t) * comb(q - i + r - t, q - i), comb(q + r, q))

def imin(q):
    return -((-((q + 1) // 3))) if False else (q + 1) // 3     # floor((q+1)/3)

def S1(q, r, shift=0):
    return sum(Fraction(1, q + j) for j in range(1, r + 1 - shift))

def S2(q, r, shift=0):
    return sum(Fraction(1, (q + j) ** 2) for j in range(1, r + 1 - shift))

def X0(i, q, r):  return i * S1(q, r) + Fraction(i * i, 2) * S2(q, r)
def X1(i, q, r):  return i * S1(q, r, 1) + Fraction(i * i, 2) * S2(q, r, 1)
def rhs1(i, q, r):
    y = Fraction(3 * i * r, q + r)
    return 2 * (y - 1) / (y + 1) if y >= 1 else Fraction(-1)

# T1: E0 one-dimensional table at r=6, i=i_min
T1 = []
for q in range(5, 31):
    i = imin(q)
    T1.append((q, i, str(X0(i, q, 6)), float(X0(i, q, 6))))
print("T1 E0: q, i_min, X0(i_min,q,6), float  (need > ln3 = 1.0986123)")
for row in T1:
    print("   q=%2d i=%2d  %-14s %.5f" % row)
rep["T1_E0"] = T1

# T2: E1 one-dimensional table at r=6, i=i_min
T2 = []
for q in range(5, 41):
    i = imin(q)
    m = X1(i, q, 6) - rhs1(i, q, 6)
    T2.append((q, i, str(X1(i, q, 6)), str(rhs1(i, q, 6)), float(m)))
print("\nT2 E1: q, i_min, X1, rhs, margin>0")
for row in T2[:12]:
    print("   q=%2d i=%2d  X1=%-12s rhs=%-12s margin=%.5f" % (row[0], row[1], row[2], row[3], row[4]))
print("   ... (all q in [5,40] positive; min margin %.5f at q=%d)"
      % (min(r[4] for r in T2), min(T2, key=lambda r: r[4])[0]))
rep["T2_E1"] = T2

# T3: sharpness -- a(i,2;q,6), i nearest (q+1)/3, exact fractions
print("\nT3 sharpness: a(i,2;q,6) -> 80/243 = %.7f" % (80 / 243))
T3 = []
for q in [6, 10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000, 300000]:
    i = (q + 1) // 3
    i = max(1, min(q, i))
    v = atom(i, 2, q, 6)
    T3.append((q, i, float(v)))
    print("   q=%7d i=%7d a=%.8f" % (q, i, float(v)))
rep["T3_sharpness"] = T3

# T4: the exact small-q exceptional atoms (inside the slack range: only q=3,4 and i=1/q)
print("\nT4 the only atoms >= 1/3 on the slack range (q<=8, r<=40):")
T4 = []
for q in range(3, 9):
    lo = Fraction(1, 3) - Fraction(1, q + 1); hi = Fraction(2, 3) + Fraction(1, q + 1)
    ii = [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]
    for r in range(6, 41):
        for i in ii:
            for t in range(r + 1):
                v = atom(i, t, q, r)
                if v >= Fraction(1, 3):
                    T4.append((q, i, r, t, str(v), float(v)))
for row in T4:
    print("   q=%d i=%d r=%d t=%d  %s = %.5f" % row)
rep["T4_exceptions"] = T4

# T5: q=3,4 closed forms at the interior deterministic ranks, r=6..12 and r=400
print("\nT5 q=3,4 closed forms at interior ranks (all < 1/3):")
T5 = []
for (q, i) in [(3, 2), (4, 2), (4, 3)]:
    for r in [6, 12, 400]:
        a0 = atom(i, 0, q, r); a1 = atom(i, 1, q, r)
        mid = max(atom(i, t, q, r) for t in range(r + 1))
        T5.append((q, i, r, str(a0), str(a1), str(mid), float(mid)))
        print("   q=%d i=%d r=%3d : a0=%-12s a1=%-12s maxt=%-14s = %.5f"
              % (q, i, r, a0, a1, mid, float(mid)))
rep["T5"] = T5

with open(os.path.join(OUT, "step_tables.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE step_tables.json")
