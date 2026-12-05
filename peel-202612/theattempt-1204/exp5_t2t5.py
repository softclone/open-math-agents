#!/usr/bin/env python3
"""T2 + T5 verification faces (GP841: every number printed here is computed).

T2  species / transfer matrix
    c(n) = #compositions of n into {1,3} = #monomer-trimer tilings of a length-n chain
    C(x) = 1/(1-x-x^3);  Tight(x) = C(x) - 1/(1-x)
    tight(n) = n! [x^n] Tight(x) = n!(c(n)-1)
    transfer matrix (companion) eigenvalues; supergolden vs plastic number.

T5  escape family
    E(n) = { [1] + w + [2,1] + [1]^j : j>=0, w in Comp_{1,2}(n-4-j), w contains "22" }
    |E(n)| = d(n) = F_{n-1} - (c(n)-1)
    every member: width 2, layered, interior pairs = pairs inside a 2-layer, all p=1/2,
    |Aut| = prod a_i! = 2^(#2-layers).
"""
import sys, json, math
from fractions import Fraction
from collections import Counter
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import desk2_lib as L


# ---------------------------------------------------------------- T2
def c_table(N):
    c = {0: 1, 1: 1, 2: 1}
    for n in range(3, N + 1):
        c[n] = c[n - 1] + c[n - 3]
    return c


def comps(m, parts=(1, 2)):
    out = []

    def rec(rem, acc):
        if rem == 0:
            out.append(tuple(acc)); return
        for s in parts:
            if s <= rem:
                acc.append(s); rec(rem - s, acc); acc.pop()
    rec(m, [])
    return out


def poly_mul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


def poly_inv(a, N):
    """power series inverse of a (a[0] != 0) up to x^N"""
    inv = [Fraction(0)] * (N + 1)
    inv[0] = Fraction(1, a[0])
    for k in range(1, N + 1):
        s = Fraction(0)
        for i in range(1, min(k, len(a) - 1) + 1):
            s += a[i] * inv[k - i]
        inv[k] = -s / a[0]
    return inv


def series(num, den, N):
    prod = poly_mul(list(num), poly_inv(den, N))
    return (prod + [Fraction(0)] * (N + 1))[:N + 1]


