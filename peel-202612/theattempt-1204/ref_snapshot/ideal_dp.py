#!/usr/bin/env python3
r"""
Order-ideal DP counter for the 1/3-2/3 fair-pair census (comprehension rig).

Representation (same as census_n56.py): poset on Fin n as strict downsets
`down[i] = {j : j < i}` as an n-bit mask.

THE RIG.  Two DPs over the ideal lattice J(P) (bitmask subsets of Fin n):

  prefix DP   lext_id[I]  = # linear extensions of the ideal I,
              computed ONLY on ideals (I downward-closed):
              lext_id[I] = sum over MAXIMAL i in I of lext_id[I \ {i}]
  suffix DP   lext_up[U]  = # linear extensions of the UPSET U (the
              complement of an ideal = an upward-closed set):
              lext_up[U] = sum over MINIMAL i in U of lext_up[U \ {i}]

  Ideal test in O(1) per subset via the incremental union
      ord_[S] = OR_{i in S} down[i],   S is an ideal  <=>  ord_[S] & ~S == 0
  (the census rig re-tests every subset with an inner bit loop; this is the
  main algorithmic win, plus iterating ONLY ideals for the pair face).

  PAIR FACE (suffix sums over the ideal chain):
      #(exts with x before y) = sum over ideals D, y minimal in C = P\D,
                               x in D  of  lext_id[D] * lext_up[C \ {y}]
  i.e. for fixed y a zeta/suffix sum of the cut weight over the ideals
  containing x.  Identity checked per y: sum over ALL such cuts = #ext(P).

Self-duality check: #ext(P) computed from the prefix DP equals the value
from the suffix DP (lext_id[full] == lext_up[full]) for every poset.

Modes:
  validate  recompute census faces from the JSON + relation lists, assert equality
  speed     time ideal-DP vs the census rig's enumeration+analysis on n=6 / n=7
  mine      recurrence faces per n: #ideals, #max_ideals, #covers, #min/#maximals,
            ext factorization, band-rider correlations, power-of-2 class,
            series/parallel product identities, divisibility tests
  permcheck brute n! permutation cross-check for small n
"""
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

SCRIPTS = Path("C:/Users/user/shop4/scripts")
DATA = Path("C:/Users/user/shop4/data")
sys.path.insert(0, str(SCRIPTS))
import census_n56 as C  # the existing enumeration rig (rig-reuse rule)

CENSUS_PATH = DATA / "census-n56.json"


