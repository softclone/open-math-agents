#!/usr/bin/env python3
"""Shared library for the n=8 labeled-poset fair-pair census (ideal-DP rig).

Enumeration: level-(n-1) posets are stored compactly (one byte per down-mask)
in data/census-n8-level{n-1}.bin.  Each parent is expanded to its level-n
children with the EXACT extension rule of census_n56.gen_posets (D an ideal,
U an upset, D subset of inter(U)), so the child stream is byte-identical in
order and content to gen_posets(n).  Faces are accumulated streaming (no
per-poset rows kept for the 431M population).

Face definitions are identical to ideal_dp.face_aggregates / pair_stats and
census_n56.census (same tie-break: best = first fair pair minimising |p-1/2|
in ascending (x,y) order; band-rider = best == 1/3).
"""
import json
import mmap
import os
import time
from math import gcd
from pathlib import Path

import ideal_dp as D

DATA = Path("C:/Users/user/shop4/data")
BITS = D.BITS_CACHE


def expand_children(down, k):
    """Yield every level-(k+1) child of the level-k poset `down`, in the same
    order as census_n56.gen_posets.  down is a tuple of k strict-down masks."""
    full = (1 << k) - 1
    up = [0] * k
    for i in range(k):
        for j in BITS[down[i]]:
            up[j] |= 1 << i
    downs = []
    for S in range(1 << k):
        ok = True
        for i in BITS[S]:
            if down[i] & ~S:
                ok = False
                break
        if ok:
            downs.append(S)
    ups = []
    for U in range(1 << k):
        ok = True
        inter = full
        for i in BITS[U]:
            if up[i] & ~U:
                ok = False
                break
            inter &= down[i]
        if ok:
            ups.append((U, inter))
    bitk = 1 << k
    for dd in downs:
        base = down + (dd,)
        for U, inter in ups:
            if dd & ~inter == 0:
                nd = list(base)
                for i in BITS[U]:
                    nd[i] |= bitk
                yield tuple(nd)


def width(down, n):
    """Max antichain size = n - max bipartite matching on the strict order
    (Dilworth / Konig).  Kuhn augmenting paths, n<=8 so trivial."""
    adj = [[] for _ in range(n)]
    for j in range(n):
        for i in BITS[down[j]]:
            adj[i].append(j)
    matchR = [-1] * n

    def aug(u, seen):
        for v in adj[u]:
            if seen[v]:
                continue
            seen[v] = True
            if matchR[v] == -1 or aug(matchR[v], seen):
                matchR[v] = u
                return True
        return False

    m = 0
    for u in range(n):
        if aug(u, [False] * n):
            m += 1
    return n - m


def new_agg(n):
    return {
        "n": n, "children": 0, "total_orders": 0, "non_total": 0,
        "counterexamples": 0, "counterexample_downs": [],
        "boundary_posets": 0, "tight_posets": 0,
        "band_riders": 0, "band_ext3_fail": 0,
        "total_fair_pairs": 0, "total_boundary_fair_pairs": 0,
        "ext_hist": {}, "fair_pair_hist": {}, "best_hist": {},
        "band_width_hist": {},
        "dual_fail": 0, "recursion_fail": 0,
        "cut_checked": 0, "cut_fail": 0,
        "sum_ext": 0, "sum_cnt0": 0, "seconds": 0.0,
    }


