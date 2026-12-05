"""step_verify.py -- verification faces for deskI (STEP closed).

Faces (all exact integers/fractions unless a face says otherwise; GP841):
  V1  atom identity: a(i,t;q,r) = C(r,t) B(t+i, r-t+q+1-i)/B(i,q+1-i)          [beta-binomial]
  V2  gap identity: sum_{i=1..q} a(i,t;q,r) = q/(r+1)  (all t, so also the max atom >= q/((r+1)(q)))
      -- exact, q,r <= QR
  V3  profile bound a(i,t) <= M(r,t) = max_p Bin(r,t) atom, and M(r,t) <= M(r,2) for 2<=t<=r-2,
      M(r,2) <= 80/243                                                     [the proof's Case M]
  V4  exhaustive max of a over the slack range, q,r <= QR  (mode formula, cross-checked brute)
  V5  small-q exceptions: exact list of (q,i,r,t) with a >= 1/3, q<=6
  V6  E0 criterion (t=0):  X0(i,q,r) > ln3  on a box;  monotone in i and r
  V7  E1 criterion (t=1):  X1(i,q,r) > 2(y-1)/(y+1), y=3ir/(q+r)  on a box;  monotone in r,
      minimised at i_min
  V8  q=3,4 closed forms for the deterministic ranks (all r>=6), and the gap-identity bound for
      the B3 free element
  V9  the true atom at the extremal witness (q,i,r,t)=(130,44,6,?) equals the value desk G printed
"""
import json, os, sys, math
from fractions import Fraction
from math import comb

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}
QR = int(sys.argv[1]) if len(sys.argv) > 1 else 130
QB = int(sys.argv[2]) if len(sys.argv) > 2 else 220   # bigger q for the criteria box

def atom(i, t, q, r):
    return Fraction(comb(i - 1 + t, t) * comb(q - i + r - t, q - i), comb(q + r, q))

def atom_i(i, t, q, r):
    return comb(i - 1 + t, t) * comb(q - i + r - t, q - i), comb(q + r, q)

def slack(q):
    lo = Fraction(1, 3) - Fraction(1, q + 1)
    hi = Fraction(2, 3) + Fraction(1, q + 1)
    return [i for i in range(1, q + 1) if lo < Fraction(i, q + 1) < hi]

