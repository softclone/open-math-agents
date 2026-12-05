#!/usr/bin/env python3
"""prof1b.py — G (fixed: BITS_CACHE extension), H orbit-reduction measurement,
I n=12 deployment-shape profile from the real level-11 sorted bin.
GP841: all numbers in-code.  Single core, <120 s target."""
import json, math, pickle, random, struct, sys, time
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as D
import census_n8_lib as L
import peel_memo as PM

DATA = Path("C:/Users/user/shop4/data")
OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
# known pitfall (skill): extend caches in place, inert below old length
if len(D.BITS_CACHE) < 4096:
    D.BITS_CACHE.extend(tuple(D.bits(m)) for m in range(len(D.BITS_CACHE), 4096))
if len(PM.POPCOUNT) < 4096:
    PM.POPCOUNT.extend(bin(m).count("1") for m in range(len(PM.POPCOUNT), 4096))
BITS = D.BITS_CACHE
POPC = PM.POPCOUNT
R = {}
t_start = time.time()

# ---- G: tight-test baseline (fixed) -------------------------------------------
with open(DATA / "peel-n10-level9.pkl", "rb") as f:
    l9 = pickle.load(f)
reps9 = list(l9.values())
rng = random.Random(841)
idxG = sorted(rng.sample(range(len(reps9)), 2000))
def tight_pairloop(total, cnt, n):
    nfair = 0
    for x in range(n):
        base = x * n
        for y in range(x + 1, n):
            c3 = 3 * cnt[base + y]
            if total <= c3 <= 2 * total:
                if c3 != total and c3 != 2 * total:
                    return False
                nfair += 1
    return nfair > 0
t0 = time.time(); acc1 = 0; tight1 = 0
for i in idxG:
    f = D.ideal_face(reps9[i], 9)
    acc1 += f["total"]; tight1 += tight_pairloop(f["total"], f["cnt"], 9)
tG1 = time.time() - t0
t0 = time.time(); acc2 = 0; tight2 = 0
for i in idxG:
    f = D.ideal_face2(reps9[i], 9)
    acc2 += f["total"]; tight2 += tight_pairloop(f["total"], f["cnt"], 9)
tG2 = time.time() - t0
assert acc1 == acc2 and tight1 == tight2
R["G_tight_baseline"] = {
    "reps": len(idxG), "ideal_face_s": round(tG1, 3),
    "ideal_face2_s": round(tG2, 3),
    "us_per_class_face": round(tG1 / len(idxG) * 1e6, 1),
    "us_per_class_face2": round(tG2 / len(idxG) * 1e6, 1),
    "speedup_face2": round(tG1 / tG2, 3),
    "ext_acc_equal": True, "tight_found": tight1}
print(f"[G] ideal_face {tG1/len(idxG)*1e6:.0f} us/class vs ideal_face2 "
      f"{tG2/len(idxG)*1e6:.0f} us/class (x{tG1/tG2:.2f})", flush=True)

# ---- H: orbit reduction at source (dossier idea a), MEASURED on all n=8 -------
def dinv_of(down, n):
    up = [0] * n
    for i in range(n):
        for j in BITS[down[i]]:
            up[j] |= 1 << i
    return [(POPC[down[i]], POPC[up[i]]) for i in range(n)], up

def find_aut(down, n, dinv, constraints):
    """One automorphism satisfying constraints {old: old-image}, or None.
    Backtracking with dinv + two-direction edge consistency."""
    perm = [-1] * n
    used = [False] * n
    for i, j in constraints.items():
        perm[i] = j; used[j] = True
    order = [i for i in sorted(range(n), key=lambda i: dinv[i]) if perm[i] == -1]
    def rec(k):
        if k == len(order):
            return True
        i = order[k]
        for j in range(n):
            if used[j] or dinv[j] != dinv[i]:
                continue
            ok = True
            for ii in range(n):
                jj = perm[ii]
                if jj == -1:
                    continue
                if ((down[i] >> ii) & 1) != ((down[j] >> jj) & 1):
                    ok = False; break
                if ((down[ii] >> i) & 1) != ((down[jj] >> j) & 1):
                    ok = False; break
            if not ok:
                continue
            perm[i] = j; used[j] = True
            if rec(k + 1):
                return True
            used[j] = False; perm[i] = -1
        return False
    if rec(0):
        return tuple(perm)
    return None

def aut_chain(down, n):
    """Stabilizer-chain transversals via constructive search.  Returns
    (order, gens) where gens = distinct non-identity transversal reps (they
    generate Aut: every g factors through the chain).  order = prod orbit sizes
    (orbit-stabilizer), cross-checked against PM.aut_count by the caller."""
    dinv, up = dinv_of(down, n)
    base = sorted(range(n), key=lambda i: dinv[i])
    order = 1
    gens = {}
    for i in range(n):
        b = base[i]
        fixed = {base[j]: base[j] for j in range(i)}
        fixed_imgs = set(base[:i])
        orbit = 0
        for t in range(n):
            if dinv[t] != dinv[b] or t in fixed_imgs:
                continue
            if t == b:
                orbit += 1
                continue
            cons = dict(fixed); cons[b] = t
            p = find_aut(down, n, dinv, cons)
            if p is not None:
                orbit += 1
                if p != tuple(range(n)):
                    gens[p] = True
        order *= orbit
    return order, list(gens)