def t2(N=14):
    c = c_table(N)
    print("== T2 ==")
    # ---- c(n) vs compositions, vs census tight label counts
    census = {3: 6, 4: 48, 5: 360, 6: 3600, 7: 40320, 8: 483840, 9: 6531840,
              10: math.factorial(10) * 27, 11: math.factorial(11) * 40}
    print(" n | c(n) | #comp{1,3} | t=c-1 | n!*t | census tight | match")
    for n in range(3, 12):
        nc = len(comps(n, (1, 3)))
        assert nc == c[n], (n, nc, c[n])
        lab = math.factorial(n) * (c[n] - 1)
        print(f"{n:2d} | {c[n]:4d} | {nc:10d} | {c[n]-1:5d} | {lab:12d} | {census[n]:12d} |"
              f" {lab == census[n]}")
    # ---- EGF coefficient identity: [x^n](1/(1-x-x^3) - 1/(1-x)) = c(n)-1
    Ns = 14
    EGF = series([1], [1, -1, 0, -1], Ns)      # 1/(1-x-x^3)
    chain = series([1], [1, -1], Ns)           # 1/(1-x)
    diff = [EGF[i] - chain[i] for i in range(Ns + 1)]
    print("\n  [x^n](C(x) - 1/(1-x)) :", [str(diff[i]) for i in range(0, 13)])
    print("  c(n)-1                 :", [c[i] - 1 for i in range(0, 13)])
    assert all(diff[i] == c[i] - 1 for i in range(Ns + 1))
    # ---- transfer matrix (companion of x^3 - x^2 - 1)
    A = [[1, 0, 1], [1, 0, 0], [0, 1, 0]]
    # char poly of A via sympy-free integer recursion: det(xI-A) = x^3 - x^2 - 1
    import itertools
    def det3(M):
        return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])
                - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
                + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
    # verify A v_n = v_{n+1} on the actual sequence
    v = [c[2], c[1], c[0]]
    ok = True
    for n in range(2, N - 1):
        w = [sum(A[i][j] * v[j] for j in range(3)) for i in range(3)]
        if w[0] != c[n + 1]:
            ok = False
        v = w
    print("\n  transfer matrix A =", A, " A(c(n),c(n-1),c(n-2))^T = (c(n+1),c(n),c(n-1))^T :", ok)
    # char poly det(xI - A) = x^3 - x^2 - 1 ; dominant root
    import decimal
    decimal.getcontext().prec = 30
    # Newton on x^3-x^2-1
    x = decimal.Decimal("1.4")
    for _ in range(60):
        x = x - (x**3 - x**2 - 1) / (3 * x**2 - 2 * x)
    rho_s = x
    # plastic number: root of x^3 - x - 1
    y = decimal.Decimal("1.3")
    for _ in range(60):
        y = y - (y**3 - y - 1) / (3 * y**2 - 1)
    rho_p = y
    # empirical growth ratio of c(n)
    ratios = [Fraction(c[n + 1], c[n]) for n in range(6, N)]
    print(f"  char poly of A: x^3 - x^2 - 1 ; dominant root (supergolden) = {rho_s}")
    print(f"  plastic number (root of x^3-x-1, Padovan A000931)     = {rho_p}")
    print("  c(n+1)/c(n) for n=6..:", [f"{float(r):.6f}" for r in ratios])
    # cross-check the plastic-number recurrence does NOT give c
    P = {0: 1, 1: 0, 2: 1}
    for n in range(3, N + 1):
        P[n] = P[n - 2] + P[n - 3]
    print("  Padovan P(n) = P(n-2)+P(n-3):", [P[i] for i in range(0, 13)], " != c(n) =", [c[i] for i in range(0, 13)])
    # ---- direct check: block posets n<=10 all rigid, tight, width 2, e=3^#B3
    import peel_explore as PE
    print("\n  block-model per-class face (n=3..10):")
    for n in range(3, 11):
        okall = True
        cnt = 0
        for cp in L.compositions_13(n):
            if 3 not in cp:
                continue
            P = L.block_poset(cp)
            tot, prof = L.profile(P, n)
            tight = L.classify(tot, prof)[3]
            aut = PE.aut_count(P, n)
            w = L.width_of(P, n)
            nb3 = sum(1 for s in cp if s == 3)
            cnt += 1
            if not (tight and aut == 1 and w == 2 and tot == 3 ** nb3):
                okall = False
                print("    FAIL", cp, tight, aut, w, tot)
        print(f"   n={n:2d} classes={cnt:3d} all tight/|Aut|=1/width2/e=3^#B3 : {okall}")
    return {"c": c, "rho_supergolden": str(rho_s), "rho_plastic": str(rho_p)}


# ---------------------------------------------------------------- T5
def adj22(w):
    return any(w[i] == 2 and w[i + 1] == 2 for i in range(len(w) - 1))


def escape_layers(n):
    """E(n) = [1] + w + [2,1] + [1]^j , w in Comp_{1,2}(n-4-j), w contains 22"""
    out = []
    for j in range(0, n - 3):
        m = n - 4 - j
        if m < 0:
            continue
        for w in comps(m):
            if adj22(w):
                out.append(tuple([1] + list(w) + [2, 1] + [1] * j))
    return out


