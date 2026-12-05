#!/usr/bin/env python3
"""Exhaustive labeled-poset census for the 1/3-2/3 fair-pair conjecture.

Two INDEPENDENT enumerations of all labeled posets on n points:
  A) recursive extension: a poset on [k+1] restricts to a poset on [k];
     the new element k+1 is determined by (D, U) = (strict downset below it,
     strict upset above it), D a downset, U an upset, D subset of inter(U)
     (which implies disjointness and all cross-relations D x U).
  B) brute force over all 3^(n(n-1)/2) antisymmetric relations, keeping
     exactly the transitive ones (bitset check).
The two sets must be EQUAL (checked for n<=6). Counts cross-checked against
OEIS A001035 (1,1,3,19,219,4231,130023,6129859,...).

Per poset: linear-extension counts by subset DP (peel minimal elements),
pair counts by the downset-cut decomposition:
  #extensions with x before y = sum over downsets D containing x, with y
  minimal in the complement C, of dp[D] * dp[C minus {y}].
All probabilities exact (integer cross-multiplication, no floats).
"""
import json
import time
from fractions import Fraction
from pathlib import Path

OEIS_A001035 = {0: 1, 1: 1, 2: 3, 3: 19, 4: 219, 5: 4231, 6: 130023, 7: 6129859}


def gen_posets(n):
    """Method A: yield each labeled poset exactly once, as a tuple of strict
    downset bitmasks down[i] = {j : j < i}."""
    level = [()]
    for k in range(n):
        nxt = []
        full = (1 << k) - 1
        for down in level:
            up = [0] * k
            for i in range(k):
                d = down[i]
                while d:
                    b = d & -d
                    up[b.bit_length() - 1] |= 1 << i
                    d ^= b
            downs = []
            for D in range(1 << k):
                ok = True
                dd = D
                while dd:
                    b = dd & -dd
                    i = b.bit_length() - 1
                    dd ^= b
                    if down[i] & ~D:
                        ok = False
                        break
                if ok:
                    downs.append(D)
            ups = []
            for U in range(1 << k):
                ok = True
                inter = full
                uu = U
                while uu:
                    b = uu & -uu
                    i = b.bit_length() - 1
                    uu ^= b
                    if up[i] & ~U:
                        ok = False
                        break
                    inter &= down[i]
                if ok:
                    ups.append((U, inter))
            bitk = 1 << k
            for D in downs:
                for U, inter in ups:
                    if D & ~inter == 0:
                        nd = list(down) + [D]
                        uu = U
                        while uu:
                            b = uu & -uu
                            nd[b.bit_length() - 1] |= bitk
                            uu ^= b
                        nxt.append(tuple(nd))
        level = nxt
    return level


def brute_posets(n):
    """Method B: all 3^(n(n-1)/2) antisymmetric relations, transitivity filter."""
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    res = set()
    down = [0] * n

    def rec(k):
        if k == len(pairs):
            for i in range(n):
                di = down[i]
                dd = di
                while dd:
                    b = dd & -dd
                    dd ^= b
                    if down[b.bit_length() - 1] & ~di:
                        return
            res.add(tuple(down))
            return
        i, j = pairs[k]
        rec(k + 1)                      # incomparable
        down[j] |= 1 << i               # i < j
        rec(k + 1)
        down[j] ^= 1 << i
        down[i] |= 1 << j               # j < i
        rec(k + 1)
        down[i] ^= 1 << j

    rec(0)
    return res


def analyze(down, n):
    """Return (total extensions, cnt) with cnt[x*n+y] = #extensions, x before y."""
    full = (1 << n) - 1
    size = 1 << n
    dp = [0] * size
    dp[0] = 1
    for S in range(1, size):
        t = 0
        ss = S
        while ss:
            b = ss & -ss
            ss ^= b
            if down[b.bit_length() - 1] & S == 0:
                t += dp[S ^ b]
        dp[S] = t
    total = dp[full]
    cnt = [0] * (n * n)
    for D in range(size):
        ok = True
        dd = D
        while dd:
            b = dd & -dd
            dd ^= b
            if down[b.bit_length() - 1] & ~D:
                ok = False
                break
        if not ok:
            continue
        C = full ^ D
        mm = C
        while mm:
            b = mm & -mm
            y = b.bit_length() - 1
            mm ^= b
            if down[y] & C == 0:
                w = dp[D] * dp[C ^ b]
                if w:
                    xx = D
                    base = y
                    while xx:
                        bx = xx & -xx
                        xx ^= bx
                        cnt[(bx.bit_length() - 1) * n + base] += w
    return total, cnt


def rel_list(down, n):
    return [(i, j) for j in range(n) for i in range(n) if down[j] >> i & 1]