def analyze_child(down, n, agg, cut_every=4096):
    f = D.ideal_face2(down, n)
    total = f["total"]
    agg["children"] += 1
    if total != f["total_suf"]:
        agg["dual_fail"] += 1
    full = f["full"]
    s = 0
    for i in range(n):
        if down[i] == 0:
            s += f["lext_up"][full ^ (1 << i)]
    if s != total:
        agg["recursion_fail"] += 1
    if cut_every and agg["children"] % cut_every == 0:
        cn, cb = D.cut_identity(f)
        agg["cut_checked"] += cn
        agg["cut_fail"] += cb
    agg["sum_ext"] += total
    agg["sum_cnt0"] += f["cnt"][0]
    if total == 1:                      # #ext==1  <=>  total order
        agg["total_orders"] += 1
        return
    agg["non_total"] += 1
    eh = agg["ext_hist"]
    eh[total] = eh.get(total, 0) + 1
    cnt = f["cnt"]
    fair = boundary = interior = 0
    best_abs = None
    best_c = 0
    fph = agg["fair_pair_hist"]
    two_total = 2 * total
    for x in range(n):
        base = x * n
        for y in range(x + 1, n):
            c = cnt[base + y]
            t3 = 3 * c
            if total <= t3 <= two_total:
                fair += 1
                if t3 == total or t3 == two_total:
                    boundary += 1
                else:
                    interior += 1
                g = gcd(c, total)
                key = str(c // g) + "/" + str(total // g)
                fph[key] = fph.get(key, 0) + 1
                a = abs(2 * c - total)
                if best_abs is None or a < best_abs:
                    best_abs = a
                    best_c = c
    if fair == 0:
        agg["counterexamples"] += 1
        if len(agg["counterexample_downs"]) < 200:
            agg["counterexample_downs"].append(list(down))
        return
    agg["total_fair_pairs"] += fair
    agg["total_boundary_fair_pairs"] += boundary
    if boundary:
        agg["boundary_posets"] += 1
    g = gcd(best_c, total)
    bkey = str(best_c // g) + "/" + str(total // g)
    bh = agg["best_hist"]
    bh[bkey] = bh.get(bkey, 0) + 1
    if interior == 0:
        agg["tight_posets"] += 1
    if 3 * best_c == total:             # best fair pair p == 1/3
        agg["band_riders"] += 1
        if total % 3:
            agg["band_ext3_fail"] += 1
        w = width(down, n)
        bwh = agg["band_width_hist"]
        bwh[w] = bwh.get(w, 0) + 1


def process_range(n, start, count, binpath=None, cut_every=4096):
    """Expand level-(n-1) parents [start, start+count) and analyse every child."""
    if binpath is None:
        binpath = DATA / f"census-n8-level{n-1}.bin"
    binpath = str(binpath)
    k = n - 1
    agg = new_agg(n)
    t0 = time.time()
    fd = os.open(binpath, os.O_RDONLY)
    mm = mmap.mmap(fd, 0, access=mmap.ACCESS_READ)
    data = mm[start * k:(start + count) * k]
    for p in range(count):
        down = tuple(data[p * k:(p + 1) * k])
        for child in expand_children(down, k):
            analyze_child(child, n, agg, cut_every)
    mm.close()
    os.close(fd)
    agg["start_parent"] = start
    agg["count_parent"] = count
    agg["seconds"] = round(time.time() - t0, 3)
    return agg


def atomic_write_json(path, obj):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w") as fh:
        json.dump(obj, fh)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


SCALARS = ["children", "total_orders", "non_total", "counterexamples",
           "boundary_posets", "tight_posets", "band_riders", "band_ext3_fail",
           "total_fair_pairs", "total_boundary_fair_pairs", "dual_fail",
           "recursion_fail", "cut_checked", "cut_fail", "sum_ext", "sum_cnt0"]
DICTS_INT = ["ext_hist", "band_width_hist"]
DICTS_STR = ["fair_pair_hist", "best_hist"]


def merge_parts(parts):
    out = new_agg(parts[0]["n"])
    secs = 0.0
    cex = []
    for d in parts:
        for key in SCALARS:
            out[key] += d.get(key, 0)
        for key in DICTS_INT:
            tgt = out[key]
            for kk, v in d.get(key, {}).items():
                kk = int(kk)
                tgt[kk] = tgt.get(kk, 0) + v
        for key in DICTS_STR:
            tgt = out[key]
            for kk, v in d.get(key, {}).items():
                tgt[kk] = tgt.get(kk, 0) + v
        cex.extend(d.get("counterexample_downs", []))
        secs += d.get("seconds", 0.0)
    out["counterexample_downs"] = cex[:200]
    out["seconds"] = round(secs, 3)
    out["merged_parts"] = len(parts)
    out["ext_hist"] = dict(sorted(out["ext_hist"].items()))
    out["band_width_hist"] = dict(sorted(out["band_width_hist"].items()))
    out["ext3_count"] = out["ext_hist"].get(3, 0)
    return out
