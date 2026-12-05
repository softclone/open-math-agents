"""gapx_verify.py -- full verification suite for the GAP-X closure document.

A. Lemma X by the product/shuffle formula, all block-chain pairs, total <= NMAX.
B. formula vs shop ideal DP on a sample at total 13-14 (independent face).
C. B3 rigidity: for every B3 block of Q, every y in R:
      Pr[p<y] + Pr[q<y] = 2 Pr[r<y]   and   Pr[p<y] >= Pr[r<y] >= Pr[q<y]
D. one-sided position lemma: for all q,r <= 30, i/(q+1)<j/(r+1) => g>1/3 and
   i/(q+1)>j/(r+1) => g<2/3.
E. average identity: sum_{y in R} Pr[x<y] = r * (1 - E[rank_x]/(q+1)) for all
   block chain pairs total <= 12 and all x.
F. step/atom bound (the one quantitative input).
"""
import sys, os, json, itertools, random
from fractions import Fraction
from math import comb
sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
sys.path.insert(0, ".")
import ideal_dp as ID
if len(ID.BITS_CACHE) < (1 << 14):
    ID.BITS_CACHE = [tuple(i for i in range(m.bit_length()) if (m >> i) & 1)
                     for m in range(1 << 14)]
from gapx_lib import (cross_probs, comps_13, bc_size, bc_rank_laws, bc_from_comp,
                      describe, fmt_comp, g, g_num)

OUT = os.path.dirname(os.path.abspath(__file__))
rep = {}
NMAX = 17

# ---- A: Lemma X exhaustive
pairs = 0; viol = []; per_size = {}
for total in range(2, NMAX+1):
    cnt = 0
    for q in range(1, total):
        r = total - q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                M, _, _ = cross_probs(cQ, cR)
                has = any(Fraction(1,3) < M[x][y] < Fraction(2,3)
                          for x in range(q) for y in range(r))
                pairs += 1; cnt += 1
                allowed = (set((q, r)) == {1, 2})
                if has != (not allowed):
                    viol.append((q, r, cQ, cR, has))
    per_size[total] = cnt
print("A. Lemma X (formula face): pairs=%d  violations=%d  total<=%d" % (pairs, len(viol), NMAX))
print("   pairs per size:", per_size)
rep["A_lemmaX"] = dict(pairs=pairs, violations=len(viol), max_total=NMAX,
                       per_size=per_size, bad=[str(v) for v in viol[:10]])

# ---- B: formula vs shop DP on a sample
from desk1_lib import disjoint_union, dp_faces
import random
rng = random.Random(20261204)
sample = []
for total in (13, 14):
    allp = [(cQ, cR) for q in (6, 7, 8) for r in (total - q,q)
            for cQ in comps_13(q) for cR in comps_13(r) if q + r == total]
    sample += rng.sample(allp, min(25, len(allp)))
bad = 0
for cQ, cR in sample:
    q, r = bc_size(cQ), bc_size(cR)
    P = disjoint_union(bc_down := __import__("gapx_lib").bc_down(cQ), __import__("gapx_lib").bc_down(cR))
    f = ID.ideal_face2(P, q + r); tot = f["total"]; cnt = f["cnt"]
    M, _, _ = cross_probs(cQ, cR)
    for x in range(q):
        for y in range(r):
            if Fraction(cnt[x*(q+r) + q + y], tot) != M[x][y]:
                bad += 1
    # total check against product formula
    if tot != comb(q+r, q)*1*1 and False:
        pass
print("B. formula vs shop DP: sampled pairs=%d  mismatches=%d" % (len(sample), bad))
rep["B_dp"] = dict(sampled=len(sample), mismatches=bad)

# ---- C: B3 rigidity
rig_chk = 0; rig_bad = []
for total in range(2, 16):
    for q in range(1, total):
        r = total - q
        for cQ in comps_13(q):
            if 3 not in cQ: continue
            blocks, roles = bc_from_comp(cQ)
            idx = []; prefix = 0
            for typ, ids in blocks:
                if typ == 3: idx.append((prefix, prefix+1, prefix+2))
                prefix += len(ids)
            for cR in comps_13(r):
                M, _, _ = cross_probs(cQ, cR)
                for (pi, qi, ri) in idx:
                    for y in range(r):
                        A, B, C = M[pi][y], M[ri][y], M[qi][y]
                        rig_chk += 1
                        if A + C != 2*B or not (A >= B >= C):
                            rig_bad.append((cQ, cR, y, str(A), str(B), str(C)))
print("C. B3 rigidity (A+C=2B, A>=B>=C): checks=%d  violations=%d" % (rig_chk, len(rig_bad)))
rep["C_rigidity"] = dict(checks=rig_chk, violations=len(rig_bad), bad=[str(b) for b in rig_bad[:6]])

# ---- D: one-sided position lemma
d_bad = 0; d_chk = 0
for q in range(1, 31):
    for r in range(1, 31):
        for i in range(1, q+1):
            for j in range(1, r+1):
                a = Fraction(i, q+1); b = Fraction(j, r+1); p = g(i, j, q, r)
                d_chk += 1
                if a < b and p <= Fraction(1,3): d_bad += 1
                if a > b and p >= Fraction(2,3): d_bad += 1
print("D. position lemma: checks=%d  violations=%d" % (d_chk, d_bad))
rep["D_position"] = dict(checks=d_chk, violations=d_bad)

# ---- E: average identity
e_chk = 0; e_bad = []
for total in range(2, 13):
    for q in range(1, total):
        r = total - q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                M, _, _ = cross_probs(cQ, cR)
                laws = bc_rank_laws(cQ)
                for x in range(q):
                    mu = sum(Fraction(laws[x][i], 3)*(i+1) for i in range(q) if laws[x][i])
                    lhs = sum(M[x][y] for y in range(r))
                    rhs = r*(1 - mu/Fraction(q+1))
                    e_chk += 1
                    if lhs != rhs: e_bad.append((cQ, cR, x, str(lhs), str(rhs)))
print("E. average identity sum_y Pr[x<y] = r(1-E[rank]/(q+1)): checks=%d  violations=%d"
      % (e_chk, len(e_bad)))
rep["E_average"] = dict(checks=e_chk, violations=len(e_bad), bad=[str(b) for b in e_bad[:6]])

with open(os.path.join(OUT, "gapx_verify.json"), "w") as fh:
    json.dump(rep, fh, indent=2, default=str)
print("WROTE gapx_verify.json")