def census(n, crosscheck=True, progress_every=20000):
    t0 = time.time()
    posets = gen_posets(n)
    t_gen = time.time() - t0
    expected = OEIS_A001035.get(n)
    assert expected is None or len(posets) == expected, \
        f"n={n}: generated {len(posets)}, OEIS A001035 says {expected}"
    if crosscheck:
        tb = time.time()
        bset = brute_posets(n)
        t_brute = time.time() - tb
        assert bset == set(posets), f"n={n}: enumeration methods disagree"
    else:
        t_brute = None

    total_orders = 0
    counterexamples = []
    tight = []
    boundary_poset_count = 0
    fair_pair_hist = {}
    best_hist = {}
    n_fair_pairs_total = 0
    n_boundary_pairs_total = 0
    ext_hist = {}
    t1 = time.time()
    for idx, down in enumerate(posets):
        total, cnt = analyze(down, n)
        # internal consistency: complementary pair counts sum to total;
        # comparable pairs are 0 or total.
        for x in range(n):
            for y in range(x + 1, n):
                cxy, cyx = cnt[x * n + y], cnt[y * n + x]
                assert cxy + cyx == total, (n, down, x, y, cxy, cyx, total)
                if (down[y] >> x & 1) or (down[x] >> y & 1):
                    assert cxy in (0, total), (n, down, x, y)
        is_total = all((down[y] >> x & 1) or (down[x] >> y & 1)
                       for x in range(n) for y in range(x + 1, n))
        if is_total:
            total_orders += 1
            continue
        fair = []
        boundary = []
        interior = []
        for x in range(n):
            for y in range(x + 1, n):
                c = cnt[x * n + y]
                if 3 * c >= total and 3 * c <= 2 * total:
                    p = Fraction(c, total)
                    fair.append((x, y, c, p))
                    if 3 * c == total or 3 * c == 2 * total:
                        boundary.append((x, y, c, p))
                    else:
                        interior.append((x, y, c, p))
        if not fair:
            counterexamples.append({"down": list(down), "extensions": total})
            continue
        n_fair_pairs_total += len(fair)
        n_boundary_pairs_total += len(boundary)
        if boundary:
            boundary_poset_count += 1
        for _, _, _, p in fair:
            fair_pair_hist[str(p)] = fair_pair_hist.get(str(p), 0) + 1
        best = min(fair, key=lambda t: abs(t[3] - Fraction(1, 2)))[3]
        best_hist[str(best)] = best_hist.get(str(best), 0) + 1
        ext_hist[total] = ext_hist.get(total, 0) + 1
        if not interior:
            tight.append({
                "down": list(down),
                "relations": rel_list(down, n),
                "extensions": total,
                "fair_pairs": [{"x": x, "y": y, "count": c, "p": str(p)}
                               for x, y, c, p in fair],
            })
        if progress_every and (idx + 1) % progress_every == 0:
            print(f"  n={n}: {idx+1}/{len(posets)} analyzed "
                  f"({time.time()-t1:.1f}s)", flush=True)
    t_an = time.time() - t1
    non_total = len(posets) - total_orders
    result = {
        "n": n,
        "total_posets": len(posets),
        "oeis_a001035_expected": expected,
        "total_orders": total_orders,
        "non_total_posets": non_total,
        "counterexample_count": len(counterexamples),
        "counterexamples": counterexamples,
        "verdict": ("ZERO COUNTEREXAMPLES: every non-total labeled poset on "
                    f"{n} points has a pair with 1/3 <= p <= 2/3"
                    if not counterexamples else "COUNTEREXAMPLES FOUND"),
        "posets_with_boundary_fair_pair": boundary_poset_count,
        "tight_posets_all_fair_pairs_on_boundary": len(tight),
        "tight_posets": tight,
        "fair_pair_probability_histogram": dict(sorted(
            fair_pair_hist.items(), key=lambda kv: Fraction(kv[0]))),
        "best_fair_pair_histogram": dict(sorted(
            best_hist.items(), key=lambda kv: Fraction(kv[0]))),
        "total_fair_pairs": n_fair_pairs_total,
        "total_boundary_fair_pairs": n_boundary_pairs_total,
        "extension_count_histogram": {str(k): v for k, v in sorted(ext_hist.items())},
        "timing_s": {"generation": round(t_gen, 2),
                     "brute_crosscheck": round(t_brute, 2) if t_brute else None,
                     "analysis": round(t_an, 2)},
        "crosscheck": {
            "method": "recursive (D,U)-extension vs brute-force 3^(n(n-1)/2) "
                      "antisymmetric relations + transitivity filter",
            "sets_equal": bool(crosscheck),
            "count_matches_oeis_a001035": len(posets) == expected,
        },
    }
    return result


def main():
    outdir = Path("C:/Users/user/shop4/data")
    outdir.mkdir(parents=True, exist_ok=True)
    results = {}
    for n in (4, 5, 6):
        print(f"=== census n={n} ===", flush=True)
        r = census(n, crosscheck=True)
        results[f"n{n}"] = r
        print(f"n={n}: posets={r['total_posets']} non_total={r['non_total_posets']} "
              f"counterexamples={r['counterexample_count']} "
              f"tight={r['tight_posets_all_fair_pairs_on_boundary']} "
              f"boundary_posets={r['posets_with_boundary_fair_pair']} "
              f"timing={r['timing_s']}", flush=True)
    doc = {
        "conjecture": "1/3-2/3 (fair-pair): every finite non-total poset has a pair "
                      "x,y with P(x before y in a uniform random linear extension) "
                      "in [1/3, 2/3].",
        "method": "exhaustive census of ALL labeled posets; subset-DP linear-extension "
                  "counts; exact rational pair probabilities via downset-cut "
                  "decomposition; two independent enumeration methods cross-checked "
                  "for set equality; counts cross-checked vs OEIS A001035.",
        "note_on_brief_counts": "The task brief quoted n=5: 4283 and n=6: 138026 "
                                "labeled posets. The true counts (OEIS A001035, and "
                                "both independent enumerations here) are n=5: 4231 "
                                "and n=6: 130023. The brief's numbers do not match "
                                "the labeled-poset sequence.",
        "generated_by": "shop4/scripts/census_n56.py",
        "results": results,
    }
    p = outdir / "census-n56.json"
    p.write_text(json.dumps(doc, indent=1))
    print(f"WROTE {p} ({p.stat().st_size} bytes)", flush=True)


if __name__ == "__main__":
    main()