def relabel_mask(m, perm):
    r = 0
    for i in BITS[m]:
        r |= 1 << perm[i]
    return r

with open(DATA / "peel-n10-level8.pkl", "rb") as f:
    l8 = pickle.load(f)
items8 = list(l8.items())
t0 = time.time()
tot_pairs = tot_orbits = 0
chain_mismatch = 0
hist_gens = {}
worst = []
for pi, (cf, rep) in enumerate(items8):
    order, gens = aut_chain(rep, 8)
    a_ref = PM.aut_count(rep, 8)
    if order != a_ref:
        chain_mismatch += 1
        if chain_mismatch <= 3:
            print(f"  [H] CHAIN MISMATCH parent {pi}: chain={order} ref={a_ref}", flush=True)
    ng = len(gens)
    hist_gens[ng] = hist_gens.get(ng, 0) + 1
    pairs = []
    bit8 = 1 << 8
    for child in L.expand_children(rep, 8):
        dd = child[8]
        U = 0
        for i in range(8):
            if child[i] & bit8:
                U |= 1 << i
        pairs.append((dd, U))
    tot_pairs += len(pairs)
    if ng == 0:
        tot_orbits += len(pairs)
        continue
    seen = set()
    norb = 0
    for p0 in pairs:
        if p0 in seen:
            continue
        norb += 1
        stack = [p0]
        seen.add(p0)
        while stack:
            d, u = stack.pop()
            for g in gens:
                q = (relabel_mask(d, g), relabel_mask(u, g))
                if q not in seen:
                    seen.add(q)
                    stack.append(q)
    tot_orbits += norb
    if len(pairs) > 2000:
        worst.append({"parent": pi, "pairs": len(pairs), "orbits": norb,
                      "aut": order, "gens": ng})
tH = time.time() - t0
assert chain_mismatch == 0, chain_mismatch
R["H_orbits_n8"] = {
    "parents": len(items8), "seconds": round(tH, 3),
    "chain_order_mismatches": chain_mismatch,
    "raw_children": tot_pairs, "orbit_children": tot_orbits,
    "reduction_factor": round(tot_pairs / tot_orbits, 3),
    "gens_hist": dict(sorted(hist_gens.items())),
    "big_parents": worst[:10],
}
print(f"[H] orbit dedup n=8: raw={tot_pairs} orbits={tot_orbits} "
      f"reduction x{tot_pairs/tot_orbits:.2f} in {tH:.1f}s "
      f"(chain order == aut_count on ALL {len(items8)})", flush=True)

# ---- I: n=12 deployment-shape profile ------------------------------------------
LEVEL11 = DATA / "peel-n11-level11-sorted.bin"
fmt11 = struct.Struct("<11H")
regions = {"early": 0, "mid": 23_000_000}
I = {}
for name, off in regions.items():
    with open(LEVEL11, "rb") as f:
        f.seek(off * fmt11.size)
        packed = f.read(100 * fmt11.size)
    parents = list(fmt11.iter_unpack(packed))
    t0 = time.time()
    children = []
    for rep in parents:
        for child in L.expand_children(rep, 11):
            children.append(child)
            if len(children) >= 60000:
                break
        if len(children) >= 60000:
            break
    t_exp = time.time() - t0
    t0 = time.time()
    acc = 0
    for child in children:
        acc += hash(PM.canonical(child, 12))
    t_can = time.time() - t0
    # search space distribution on a subsample
    hist = {}
    for child in children[::7][:8000]:
        dinv, up = dinv_of(child, 12)
        classes = sorted(set(dinv))
        Lsp = 1
        for cl in classes:
            s = sum(1 for x in dinv if x == cl)
            Lsp *= math.factorial(s)
        b = "1" if Lsp == 1 else ("2-6" if Lsp <= 6 else ("7-120" if Lsp <= 120 else ">120"))
        hist[b] = hist.get(b, 0) + 1
    I[name] = {
        "parents_read": len(parents), "children": len(children),
        "expand_s": round(t_exp, 3), "canonical_s": round(t_can, 3),
        "expand_us_per_child": round(t_exp / len(children) * 1e6, 3),
        "canonical_us_per_call": round(t_can / len(children) * 1e6, 3),
        "canonical_share": round(t_can / (t_can + t_exp), 4),
        "L_buckets_subsample": hist,
        "hash_acc": acc,
    }
    print(f"[I:{name}] {len(children)} children: expand {t_exp/len(children)*1e6:.2f} us/child, "
          f"canonical {t_can/len(children)*1e6:.2f} us/call "
          f"(canonical share {t_can/(t_can+t_exp)*100:.1f}%)", flush=True)
R["I_n12_sample"] = I

R["wall_s"] = round(time.time() - t_start, 3)
with open(OUT / "prof1b-faces.json", "w") as f:
    json.dump(R, f, indent=1)
print(f"[done] wall={R['wall_s']}s -> prof1b-faces.json", flush=True)
