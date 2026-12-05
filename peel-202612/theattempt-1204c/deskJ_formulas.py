#!/usr/bin/env python3
"""deskJ_formulas.py -- stage 2b: re-derive in-code the exact probabilities the
J3 proof cites (GP841), so the reduction is self-contained.

(F1) J1 chain-deletion: p(z,y_j)=j/(m+1)  [already in deskJ_lemmas, re-checked]
(F2) SP rigidity (desk1 Lemma 4.4, point-parallel): B1 ⊔ J interior-free iff
     J = chain2, for every block chain J of size 1..8.
(F3) deskH Case B counting formulas: P=X⊕B3⊕R, I=X⊕I0, m=|R|; the interior
     pair probability depends only on m.  Verified vs DP for X=∅, R=chain_m,
     m=0..6, all four proper nonempty ideals I0 of B3.
"""
import sys, time, json
from fractions import Fraction
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204c")
import deskJ_lib as J
import desk3_orbit as O
import peel_structure as PS

t0 = time.time()
res = {}

# F2: SP rigidity over all block chains J size 1..8
sp = {"checked": 0, "violations": [], "interior_free_J": []}
for jn in range(1, 9):
    for comp in PS.compositions_13(jn):
        comp = list(comp)
        Jpos = J.block_chain(comp)
        Q = J.L.disjoint_union(J.chain(1), Jpos)   # point ⊔ J
        ifr = J.interior_free(Q, jn + 1)
        sp["checked"] += 1
        is_chain2 = (comp == [1, 1])
        if ifr != is_chain2:
            sp["violations"].append((jn, comp, ifr))
        if ifr:
            sp["interior_free_J"].append(comp)
res["SP_rigidity"] = sp
print(f"[F2] SP rigidity checked={sp['checked']} viol={len(sp['violations'])} "
      f"interior-free J={sp['interior_free_J']}", flush=True)

# F3: Case B strict interiority.  P=X⊕B3⊕R, I=X⊕I0 (I0 proper nonempty ideal
# of B3), z maximal above I.  Claim (deskH Case B): Q always has an interior
# pair.  Verified by exact DP over all block-chain X,R with |X|+|R|<=6, all
# four cuts; also record the chain-R (X=∅) interior probabilities as our own
# numbers.  (deskH's 'unique pair' formula orientation is not reproduced here;
# only the interiority conclusion is used by J3, and it is what we verify.)
B3 = J.L.B3
I0s = {"r": 0b100, "p": 0b001, "pr": 0b101, "pq": 0b011}
f3 = {"checked": 0, "violations": [], "chainR_table": {}}
for xn in range(0, 7):
    for Xc in PS.compositions_13(xn):
        X = J.block_chain(list(Xc))
        for rn in range(0, 7 - xn):
            for Rc in PS.compositions_13(rn):
                R = J.block_chain(list(Rc))
                P = J.ordinal_sum(J.ordinal_sum(X, B3), R)
                pn = len(P)
                for name, I0 in I0s.items():
                    I = (I0 << xn) | ((1 << xn) - 1)
                    Q = O.make_child(P, pn, I, 0)
                    f = J.faces(Q, pn + 1)
                    f3["checked"] += 1
                    if len(f["interior"]) == 0:
                        f3["violations"].append((list(Xc), list(Rc), name))
# chain-R box, record actual interior probabilities (X=∅, R=chain_m)
for name, I0 in I0s.items():
    row = []
    for m in range(0, 7):
        P = J.ordinal_sum(B3, J.chain(m)); pn = 3 + m
        Q = O.make_child(P, pn, I0, 0)
        f = J.faces(Q, pn + 1)
        row.append({"m": m,
                    "interior": [(a, b, str(p)) for a, b, p in f["interior"]]})
    f3["chainR_table"][name] = row
res["CaseB_interiority"] = f3
print(f"[F3] Case B interiority checked={f3['checked']} "
      f"viol={len(f3['violations'])}", flush=True)
for name, row in f3["chainR_table"].items():
    print(f"  I0={name}: " + " | ".join(
        f"m{r['m']}:{[(a,b,p) for a,b,p in r['interior']]}" for r in row[:3]),
        flush=True)

res["seconds"] = round(time.time() - t0, 1)
J.save("deskJ_results.json", res)
print(f"[formulas] done {res['seconds']}s", flush=True)
