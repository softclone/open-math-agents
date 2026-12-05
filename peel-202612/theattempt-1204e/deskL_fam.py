#!/usr/bin/env python3
"""deskL_fam.py -- the family constructor and exact A-statistics (deskL, session 2).

The family:  Q = R (+) B1 + a above the ideal I <= R.
Labels: 0..m-1 = R, m = a, m+1 = b;  b above all of R, b || a, a above exactly I.
This is every poset with |Max(Q)|=2 whose prec-greatest maximal element is above
all of Q - Max(Q).

A(tau) = m - k_I(tau),  k_I = 0-indexed position in tau of the last element of I
         (-1 when I = empty).  A(tau) is the number of valid insertion gaps for a
in the extension tau of R; e(Q) = sum_tau (A(tau)+1) and
p(a,b) = sum_tau A(tau) / sum_tau (A(tau)+1) = E[A]/(E[A]+1).

Read-only reuse of deskK_lib / ideal_dp.  Writes nothing.
"""
import sys
import itertools
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOP = HERE.parent.parent
for p in ("scripts", "data/theattempt-1204", "data/theattempt-1204b",
          "data/theattempt-1204c", "data/theattempt-1204d"):
    sys.path.insert(0, str(SHOP / p))

import deskK_lib as K
import ideal_dp as ID


def bits(mask):
    out = []
    while mask:
        b = mask & -mask
        out.append(b.bit_length() - 1)
        mask ^= b
    return out


def build_Q(R, I):
    """Q = R (+) B1 + a above ideal I of R; labels 0..m-1 = R, m = a, m+1 = b."""
    m = len(R)
    out = [R[i] for i in range(m)]
    Imask = 0
    for i in I:
        Imask |= 1 << i
    out.append(Imask)              # a: down-set = I
    out.append((1 << m) - 1)       # b: down-set = R
    return tuple(out), m


def family_ok(Q, m):
    n = m + 2
    return K.maximal(Q, n) == [m, m + 1]


def ideals_of(down, n):
    ids, _, _, _ = ID.ideal_lattice(down, n)
    return [tuple(bits(I)) for I in ids]


def A_stat(R, I):
    """exact (e(R), E[A], sum_tau (A+1)) over linear extensions of R."""
    m = len(R)
    downl = [bits(R[j]) for j in range(m)]
    cnt = 0
    sA = 0
    tot = 0
    for perm in itertools.permutations(range(m)):
        pos = [0] * m
        for k, x in enumerate(perm):
            pos[x] = k
        ok = True
        for j in range(m):
            for i in downl[j]:
                if pos[i] > pos[j]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        kI = max((pos[i] for i in I), default=-1)
        A = m - kI
        cnt += 1
        sA += A
        tot += A + 1
    return cnt, Fraction(sA, cnt), tot


def load_ifree():
    return K.load_ifree()