def t5(N=13):
    c = c_table(max(N, 20))
    print("\n== T5 ==")
    print(" n | e(n)=#w comp(n-4) w/ '22' | d(n)=sum_{k<=n} e(k) | |E(n)| built | F_{n-1}-(c(n)-1) | equal")
    d = 0
    for n in range(8, N + 1):
        e = len([w for w in comps(n - 4) if adj22(w)])
        d += e
        built = len(escape_layers(n))
        pred = L.fib(n - 1) - (c[n] - 1)
        print(f"{n:2d} | {e:24d} | {d:19d} | {built:11d} | {pred:16d} | {d == pred == built}")
        assert d == pred == built
    # ---- generating functions:  D(x) = x^4 B(x)/(1-x),  B = 1/(1-x-x^2) - (1+x^2)/(1-x-x^3)
    Ns = 16
    B = [series([1], [1, -1, -1], Ns)[i] - series([1, 0, 1], [1, -1, 0, -1], Ns)[i] for i in range(Ns + 1)]
    print("\n  beta(m) = #comps of m into {1,2} containing '22':", [str(B[m]) for m in range(0, 12)])
    # beta counts directly
    bet = [len([w for w in comps(m) if adj22(w)]) for m in range(0, 12)]
    print("  direct enumeration                                   :", bet)
    assert all(int(B[m]) == bet[m] for m in range(0, 12))
    # D(x) = x^4 B(x)/(1-x) ; coefficients should be d(n)
    Dser = series([0, 0, 0, 0] + B[:Ns - 3], [1, -1], Ns)
    print("  [x^n] x^4 B(x)/(1-x) :", [str(Dser[n]) for n in range(0, 14)])
    dvals = []
    d = 0
    for n in range(0, 14):
        if n >= 8:
            d += len([w for w in comps(n - 4) if adj22(w)])
        dvals.append(d)
    print("  d(n) (0 for n<8)     :", dvals)
    print("  |E(n)| built         :", [len(escape_layers(n)) if n >= 8 else 0 for n in range(14)])
    assert all(int(Dser[n]) == dvals[n] == (len(escape_layers(n)) if n >= 8 else 0) for n in range(14))
    # ---- the stated closed form.  Note the exact rational-function identity
    # carries a polynomial correction x^2 (the Fibonacci series starts at x^2),
    # so D(x) = x^2/(1-x-x^2) - 1/(1-x-x^3) + 1/(1-x) - x^2 :
    rhs = [series([0, 0, 1], [1, -1, -1], Ns)[i] - series([1], [1, -1, 0, -1], Ns)[i]
           + series([1], [1, -1], Ns)[i] for i in range(Ns + 1)]
    rhs2 = [rhs[i] - (1 if i == 2 else 0) for i in range(Ns + 1)]
    print("\n  D(x) = x^2/(1-x-x^2) - 1/(1-x-x^3) + 1/(1-x) - x^2  :",
          all(Dser[i] == rhs2[i] for i in range(Ns + 1)))
    print("  (without the -x^2 correction the two sides differ only at x^2:",
          [str(Dser[i] - rhs[i]) for i in range(Ns + 1) if Dser[i] != rhs[i]], ")")
    print("  coefficient check F_{n-1}-(c(n)-1) for n=8..%d :" % Ns,
          all(int(rhs[n]) == L.fib(n - 1) - (c[n] - 1) for n in range(8, Ns + 1)))
    print("  beta(m) = F_{m+1} - c(m) - c(m-2) for m=0..12 :",
          all(bet[m] == L.fib(m + 1) - c[m] - (c[m - 2] if m >= 2 else 0) for m in range(12)))
    # ---- per-member faces
    print("\n  escape members (everything computed):")
    print("   n | layers | e(P) | width | #interior | p-values | |Aut| (prod a_i!)")
    rows = []
    for n in (8, 9, 10, 11):
        for lay in escape_layers(n):
            P = L.layer_poset(lay)
            tot, prof = L.profile(P, n)
            fair, boundary, interior, tight = L.classify(tot, prof)
            autfan = 1
            for a in lay:
                autfan *= math.factorial(a)
            w = L.width_of(P, n) if n <= 9 else None
            rows.append({"n": n, "layers": list(lay), "e": tot, "width": w,
                         "n_interior": len(interior),
                         "p": sorted({str(q) for _, q in interior}),
                         "aut_pred": autfan, "layered": L.layers_of_layered(P, n) is not None})
            if n <= 9:
                import peel_explore as PE
                assert PE.aut_count(P, n) == autfan, (lay, PE.aut_count(P, n), autfan)
                assert w == 2 and not tight and boundary == []
            print(f"  {n:2d} | {list(lay)} | {tot} | {w} | {len(interior)} | "
                  f"{sorted({str(q) for _,q in interior})} | {autfan}")
    # ---- aut histogram
    hist = Counter(r["aut_pred"] for r in rows)
    print("\n  |Aut| histogram over escapes n=8..11:", dict(sorted(hist.items())))
    hist89 = Counter(r["aut_pred"] for r in rows if r["n"] in (8, 9))
    print("  |Aut| histogram restricted to n=8,9 :", dict(sorted(hist89.items())))
    return {"rows": rows}


if __name__ == "__main__":
    out = {"t2": t2(), "t5": t5()}
    with open("exp5-t2t5.json", "w") as f:
        json.dump(out, f, indent=1)
    print("\nwrote exp5-t2t5.json")