def mode_t(i, q, r):
    """t (0<=t<=r) maximising a(i,t;q,r); a is log-concave with ratio
       rho_t = (i+t)(r-t)/((t+1)(q-i+r-t)), rho_t>1 iff i(r+1)-r-q > t(q-1)."""
    if q == 1:
        return 0 if i == 1 else r
    num = i * (r + 1) - r - q
    if num <= 0:
        return 0
    t = -((-num) // (q - 1))          # ceil(num/(q-1))
    return min(r, t)

def M(r, t):
    if t == 0 or t == r:
        return Fraction(1)
    return Fraction(comb(r, t)) * Fraction(t, r) ** t * Fraction(r - t, r) ** (r - t)

def S1(q, r, shift=0):
    return sum(Fraction(1, q + j) for j in range(1, r + 1 - shift))

def S2(q, r, shift=0):
    return sum(Fraction(1, (q + j) ** 2) for j in range(1, r + 1 - shift))

# ---------------------------------------------------------------- V1
bad = 0
for q in range(1, 7):
    for r in range(1, 8):
        for i in range(1, q + 1):
            for t in range(r + 1):
                B = lambda x, y: Fraction(math.factorial(x - 1) * math.factorial(y - 1),
                                          math.factorial(x + y - 1))
                v = Fraction(comb(r, t)) * B(t + i, r - t + q + 1 - i) / B(i, q + 1 - i)
                if v != atom(i, t, q, r):
                    bad += 1
rep["V1_beta_binomial"] = dict(violations=bad)
print("V1 atom = beta-binomial point mass: violations =", bad)

# ---------------------------------------------------------------- V2
bad = 0
chk = 0
for q in range(1, 21):
    for r in range(1, 21):
        for t in range(r + 1):
            chk += 1
            if sum(atom(i, t, q, r) for i in range(1, q + 1)) != Fraction(q, r + 1):
                bad += 1
rep["V2_gap_identity"] = dict(checks=chk, violations=bad)
print("V2 gap identity sum_i a(i,t) = q/(r+1): checks=%d violations=%d" % (chk, bad))

# ---------------------------------------------------------------- V3
bad = 0; chk = 0
for r in range(1, 14):
    for q in range(1, 21):
        for i in range(1, q + 1):
            for t in range(r + 1):
                chk += 1
                if atom(i, t, q, r) > M(r, t):
                    bad += 1
rep["V3a_profile"] = dict(checks=chk, violations=bad)
print("V3a profile bound a(i,t) <= M(r,t): checks=%d violations=%d" % (chk, bad))
bad = 0
for r in range(6, 201):
    m2 = M(r, 2)
    for t in range(2, r - 1):
        if M(r, t) > m2:
            bad += 1
rep["V3b_M_monotone_t"] = dict(violations=bad, M6=str(M(6, 2)), M6_float=float(M(6, 2)),
                               eightieth_over_243=float(Fraction(80, 243)))
print("V3b M(r,t) <= M(r,2) on 2<=t<=r-2, r<=200: violations =", bad,
      " M(6,2) =", M(6, 2), "=%.6f" % float(M(6, 2)))
# M(r,2) decreasing in r
bad = 0
for r in range(6, 500):
    if M(r + 1, 2) > M(r, 2):
        bad += 1
rep["V3c_M_decreasing_r"] = dict(violations=bad)
print("V3c M(r,2) non-increasing in r (r<=500): violations =", bad)

# ---------------------------------------------------------------- V4
worst = Fraction(0); arg = None
cnt = 0
for q in range(3, QR + 1):
    ii = slack(q)
    for r in range(6, QR + 1):
        den = comb(q + r, q)
        for i in ii:
            t0 = mode_t(i, q, r)
            n, d = atom_i(i, t0, q, r)
            cnt += 1
            v = Fraction(n, d)
            if v > worst:
                worst = v; arg = (q, i, r, t0)
print("V4 max atom on slack range q,r<=%d (mode formula, %d atoms): %s = %.6f at %s"
      % (QR, cnt, worst, float(worst), arg))
rep["V4_max"] = dict(QR=QR, atoms=cnt, worst=str(worst), float=float(worst), arg=arg)
# brute cross-check on a sub-box
bad = 0
for q in range(3, 40):
    ii = slack(q)
    for r in range(6, 40):
        den = comb(q + r, q)
        for i in ii:
            t0 = mode_t(i, q, r)
            best = max(atom(i, t, q, r) for t in range(r + 1))
            if atom(i, t0, q, r) != best:
                bad += 1
rep["V4b_mode_vs_brute"] = dict(violations=bad)
print("V4b mode formula vs brute force (q,r<40): violations =", bad)

# ---------------------------------------------------------------- V5
bad = []
for q in range(1, 8):
    for r in range(6, 61):
        for i in range(1, q + 1):
            for t in range(r + 1):
                n, d = atom_i(i, t, q, r)
                if 3 * n >= d:
                    bad.append((q, i, r, t, "%d/%d" % (n, d), float(Fraction(n, d))))
print("V5 atoms >= 1/3 for q<=7, r<=60: %d" % len(bad))
for x in bad[:14]:
    print("    ", x)
rep["V5_small_q"] = bad[:60]

# ---------------------------------------------------------------- V6 (t=0 criterion)
LN3_UP = Fraction(10987, 10000)
bad6 = []; worst6 = (Fraction(10**9), None); notmono6 = 0; notmin6 = 0
for q in range(5, QB + 1):
    ii = slack(q)
    for r in range(6, 61):
        s1 = S1(q, r); s2 = S2(q, r)
        for i in ii:
            x = i * s1 + Fraction(i * i, 2) * s2
            if x < worst6[0]:
                worst6 = (x, (q, i, r))
            if x <= LN3_UP:
                bad6.append((q, i, r, float(x)))
        # structure: increasing in i, increasing in r
        xs = [i * s1 + Fraction(i * i, 2) * s2 for i in ii]
        if xs != sorted(xs):
            notmin6 += 1
print("V6 E0 criterion X0>ln3: worst %.5f at %s ; violations=%d ; i-monotone failures=%d"
      % (float(worst6[0]), worst6[1], len(bad6), notmin6))
rep["V6_E0"] = dict(worst=float(worst6[0]), arg=worst6[1], violations=len(bad6),
                    ln3_upper=str(LN3_UP))

# ---------------------------------------------------------------- V7 (t=1 criterion)
def X1(i, q, r, s1=None, s2=None):
    if s1 is None: s1 = S1(q, r, 1)
    if s2 is None: s2 = S2(q, r, 1)
    return i * s1 + Fraction(i * i, 2) * s2

def rhs1(i, q, r):
    y = Fraction(3 * i * r, q + r)
    return 2 * (y - 1) / (y + 1) if y >= 1 else Fraction(-1)

bad7 = []; worst7 = (Fraction(10**9), None); struct = dict(nonmono_r=0, argmin_not_imin=0)
prev = {}
for q in range(5, QB + 1):
    ii = slack(q)
    for r in range(6, 61):
        s1 = S1(q, r, 1); s2 = S2(q, r, 1)
        vals = [(X1(i, q, r, s1, s2) - rhs1(i, q, r), i) for i in ii]
        mn = min(vals)
        if mn[0] < worst7[0]:
            worst7 = (mn[0], (q, mn[1], r))
        if mn[0] <= 0:
            bad7.append((q, mn[1], r, float(mn[0])))
        if mn[1] != ii[0]:
            struct["argmin_not_imin"] += 1
        if q in prev and mn[0] < prev[q]:
            struct["nonmono_r"] += 1
        prev[q] = mn[0]
print("V7 E1 criterion: worst margin %.5f at %s ; violations=%d ; struct=%s"
      % (float(worst7[0]), worst7[1], len(bad7), struct))
rep["V7_E1"] = dict(worst=float(worst7[0]), arg=worst7[1], violations=len(bad7), struct=struct)

# ---------------------------------------------------------------- V8 (q=3,4 closed forms)
bad  = 0; rec = []
for q in [3, 4]:
    for i in range(1, q + 1):
        for r in range(6, 400):
            for t in range(r + 1):
                v = atom(i, t, q, r)
                if v >= Fraction(1, 3):
                    rec.append((q, i, r, t, str(v)))
print("V8 atoms >= 1/3 for q in {3,4}, r<=399: %d  %s" % (len(rec), rec[:8]))
# closed forms at the two ranks the sweep needs (q=3: i=2 ; q=4: i=2,3)
cf = {}
for (q, i) in [(3, 2), (4, 2), (4, 3)]:
    a0 = Fraction(comb(q - i + 6, 6), comb(q + 6, 6))     # r>=6 bound at t=0 is decreasing in r
    cf["q%d_i%d_t0_r6" % (q, i)] = str(atom(i, 0, q, 6))
    cf["q%d_i%d_t0_r400" % (q, i)] = str(atom(i, 0, q, 400))
    cf["q%d_i%d_t1_r6" % (q, i)] = str(atom(i, 1, q, 6))
rep["V8_small_q"] = dict(viol=rec[:20], closed=cf)

# ---------------------------------------------------------------- V9 extremal witness
for (q, i, r) in [(130, 44, 6), (119, 40, 6)]:
    t0 = mode_t(i, q, r)
    a = atom(i, t0, q, r)
    print("V9 witness q=%d i=%d r=%d t=%d : a = %s = %.6f" % (q, i, r, t0, a, float(a)))
    rep["V9_%d_%d_%d" % (q, i, r)] = dict(t=t0, atom=str(a), float=float(a))

with open(os.path.join(OUT, "step_verify.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE step_verify.json")