# ---------------------------------------------------------------- masks
def bits(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m ^= b


def down_from_relations(rels, n):
    down = [0] * n
    for i, j in rels:
        down[j] |= 1 << i
    return tuple(down)


def covers(down, n):
    """Cover pairs of the Hasse diagram: i < j with nothing strictly between."""
    cv = []
    for j in range(n):
        dj = down[j]
        for i in bits(dj):
            bi = 1 << i
            # is i covered by j?  no k in dj\{i} with i in down[k]
            kk = dj ^ bi
            covered = False
            while kk:
                b = kk & -kk
                kk ^= b
                if down[b.bit_length() - 1] & bi:
                    covered = True
                    break
            if not covered:
                cv.append((i, j))
    return cv


def factorize(m):
    f = {}
    d = 2
    while d * d <= m:
        while m % d == 0:
            f[d] = f.get(d, 0) + 1
            m //= d
        d += 1 if d == 2 else 2
    if m > 1:
        f[m] = f.get(m, 0) + 1
    return f


def is_power_of_two(m):
    return m > 0 and (m & (m - 1)) == 0


# ---------------------------------------------------------------- core DP
def ideal_face(down, n):
    """Ideal-lattice DP.

    returns dict:
      total     #linear extensions (prefix DP over ideals of P)
      total_suf #linear extensions (suffix DP over upsets of P)  [dual check]
      cnt       length n*n list, cnt[x*n+y] = #exts with x strictly before y
      ideals    list of ideal masks
      upsets    list of upset masks
      mins      mins[U] = mask of minimal elements of U (for upsets U)
    """
    full = (1 << n) - 1
    size = 1 << n
    up = [0] * n
    for j in range(n):
        d = down[j]
        while d:
            b = d & -d
            d ^= b
            up[b.bit_length() - 1] |= 1 << j

    # ---- enumerate ideals + upsets, O(1) test per subset via incremental OR
    ord_d = [0] * size
    ord_u = [0] * size
    is_id = [False] * size
    is_up = [False] * size
    is_id[0] = True
    is_up[0] = True
    ideals = [0]
    upsets = [0]
    for S in range(1, size):
        b = S & -S
        i = b.bit_length() - 1
        prev = S ^ b
        od = ord_d[prev] | down[i]
        ou = ord_u[prev] | up[i]
        ord_d[S] = od
        ord_u[S] = ou
        rest = full ^ S
        if od & rest == 0:
            is_id[S] = True
            ideals.append(S)
        if ou & rest == 0:
            is_up[S] = True
            upsets.append(S)

    # ---- prefix DP on ideals (peel MAXIMAL element: i maximal in I <=> up[i]&I==0)
    lext_id = [0] * size
    lext_id[0] = 1
    for I in ideals[1:]:
        t = 0
        ss = I
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if up[i] & I == 0:           # i maximal in I
                t += lext_id[I ^ b]
        lext_id[I] = t

    # ---- suffix DP on upsets (peel MINIMAL element) + minimal masks
    lext_up = [0] * size
    mins = [0] * size
    lext_up[0] = 1
    for U in upsets[1:]:
        t = 0
        mm = 0
        ss = U
        while ss:
            b = ss & -ss
            ss ^= b
            i = b.bit_length() - 1
            if down[i] & U == 0:          # i minimal in U
                mm |= b
                t += lext_up[U ^ b]
        lext_up[U] = t
        mins[U] = mm

    # ---- pair face via suffix sums over the ideal chain
    cnt = [0] * (n * n)
    for D in ideals:
        C_ = full ^ D
        ys = mins[C_]
        if ys == 0:
            continue
        v = lext_id[D]
        if v == 0:
            continue
        for y in bits(ys):
            b = 1 << y
            w = v * lext_up[C_ ^ b]
            if w:
                xx = D
                while xx:
                    bx = xx & -xx
                    xx ^= bx
                    cnt[(bx.bit_length() - 1) * n + y] += w

    return {
        "total": lext_id[full],
        "total_suf": lext_up[full],
        "cnt": cnt,
        "ideals": ideals,
        "upsets": upsets,
        "lext_id": lext_id,
        "lext_up": lext_up,
        "mins": mins,
        "up": up,
        "full": full,
        "n": n,
        "down": down,
    }


BITS_CACHE = [tuple(bits(m)) for m in range(256)]


def ideal_lattice(downs, n):
    """DFS-enumerate the ideal lattice J(P) of the poset with strict downsets
    `downs`: an ideal is reached from 0 by adding 'addable' elements i
    (downs[i] subset of I).  No 2^n scan.

    returns (ideals sorted ascending, lext table by mask, maxs list by mask,
    ups = strict upset masks)."""
    FULL = (1 << n) - 1
    size = 1 << n
    ups = [0] * n
    for j in range(n):
        for i in BITS_CACHE[downs[j]]:
            ups[i] |= 1 << j
    seen = [False] * size
    seen[0] = True
    ideals = [0]
    li = 0
    while li < len(ideals):
        I = ideals[li]
        li += 1
        for i in BITS_CACHE[FULL ^ I]:
            J = I | (1 << i)
            if seen[J]:
                continue
            if downs[i] & ~I == 0:
                seen[J] = True
                ideals.append(J)
    ideals.sort()
    lext = [0] * size
    lext[0] = 1
    maxs = [[] for _ in range(size)]
    for I in ideals[1:]:
        t = 0
        ms = []
        for i in BITS_CACHE[I]:
            if ups[i] & I == 0:            # i maximal in I
                ms.append(i)
                t += lext[I ^ (1 << i)]
        lext[I] = t
        maxs[I] = ms
    return ideals, lext, maxs, ups


def ideal_face2(down, n):
    """Fast ideal-lattice DP.  Prefix DP over J(P), suffix DP over J(P^op)
    (= upsets of P); maximal elements in P^op are the minimal elements in P,
    so the cut face needs no extra scan.  Same output shape as ideal_face."""
    FULL = (1 << n) - 1
    size = 1 << n
    ids_p, lext_p, maxs_p, ups = ideal_lattice(down, n)
    ids_q, lext_q, maxs_q, _u = ideal_lattice(ups, n)
    mins = [0] * size
    for U in ids_q:
        m = 0
        for i in maxs_q[U]:
            m |= 1 << i
        mins[U] = m
    cnt = [0] * (n * n)
    for D in ids_p:
        C_ = FULL ^ D
        ys = maxs_q[C_]                    # minimal elements of C_ in P
        if not ys:
            continue
        v = lext_p[D]
        if v == 0:
            continue
        for y in ys:
            w = v * lext_q[C_ ^ (1 << y)]
            if w:
                for x in BITS_CACHE[D]:
                    cnt[x * n + y] += w
    return {
        "total": lext_p[FULL],
        "total_suf": lext_q[FULL],
        "cnt": cnt,
        "ideals": ids_p,
        "upsets": ids_q,
        "lext_id": lext_p,
        "lext_up": lext_q,
        "mins": mins,
        "up": ups,
        "full": FULL,
        "n": n,
        "down": down,
    }


def cut_identity(f):
    r"""For every y: sum over cuts (D ideal, y minimal in P minus D) of
    lext_id[D]*lext_up[(P minus D) minus {y}] == #ext(P).  Returns (#checked, #bad)."""
    n, full = f["n"], f["full"]
    down, lext_id, lext_up, mins = f["down"], f["lext_id"], f["lext_up"], f["mins"]
    bad = 0
    for y in range(n):
        s = 0
        by = 1 << y
        for D in f["ideals"]:
            C_ = full ^ D
            if down[y] & C_ == 0 and (C_ & by):
                s += lext_id[D] * lext_up[C_ ^ by]
        if s != f["total"]:
            bad += 1
    return n, bad


# ---------------------------------------------------------------- faces
def pair_stats(down, n):
    """Fair-pair faces with the SAME tie-breaking as census_n56.analyze."""
    res = ideal_face(down, n)
    total = res["total"]
    cnt = res["cnt"]
    fair, boundary, interior = [], [], []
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
    best = min(fair, key=lambda t: abs(t[3] - Fraction(1, 2)))[3] if fair else None
    return res, total, fair, boundary, interior, best


def is_total_order(down, n):
    for x in range(n):
        for y in range(x + 1, n):
            if not ((down[y] >> x & 1) or (down[x] >> y & 1)):
                return False
    return True


def up_masks(down, n):
    up = [0] * n
    for j in range(n):
        d = down[j]
        while d:
            b = d & -d
            d ^= b
            up[b.bit_length() - 1] |= 1 << j
    return up


def induced(down, n, mask):
    """Relabel induced subposet on `mask` to Fin k, return its down tuple."""
    els = list(bits(mask))
    k = len(els)
    pos = {e: i for i, e in enumerate(els)}
    d2 = [0] * k
    for e in els:
        i = pos[e]
        for j in bits(down[e] & mask):
            d2[i] |= 1 << pos[j]
    return tuple(d2)


def comb(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(1, k + 1):
        r = r * (n - k + i) // i
    return r


def face_aggregates(posets, n):
    """Recompute every census face from the ideal-DP, same tie-breaking as
    census_n56.census()."""
    agg = {
        "total_posets": len(posets),
        "total_orders": 0,
        "counterexamples": 0,
        "boundary_posets": 0,
        "tight_posets": 0,
        "fair_pair_hist": {},
        "best_hist": {},
        "total_fair_pairs": 0,
        "total_boundary_fair_pairs": 0,
        "ext_hist": {},
        "dual_fail": 0,
        "cut_checked": 0,
        "cut_fail": 0,
        "recursion_fail": 0,
        "max_ideal_fail": 0,
        "band_ext3_fail": 0,
        "band_riders": 0,
    }
    for down in posets:
        f = ideal_face2(down, n)
        total = f["total"]
        if total != f["total_suf"]:
            agg["dual_fail"] += 1
        cn, cb = cut_identity(f)
        agg["cut_checked"] += cn
        agg["cut_fail"] += cb
        # #ext recursion: total = sum over minimal y of #ext(P minus {y}).
        # P minus {y} for y minimal is an UPSET, so lext_up gives it free.
        up = f["up"]
        s = 0
        for i in range(n):
            if down[i] == 0:
                s += f["lext_up"][((1 << n) - 1) ^ (1 << i)]
        if s != total:
            agg["recursion_fail"] += 1
        # maximal proper ideals  <->  maximal elements (complement = upset {m})
        n_max_ideals = 0
        for D in f["ideals"]:
            if D == f["full"]:
                continue
            c = f["full"] ^ D
            if c and (c & (c - 1)) == 0:      # complement is a singleton
                m = c.bit_length() - 1
                if up[m] == 0:
                    n_max_ideals += 1
        n_maximal = sum(1 for i in range(n) if up[i] == 0)
        if n_max_ideals != n_maximal:
            agg["max_ideal_fail"] += 1
        if is_total_order(down, n):
            agg["total_orders"] += 1
            continue
        agg["ext_hist"][total] = agg["ext_hist"].get(total, 0) + 1
        res, tot, fair, boundary, interior, best = pair_stats(down, n)
        if not fair:
            agg["counterexamples"] += 1
            continue
        agg["total_fair_pairs"] += len(fair)
        agg["total_boundary_fair_pairs"] += len(boundary)
        if boundary:
            agg["boundary_posets"] += 1
        for _, _, _, p in fair:
            agg["fair_pair_hist"][str(p)] = agg["fair_pair_hist"].get(str(p), 0) + 1
        agg["best_hist"][str(best)] = agg["best_hist"].get(str(best), 0) + 1
        if not interior:
            agg["tight_posets"] += 1
        if str(best) == "1/3":
            agg["band_riders"] += 1
            if total % 3:
                agg["band_ext3_fail"] += 1
    return agg


def saved_faces(doc, n):
    r = doc["results"][f"n{n}"]
    return {
        "total_posets": r["total_posets"],
        "total_orders": r["total_orders"],
        "counterexamples": r["counterexample_count"],
        "boundary_posets": r["posets_with_boundary_fair_pair"],
        "tight_posets": r["tight_posets_all_fair_pairs_on_boundary"],
        "fair_pair_hist": dict(r["fair_pair_probability_histogram"]),
        "best_hist": dict(r["best_fair_pair_histogram"]),
        "total_fair_pairs": r["total_fair_pairs"],
        "total_boundary_fair_pairs": r["total_boundary_fair_pairs"],
        "ext_hist": {int(k): v for k, v in r["extension_count_histogram"].items()},
    }


def validate(doc, ns=(4, 5, 6, 7)):
    """Face (1): dual-verify ideal-DP against saved census counts."""
    out = {"mode": "validate", "ns": list(ns), "faces": {}}
    for n in ns:
        t0 = time.time()
        posets = C.gen_posets(n)
        agg = face_aggregates(posets, n)
        saved = saved_faces(doc, n)
        cmp = {}
        for key in saved:
            a, b = agg[key], saved[key]
            ok = (a == b)
            cmp[key] = {"ideal_dp": a, "saved": b, "equal": ok}
        out["faces"][f"n{n}"] = {
            "comparison": cmp,
            "faces_equal": sum(1 for v in cmp.values() if v["equal"]),
            "faces_total": len(cmp),
            "dual_fail": agg["dual_fail"],
            "cut_checked": agg["cut_checked"],
            "cut_fail": agg["cut_fail"],
            "recursion_fail": agg["recursion_fail"],
            "max_ideal_fail": agg["max_ideal_fail"],
            "band_riders": agg["band_riders"],
            "band_ext3_fail": agg["band_ext3_fail"],
            "seconds": round(time.time() - t0, 2),
        }
        print(f"[validate n={n}] faces equal {out['faces'][f'n{n}']['faces_equal']}"
              f"/{out['faces'][f'n{n}']['faces_total']}  dual_fail={agg['dual_fail']} "
              f"cut_fail={agg['cut_fail']}/{agg['cut_checked']} "
              f"recursion_fail={agg['recursion_fail']} "
              f"max_ideal_fail={agg['max_ideal_fail']} "
              f"band_ext3_fail={agg['band_ext3_fail']}  "
              f"({time.time()-t0:.2f}s)", flush=True)
        # per-poset pair-face equality vs the census rig's own analyze()
        tb = time.time()
        import random
        random.seed(0xC0FFEE)
        k = min(len(posets), 4000)
        sample = random.sample(posets, k)
        mism = 0
        for down in sample:
            f = ideal_face2(down, n)
            at, ac = C.analyze(down, n)
            if f["total"] != at or f["cnt"] != ac:
                mism += 1
        out["faces"][f"n{n}"]["pairface_sample"] = {
            "sampled": k, "mismatches": mism, "seconds": round(time.time() - tb, 2)}
        print(f"[validate n={n}] pair-face vs census analyze on {k} sampled posets: "
              f"mismatches={mism} ({time.time()-tb:.2f}s)", flush=True)
        # saved tight_posets: rebuild from relation lists, compare saved counts
        tb = time.time()
        tcheck = tbad = 0
        for tp in doc["results"][f"n{n}"]["tight_posets"]:
            d = down_from_relations([tuple(r) for r in tp["relations"]], n)
            f = ideal_face2(d, n)
            tcheck += 1
            if f["total"] != tp["extensions"]:
                tbad += 1
                continue
            for fp in tp["fair_pairs"]:
                if f["cnt"][fp["x"] * n + fp["y"]] != fp["count"]:
                    tbad += 1
                    break
                x, y = fp["x"], fp["y"]
                if f["cnt"][y * n + x] + fp["count"] != f["total"]:
                    tbad += 1
                    break
        out["faces"][f"n{n}"]["tight_from_relations"] = {
            "checked": tcheck, "mismatches": tbad,
            "seconds": round(time.time() - tb, 2)}
        print(f"[validate n={n}] tight posets rebuilt from JSON relation lists: "
              f"checked={tcheck} mismatches={tbad} ({time.time()-tb:.2f}s)",
              flush=True)
    return out


def bench(n, rig, limit=None, progress=2_000_000):
    """Time one full analysis pass: rig 'ideal' (ideal_face, 2^n-scan version),
    'ideal2' (DFS ideal lattice), or 'census' (census_n56.analyze).
    Returns (seconds, posets, checksum)."""
    posets = C.gen_posets(n)
    if limit:
        posets = posets[:limit]
    t0 = time.time()
    chk = 0
    for k, down in enumerate(posets):
        if rig == "ideal":
            f = ideal_face(down, n)
            chk += f["total"] * 1_000_003 + f["cnt"][0]
        elif rig == "ideal2":
            f = ideal_face2(down, n)
            chk += f["total"] * 1_000_003 + f["cnt"][0]
        else:
            total, cnt = C.analyze(down, n)
            chk += total * 1_000_003 + cnt[0]
        if progress and (k + 1) % progress == 0:
            print(f"  [bench n={n} rig={rig}] {k+1}/{len(posets)} "
                  f"({time.time()-t0:.1f}s)", flush=True)
    dt = time.time() - t0
    return dt, len(posets), chk


def speed(n):
    res = {}
    for rig in ("ideal2", "ideal", "census"):
        t, k, chk = bench(n, rig)
        res[rig] = (t, chk)
        print(f"[speed n={n}] rig={rig} {t:.2f}s over {k} posets", flush=True)
    t_i2, c_i2 = res["ideal2"]
    t_i1, c_i1 = res["ideal"]
    t_c, c_c = res["census"]
    r = {
        "mode": "speed", "n": n, "posets": k,
        "ideal_dp2_s": round(t_i2, 2),
        "ideal_dp1_s": round(t_i1, 2),
        "census_rig_s": round(t_c, 2),
        "speedup_vs_census": round(t_c / t_i2, 3) if t_i2 else None,
        "speedup_v1_vs_census": round(t_c / t_i1, 3) if t_i1 else None,
        "checksums_equal": c_i2 == c_i1 == c_c,
    }
    print(f"[speed n={n}] ideal-DP(v2) {t_i2:.2f}s  ideal-DP(v1) {t_i1:.2f}s  "
          f"census-rig {t_c:.2f}s  speedup x{r['speedup_vs_census']} "
          f"(v1 x{r['speedup_v1_vs_census']})  checksums_equal="
          f"{r['checksums_equal']}", flush=True)
    return r


def recurrence(n, full_scan_limit=None, start=0):
    """Face (3b): ideal-lattice recurrence fingerprints.

    n<=6: full pass.  Identities tested per poset P:
      R1  #ext(P) = sum over MINIMAL i of #ext(P \\ {i})          (first peel)
      R2  #ext(P) = sum over MAXIMAL m of #ext(P \\ {m})          (last peel,
          i.e. sum over MAXIMAL PROPER IDEALS of their ext-count)
      R3  isolated element e (down[e]=up[e]=0):  #J(P) = 2 * #J(P minus e)
      R4  cut identity per y  (suffix-sum normalization of the pair face)
      R5  sum over all ordered pairs of #exts-with-x-before-y = C(n,2)*#ext(P)
    n<=6 extras:
      R6  isolated e: #ext(P) = n * #ext(P \\ {e})
      R7  #J(P\\{i}) divides #J(P) for every minimal i  (divisibility test)
    """
    posets = C.gen_posets(n)
    if start:
        posets = posets[start:]
    if full_scan_limit:
        posets = posets[:full_scan_limit]
    res = {k: [0, 0] for k in ("R1", "R2", "R3", "R4", "R5", "R6", "R7")}
    isolated_posets = 0
    min_removal_ratios = {}
    t0 = time.time()
    for idx, down in enumerate(posets):
        f = ideal_face2(down, n)
        total = f["total"]
        full = f["full"]
        up = f["up"]
        n_ideals = len(f["ideals"])
        # R1: peel minimal
        s = sum(f["lext_up"][full ^ (1 << i)] for i in range(n) if down[i] == 0)
        res["R1"][0] += 1
        res["R1"][1] += (s != total)
        # R2: peel maximal == sum over maximal proper ideals
        s = sum(f["lext_id"][full ^ (1 << m)] for m in range(n) if up[m] == 0)
        res["R2"][0] += 1
        res["R2"][1] += (s != total)
        # R4 + R5
        s = 0
        for y in range(n):
            tot = 0
            by = 1 << y
            for D in f["ideals"]:
                C_ = full ^ D
                if f["mins"][C_] & by:
                    tot += f["lext_id"][D] * f["lext_up"][C_ ^ by]
            s += (tot != total)
        res["R4"][0] += n
        res["R4"][1] += s
        pairsum = sum(f["cnt"][x * n + y] for x in range(n) for y in range(n)
                      if x != y)
        res["R5"][0] += 1
        res["R5"][1] += (pairsum != (n * (n - 1) // 2) * total)
        if n <= 6:
            for e in range(n):
                if down[e] == 0 and up[e] == 0:
                    isolated_posets += 1
                    sub = induced(down, n, full ^ (1 << e))
                    fj = ideal_lattice(sub, len(sub))
                    res["R3"][0] += 1
                    res["R3"][1] += (len(fj[0]) * 2 != n_ideals)
                    res["R6"][0] += 1
                    sub_full = (1 << (n - 1)) - 1
                    if fj[1][sub_full] * n != total:
                        res["R6"][1] += 1
                    break
            for i in range(n):
                if down[i] == 0:
                    sub = induced(down, n, full ^ (1 << i))
                    jsub = len(ideal_lattice(sub, len(sub))[0])
                    res["R7"][0] += 1
                    res["R7"][1] += (n_ideals % jsub != 0)
                    r = n_ideals // jsub if jsub and n_ideals % jsub == 0 else -1
                    min_removal_ratios[r] = min_removal_ratios.get(r, 0) + 1
        if (idx + 1) % 500000 == 0:
            print(f"  [recurrence n={n}] {idx+1}/{len(posets)} "
                  f"({time.time()-t0:.1f}s)", flush=True)
    out = {
        "mode": "recurrence", "n": n, "posets": len(posets),
        "identities": {k: {"checked": v[0], "failures": v[1]}
                       for k, v in res.items()},
        "isolated_element_posets": isolated_posets,
        "ideal_count_division_ratios": dict(sorted(
            (str(k), v) for k, v in min_removal_ratios.items())),
        "seconds": round(time.time() - t0, 2),
    }
    print(f"[recurrence n={n}] {json.dumps(out['identities'])} "
          f"isolated={isolated_posets} ({out['seconds']}s)", flush=True)
    return out


def mine_agg(n, start=0, count=None):
    """Streaming (aggregate-only) mining for large n: no per-poset rows kept.
    Accumulates feature histograms for the whole non-total population and for
    band-riders, correlation sufficient statistics, power-of-2 ext classes,
    and the 3-| #ext relation.  Optional slice [start, start+count) for
    resumable chunked runs."""
    posets = C.gen_posets(n)
    if count is None:
        posets = posets[start:]
    else:
        posets = posets[start:start + count]
    feats = ["ideals", "covers", "minimals", "maximals", "max_ideals", "ext",
             "v2_ext"]
    hist = {k: {} for k in feats}
    bhist = {k: {} for k in feats}
    sums = {k: {"n": 0, "sx": 0, "sy": 0, "sxy": 0, "sx2": 0, "sy2": 0}
            for k in feats}
    pow2 = {}
    ext_mod3 = {}
    band_count = 0
    non_total = 0
    div3_not_band = 0
    div3_band = 0
    ext_factor_prime = 0
    ext_odd = 0
    best_hist = {}
    t0 = time.time()
    for idx, down in enumerate(posets):
        if is_total_order(down, n):
            continue
        f = ideal_face2(down, n)
        total = f["total"]
        non_total += 1
        up = f["up"]
        n_ideals = len(f["ideals"])
        n_covers = len(covers(down, n))
        n_min = sum(1 for i in range(n) if down[i] == 0)
        n_max = sum(1 for i in range(n) if up[i] == 0)
        n_max_ideals = sum(1 for D in f["ideals"]
                           if D != f["full"] and (f["full"] ^ D) and
                           ((f["full"] ^ D) & ((f["full"] ^ D) - 1)) == 0)
        res, tot, fair, boundary, interior, best = pair_stats(down, n)
        band_flag = bool(fair) and str(best) == "1/3"
        vals = {"ideals": n_ideals, "covers": n_covers, "minimals": n_min,
                "maximals": n_max, "max_ideals": n_max_ideals, "ext": total,
                "v2_ext": (total & -total).bit_length() - 1}
        b = 1 if band_flag else 0
        for k in feats:
            v = vals[k]
            hist[k][v] = hist[k].get(v, 0) + 1
            s = sums[k]
            s["n"] += 1
            s["sx"] += b
            s["sy"] += v
            s["sxy"] += b * v
            s["sx2"] += b
            s["sy2"] += v * v
            if b:
                bhist[k][v] = bhist[k].get(v, 0) + 1
        if is_power_of_two(total):
            pow2[total.bit_length() - 1] = pow2.get(total.bit_length() - 1, 0) + 1
        m = total % 3
        ext_mod3[m] = ext_mod3.get(m, 0) + 1
        if m == 0:
            if band_flag:
                div3_band += 1
            else:
                div3_not_band += 1
        ff = factorize(total)
        if sum(ff.values()) == 1 and list(ff.values())[0] == 1:
            ext_factor_prime += 1
        if total % 2:
            ext_odd += 1
        if band_flag:
            band_count += 1
        bs = str(best) if best else None
        best_hist[bs] = best_hist.get(bs, 0) + 1
        if (idx + 1) % 500000 == 0:
            print(f"  [mineagg n={n}] {idx+1}/{len(posets)} "
                  f"({time.time()-t0:.1f}s)", flush=True)
    corr = {}
    for k in feats:
        s = sums[k]
        nn = s["n"]
        den = (nn * s["sx2"] - s["sx"] ** 2) ** 0.5 * (nn * s["sy2"] - s["sy"] ** 2) ** 0.5
        corr[k] = round((nn * s["sxy"] - s["sx"] * s["sy"]) / den, 4) if den else None
    out = {
        "mode": "mineagg", "n": n, "posets_total": len(posets),
        "start": start, "count": len(posets),
        "non_total": non_total, "band_riders": band_count,
        "hist": {k: dict(sorted(hist[k].items())) for k in feats},
        "band_hist": {k: dict(sorted(bhist[k].items())) for k in feats},
        "sums": sums,
        "correlations": corr,
        "ext_pow2_counts": {str(k): v for k, v in sorted(pow2.items())},
        "ext_mod3_counts": {str(k): v for k, v in sorted(ext_mod3.items())},
        "div3_band": div3_band, "div3_not_band": div3_not_band,
        "ext_prime_count": ext_factor_prime, "ext_odd_count": ext_odd,
        "best_hist": dict(sorted(best_hist.items(),
                                 key=lambda kv: Fraction(kv[0])
                                 if kv[0] else Fraction(0))),
        "seconds": round(time.time() - t0, 2),
    }
    print(f"[mineagg n={n}] non_total={non_total} band={band_count} "
          f"div3_band={div3_band} div3_not_band={div3_not_band} "
          f"pow2={out['ext_pow2_counts']} ({out['seconds']}s)", flush=True)
    return out


def bucket(vals_edges, v):
    for i, e in enumerate(vals_edges):
        if v <= e:
            return i
    return len(vals_edges)


def pearson(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0 or syy == 0:
        return None
    return sxy / (sxx ** 0.5 * syy ** 0.5)


def mine(n, rows_out=None, sample_limit=None):
    """Face (3): recurrence / structure mining for one n."""
    posets = C.gen_posets(n)
    if sample_limit:
        posets = posets[:sample_limit]
    rows = []
    band = []          # feature dicts for band-riders
    gen = []           # feature dicts for the whole non-total population
    ext_pow2 = {}      # k -> list of rows (n<=6 full listing)
    comp = {"parallel": 0, "series": 0, "both": 0, "neither": 0,
            "parallel_fail": 0, "series_fail": 0, "checked": 0,
            "ideal_divide_fail": 0, "ideal_divide_checked": 0}
    div3_band = div3_not_band = ext_odd = ext_prime = 0
    sub_count = 0
    t0 = time.time()
    for idx, down in enumerate(posets):
        f = ideal_face2(down, n)
        total = f["total"]
        if is_total_order(down, n):
            continue
        up = up_masks(down, n)
        n_ideals = len(f["ideals"])
        n_covers = len(covers(down, n))
        n_min = sum(1 for i in range(n) if down[i] == 0)
        n_max = sum(1 for i in range(n) if up[i] == 0)
        n_max_ideals = sum(1 for D in f["ideals"]
                           if D != f["full"] and (f["full"] ^ D) and
                           ((f["full"] ^ D) & ((f["full"] ^ D) - 1)) == 0)
        res, tot, fair, boundary, interior, best = pair_stats(down, n)
        band_flag = bool(fair) and str(best) == "1/3"
        rec = {"n": n, "idx": idx, "down": list(down), "ext": total,
               "ideals": n_ideals, "max_ideals": n_max_ideals,
               "covers": n_covers, "minimals": n_min, "maximals": n_max,
               "factors": {str(k): v for k, v in factorize(total).items()},
               "best": str(best) if best else None,
               "band_rider": band_flag,
               "v2_ext": (total & -total).bit_length() - 1}
        gen.append(rec)
        if band_flag:
            band.append(rec)
        if total % 3 == 0:
            if band_flag:
                div3_band += 1
            else:
                div3_not_band += 1
        if total % 2:
            ext_odd += 1
        ff0 = factorize(total)
        if sum(ff0.values()) == 1 and list(ff0.values())[0] == 1:
            ext_prime += 1
        if is_power_of_two(total):
            k = total.bit_length() - 1
            ext_pow2.setdefault(k, []).append(rec)
        if n <= 5:
            full = (1 << n) - 1
            has_par = has_ser = False
            for A in range(1, full):
                B = full ^ A
                if A > B:
                    continue          # unordered split
                dA, dB = induced(down, n, A), induced(down, n, B)
                eA, eB = ideal_face(dA, len(dA))["total"], ideal_face(dB, len(dB))["total"]
                # parallel: no cross relations (both A and B are ideals)
                a_id = f["lext_id"][A] if len(f["ideals"]) > A else None
                is_ideal_A = all((down[i] & ~A) == 0 for i in bits(A))
                is_ideal_B = all((down[i] & ~B) == 0 for i in bits(B))
                if is_ideal_A and is_ideal_B:
                    has_par = True
                    if total != comb(n, len(dA)) * eA * eB:
                        comp["parallel_fail"] += 1
                # series: A is an ideal and every b in B is above every a in A
                all_below = all((down[j] & A) == A for j in bits(B)) and is_ideal_A
                if all_below:
                    has_ser = True
                    if total != eA * eB:
                        comp["series_fail"] += 1
            comp["checked"] += 1
            if has_par and has_ser:
                comp["both"] += 1
            elif has_par:
                comp["parallel"] += 1
            elif has_ser:
                comp["series"] += 1
            else:
                comp["neither"] += 1
            # ideal-subposet divisibility: lext(I) | lext(P)
            for I in f["ideals"]:
                if I == 0 or I == full:
                    continue
                comp["ideal_divide_checked"] += 1
                if total % f["lext_id"][I]:
                    comp["ideal_divide_fail"] += 1
        sub_count += 1
        if rows_out is not None:
            rows.append(rec)
        if (idx + 1) % 20000 == 0:
            print(f"  [mine n={n}] {idx+1}/{len(posets)} ({time.time()-t0:.1f}s)",
                  flush=True)

    def summarise(lst, key):
        vs = [r[key] for r in lst]
        vs_s = sorted(vs)
        m = len(vs_s)
        return {"count": m, "mean": round(sum(vs_s) / m, 4) if m else None,
                "median": vs_s[m // 2] if m else None,
                "min": vs_s[0] if m else None, "max": vs_s[-1] if m else None}

    features = ["ideals", "covers", "minimals", "maximals", "max_ideals", "ext",
                "v2_ext"]
    out = {
        "mode": "mine", "n": n, "posets_total": len(posets),
        "non_total_recorded": sub_count,
        "population": {k: summarise(gen, k) for k in features},
        "band_riders": {k: summarise(band, k) for k in features},
        "band_rider_count": len(band),
        "correlations": {k: (round(pearson([1 if r["band_rider"] else 0 for r in gen],
                                          [r[k] for r in gen]), 4)
                             if gen else None) for k in features},
        "contingency": {},
        "ext_pow2_counts": {str(k): len(v) for k, v in sorted(ext_pow2.items())},
        "composition": comp,
        "div3_band": div3_band, "div3_not_band": div3_not_band,
        "ext_odd_count": ext_odd, "ext_prime_count": ext_prime,
        "seconds": round(time.time() - t0, 2),
    }
    edges = {"covers": [2, 3, 4, 5, 6], "minimals": [1, 2, 3], "ideals": [8, 12, 16, 24, 32]}
    for feat, ee in edges.items():
        table = {}
        for b in range(len(ee) + 1):
            lab = f"{feat}<={ee[b]}" if b < len(ee) else f"{feat}>{ee[-1]}"
            ys = sum(1 for r in gen if bucket(ee, r[feat]) == b and r["band_rider"])
            ns = sum(1 for r in gen if bucket(ee, r[feat]) == b)
            table[lab] = {"band_riders": ys, "total": ns,
                          "rate": round(ys / ns, 4) if ns else None}
        out["contingency"][feat] = table
    if rows_out is not None:
        Path(rows_out).write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        out["rows_written"] = len(rows)
    print(f"[mine n={n}] non-total={sub_count} band-riders={len(band)} "
          f"pow2 classes={out['ext_pow2_counts']} "
          f"composition={comp} ({time.time()-t0:.1f}s)", flush=True)
    return out



# ---------------------------------------------------------------- brute
def brute_pair_face(down, n):
    """Independent check: enumerate all n! permutations, keep linear extensions."""
    import itertools
    cnt = [0] * (n * n)
    total = 0
    for perm in itertools.permutations(range(n)):
        pos = [0] * n
        for k, e in enumerate(perm):
            pos[e] = k
        ok = True
        for j in range(n):
            dj = down[j]
            for i in bits(dj):
                if pos[i] > pos[j]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        total += 1
        for x in range(n):
            for y in range(n):
                if x != y and pos[x] < pos[y]:
                    cnt[x * n + y] += 1
    return total, cnt


# ---------------------------------------------------------------- runner
def merge_mineagg(n):
    """Merge chunked n26-mineagg-n{n}-<start>.json parts into the full face."""
    parts = sorted((f for f in DATA.glob(f"n26-mineagg-n{n}-*.json")
                    if f.name.split("-")[-1].split(".")[0].isdigit()),
                   key=lambda f: int(f.name.split("-")[-1].split(".")[0]))
    feats = ["ideals", "covers", "minimals", "maximals", "max_ideals", "ext",
             "v2_ext"]
    hist = {k: {} for k in feats}
    bhist = {k: {} for k in feats}
    sums = {k: {"n": 0, "sx": 0, "sy": 0, "sxy": 0, "sx2": 0, "sy2": 0}
            for k in feats}
    pow2, mod3, best_hist, ratios = {}, {}, {}, {}
    tot = band = d3b = d3n = prime = odd = secs = 0
    for f in parts:
        d = json.loads(f.read_text())
        for k in feats:
            for kk, v in d["hist"][k].items():
                hist[k][kk] = hist[k].get(kk, 0) + v
            for kk, v in d["band_hist"][k].items():
                bhist[k][kk] = bhist[k].get(kk, 0) + v
            for kk, v in d["sums"][k].items():
                sums[k][kk] += v
        for kk, v in d["ext_pow2_counts"].items():
            pow2[kk] = pow2.get(kk, 0) + v
        for kk, v in d["ext_mod3_counts"].items():
            mod3[kk] = mod3.get(kk, 0) + v
        for kk, v in d["best_hist"].items():
            best_hist[kk] = best_hist.get(kk, 0) + v
        tot += d["non_total"]
        band += d["band_riders"]
        d3b += d["div3_band"]
        d3n += d["div3_not_band"]
        prime += d["ext_prime_count"]
        odd += d["ext_odd_count"]
        secs += d["seconds"]
    corr = {}
    for k in feats:
        s = sums[k]
        nn = s["n"]
        den = ((nn * s["sx2"] - s["sx"] ** 2) ** 0.5
               * (nn * s["sy2"] - s["sy"] ** 2) ** 0.5)
        corr[k] = round((nn * s["sxy"] - s["sx"] * s["sy"]) / den, 4) if den else None
    out = {
        "mode": "mineagg", "n": n, "merged_parts": len(parts),
        "non_total": tot, "band_riders": band,
        "hist": {k: {int(a): b for a, b in sorted(hist[k].items(), key=lambda t: int(t[0]))}
                 for k in feats},
        "band_hist": {k: {int(a): b for a, b in sorted(bhist[k].items(), key=lambda t: int(t[0]))}
                      for k in feats},
        "correlations": corr,
        "ext_pow2_counts": {k: v for k, v in sorted(pow2.items(), key=lambda t: int(t[0]))},
        "ext_mod3_counts": {k: v for k, v in sorted(mod3.items(), key=lambda t: int(t[0]))},
        "div3_band": d3b, "div3_not_band": d3n,
        "ext_prime_count": prime, "ext_odd_count": odd,
        "best_hist": best_hist, "seconds": round(secs, 2),
    }
    print(f"[merge mineagg n={n}] parts={len(parts)} non_total={tot} "
          f"band={band} div3_band={d3b} div3_not_band={d3n}", flush=True)
    return out


def merge_recurrence(n):
    parts = sorted((f for f in DATA.glob(f"n26-recurrence-n{n}-*.json")
                    if f.name.split("-")[-1].split(".")[0].isdigit()),
                   key=lambda f: int(f.name.split("-")[-1].split(".")[0]))
    ids = {k: {"checked": 0, "failures": 0} for k in
           ("R1", "R2", "R3", "R4", "R5", "R6", "R7")}
    isolated = 0
    posets = 0
    secs = 0.0
    ratios = {}
    for f in parts:
        d = json.loads(f.read_text())
        for k in ids:
            ids[k]["checked"] += d["identities"][k]["checked"]
            ids[k]["failures"] += d["identities"][k]["failures"]
        for kk, v in d.get("ideal_count_division_ratios", {}).items():
            ratios[kk] = ratios.get(kk, 0) + v
        isolated += d["isolated_element_posets"]
        posets += d["posets"]
        secs += d["seconds"]
    out = {"mode": "recurrence", "n": n, "merged_parts": len(parts),
           "posets": posets, "identities": ids,
           "isolated_element_posets": isolated,
           "ideal_count_division_ratios": {k: v for k, v in sorted(
               ratios.items(), key=lambda t: int(t[0]))},
           "seconds": round(secs, 2)}
    print(f"[merge recurrence n={n}] parts={len(parts)} posets={posets} "
          f"identities={json.dumps(ids)}", flush=True)
    return out


def main(argv):
    mode = argv[0] if argv else "validate"
    out = None
    if mode == "validate":
        doc = json.loads(CENSUS_PATH.read_text())
        ns = tuple(int(a) for a in argv[1:]) or (4, 5, 6, 7)
        out = validate(doc, ns)
        tag = "-".join(str(x) for x in ns)
        (DATA / f"n26-validate-{tag}.json").write_text(json.dumps(out, indent=1))
    elif mode == "speed":
        n = int(argv[1]) if len(argv) > 1 else 6
        out = speed(n)
        (DATA / f"n26-speed-n{n}.json").write_text(json.dumps(out, indent=1))
    elif mode == "mine":
        n = int(argv[1]) if len(argv) > 1 else 4
        rows = str(DATA / f"n26-mining-n{n}.jsonl") if n <= 6 else None
        out = mine(n, rows_out=rows)
        (DATA / f"n26-mine-n{n}.json").write_text(json.dumps(out, indent=1))
    elif mode == "mineagg":
        n = int(argv[1]) if len(argv) > 1 else 7
        start = int(argv[2]) if len(argv) > 2 else 0
        count = int(argv[3]) if len(argv) > 3 else None
        out = mine_agg(n, start, count)
        tag = f"-{start}" if start else ""
        (DATA / f"n26-mineagg-n{n}{tag}.json").write_text(json.dumps(out, indent=1))
    elif mode == "mineaggmerge":
        n = int(argv[1]) if len(argv) > 1 else 7
        out = merge_mineagg(n)
        (DATA / f"n26-mineagg-n{n}.json").write_text(json.dumps(out, indent=1))
    elif mode == "recurencemerge":
        n = int(argv[1]) if len(argv) > 1 else 7
        out = merge_recurrence(n)
        (DATA / f"n26-recurrence-n{n}.json").write_text(json.dumps(out, indent=1))
    elif mode == "recurrence":
        n = int(argv[1]) if len(argv) > 1 else 4
        start = int(argv[2]) if len(argv) > 2 else 0
        count = int(argv[3]) if len(argv) > 3 else None
        out = recurrence(n, count, start)
        tag = f"-{start}" if start else ""
        (DATA / f"n26-recurrence-n{n}{tag}.json").write_text(json.dumps(out, indent=1))
    elif mode == "permcheck":
        n = int(argv[1]) if len(argv) > 1 else 5
        k = int(argv[2]) if len(argv) > 2 else 200
        import random
        random.seed(11)
        posets = C.gen_posets(n)
        sample = random.sample(posets, min(k, len(posets)))
        mism = 0
        for d in sample:
            t, c = brute_pair_face(d, n)
            f = ideal_face(d, n)
            if t != f["total"] or c != f["cnt"]:
                mism += 1
        out = {"mode": "permcheck", "n": n, "sampled": len(sample),
               "mismatches": mism}
        print(f"[permcheck n={n}] sampled={len(sample)} mismatches={mism}",
              flush=True)
        (DATA / "n26-permcheck.json").write_text(json.dumps(out, indent=1))
    if out is not None:
        print("MODE", mode, "DONE", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
