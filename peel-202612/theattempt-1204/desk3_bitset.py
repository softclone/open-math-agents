#!/usr/bin/env python3
"""desk3_bitset.py -- BIT-PARALLEL ideal-lattice DP for the tight test.

Replaces the 2^n Python scan of ideal_dp.ideal_face / ideal_lattice with:
  * the ideal INDICATOR of P as one big integer over 2^n bit positions
    (bit S set <=> S is an ideal), built with n^2/4 big-int ANDs;
  * the ideal LIST extracted from that integer with a byte table
    (O(2^n/8 + |J|) instead of a Python-level 2^n loop);
  * the same lext DP and pair--cut accumulation as ideal_face2 (which is the
    reference semantics: total = #linear extensions, cnt[x*n+y] = #LEs with
    x before y).

Faces: exact equality against ideal_face and ideal_face2 on every class
n<=7 and on samples at n=8..10, plus us/poset on the same samples.
GP841: every number printed is computed here.
"""
import sys, time, json
from pathlib import Path

sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import ideal_dp as D

DATA = Path("C:/Users/user/shop4/data")
OUT = DATA / "theattempt-1204"
PC = [bin(i).count("1") for i in range(1 << 13)]
BITS = [tuple(D.bits(m)) for m in range(1 << 13)]

_BV = {}


def _bitvec(n, i, val):
    """Integer whose bit S is set iff ((S >> i) & 1) == val, for S < 2^n."""
    width = 1 << i
    block = (1 << width) - 1
    if val == 0:
        block <<= width
    period = width << 1
    v = block
    span = period
    while span < (1 << n):
        v |= v << span
        span <<= 1
    return v


def _tables(n):
    t = _BV.get(n)
    if t is None:
        t = ([[_bitvec(n, i, 1), _bitvec(n, i, 0)] for i in range(n)],
             (1 << (1 << n)) - 1)
        _BV[n] = t
    return t


SCAN = [tuple(i for i in range(8) if (b >> i) & 1) for b in range(256)]


def ideal_indicator(down, n):
    """Big int: bit S = 1 iff S is a down-closed subset of [n]."""
    A, allm = _tables(n)
    I = allm
    for i in range(n):
        d = down[i]
        while d:
            b = d & -d
            d ^= b
            I &= ~(A[i][1] & A[b.bit_length() - 1][0])
    return I


def ideal_list_from_bits(I, n):
    """Extract the ideal masks from the indicator, ascending."""
    nb = (1 << n) // 8
    raw = I.to_bytes(nb, "little")
    out = []
    base = 0
    ap = out.append
    for byte in raw:
        if byte:
            for k in SCAN[byte]:
                ap(base + k)
        base += 8
    return out


def ideal_face_bitset(down, n):
    """Same output as ideal_dp.ideal_face2, with the ideal lattice from bits."""
    FULL = (1 << n) - 1
    size = 1 << n
    ups = [0] * n
    for j in range(n):
        for i in BITS[down[j]]:
            ups[i] |= 1 << j
    ids_p = ideal_list_from_bits(ideal_indicator(down, n), n)
    ids_q = ideal_list_from_bits(ideal_indicator(ups, n), n)   # upsets of P
    lext_p = [0] * size
    lext_p[0] = 1
    for I in ids_p[1:]:
        t = 0
        ss = I
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if ups[i] & I == 0:
                t += lext_p[I ^ b]
        lext_p[I] = t
    lext_q = [0] * size
    lext_q[0] = 1
    maxs_q = {}
    for U in ids_q[1:]:
        t = 0
        ss = U
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if down[i] & U == 0:
                t += lext_q[U ^ b]
        lext_q[U] = t
    cnt = [0] * (n * n)
    for Dm in ids_p:
        C_ = FULL ^ Dm
        v = lext_p[Dm]
        if v == 0 or C_ not in set(ids_q):
            continue
        mm = 0
        ss = C_
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if down[i] & C_ == 0:
                mm |= b
        for y in BITS[mm]:
            w = v * lext_q[C_ ^ (1 << y)]
            if w:
                for x in BITS[Dm]:
                    cnt[x * n + y] += w
    return {"total": lext_p[FULL], "total_suf": lext_q[FULL], "cnt": cnt,
            "ideals": ids_p, "upsets": ids_q, "n": n}


def ideal_face_bitset2(down, n):
    """Faster variant: precomputed max-mask table keyed by complement."""
    FULL = (1 << n) - 1
    size = 1 << n
    ups = [0] * n
    for j in range(n):
        for i in BITS[down[j]]:
            ups[i] |= 1 << j
    ids_p = ideal_list_from_bits(ideal_indicator(down, n), n)
    ids_q = ideal_list_from_bits(ideal_indicator(ups, n), n)
    insp = bytearray(size)
    lext_p = [0] * size
    lext_p[0] = 1
    for I in ids_p:
        insp[I] = 1
    inq = bytearray(size)
    lext_q = [0] * size
    lext_q[0] = 1
    for U in ids_q:
        inq[U] = 1
    for Dm in ids_p[1:]:
        t = 0
        ss = Dm
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if ups[i] & Dm == 0:
                t += lext_p[Dm ^ b]
        lext_p[Dm] = t
    for U in ids_q[1:]:
        t = 0
        ss = U
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if down[i] & U == 0:
                t += lext_q[U ^ b]
        lext_q[U] = t
    cnt = [0] * (n * n)
    for Dm in ids_p:
        C_ = FULL ^ Dm
        if not inq[C_]:
            continue
        v = lext_p[Dm]
        if v == 0:
            continue
        ss = C_
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if down[i] & C_ == 0:      # i minimal in C_ = P minus D
                w = v * lext_q[C_ ^ b]
                if w:
                    xx = Dm
                    while xx:
                        bx = xx & -xx
                        xx ^= bx
                        cnt[(bx.bit_length() - 1) * n + i] += w
    return {"total": lext_p[FULL], "total_suf": lext_q[FULL], "cnt": cnt,
            "ideals": ids_p, "upsets": ids_q, "n": n}


def bench(down, n, reps=20):
    t = {}
    t0 = time.perf_counter()
    for _ in range(reps):
        a = D.ideal_face(down, n)
    t["ideal_face"] = (time.perf_counter() - t0) / reps
    t0 = time.perf_counter()
    for _ in range(reps):
        b = D.ideal_face2(down, n)
    t["ideal_face2"] = (time.perf_counter() - t0) / reps
    t0 = time.perf_counter()
    for _ in range(reps):
        c = ideal_face_bitset2(down, n)
    t["bitset2"] = (time.perf_counter() - t0) / reps
    ok = (a["total"] == b["total"] == c["total"] and a["cnt"] == b["cnt"] == c["cnt"])
    return t, ok, a["total"]
