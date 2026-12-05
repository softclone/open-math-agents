#!/usr/bin/env python3
"""desk3_orbit.py -- ORBIT-DEDUP-AT-SOURCE census core (prototype, desk3).

THE RULE (canonical construction path, self-contained / no parent bookkeeping)
----------------------------------------------------------------------------
A *construction* of a class Q is a pair (Q, z), z in Q:  "Q is obtained from
the parent Q-z by adding the element z".  (Every class of size m has exactly
m such constructions, one per element; two constructions (Q,z),(Q,z') are the
same iff some automorphism of Q maps z to z'.)

KEY(Q,z) = (h1(Q,z), h2(Q,z), iso(Q,z))
  h1, h2 : order-independent 64-bit multiset hashes of cheap iso-invariants of
           the parent Q-z (the (down,up)-degree profile, then a 2-chain
           refinement).  Cheap: O(m) per z; they decide the comparison almost
           always, and a hash TIE is always safe (we then fall through to iso).
  iso    : a COMPLETE invariant of the marked poset (Q,z), computed only on
           h1/h2 ties, via subdivision: replace z by a 2-chain w1<w2 with
           w1 inheriting down(z) and w2 inheriting up(z).  Then
           (Q,z) =~ (Q',z')  <=>  subdiv(Q,z) =~ subdiv(Q',z'), so iso is the
           ordinary canonical form of the subdivision.

ACCEPT the construction (Q,z) iff KEY(Q,z) is lexicographic-minimal over all
z in Q.  Because KEY is a function of the marked iso class, exactly one
construction per class is accepted  =>  every unlabeled poset is generated
EXACTLY ONCE  =>  no per-child relabeling search, no k-way merge, no dedup at
all.  The emitted representative is an arbitrary labeling of Q (the parent
labels + the new element), which is all the next level needs: every key
computed above is iso-invariant.

Orbit dedup at source: Aut(P) acts on the extension data (D,U) (D = strict
down-set, U = strict up-set of the new element); extensions in one orbit give
isomorphic children, so only one representative per orbit is ever built/tested.

GP841: every number printed here is computed in this process.
"""
import sys, time, json, math, random, struct, os
from pathlib import Path

sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as D
import census_n8_lib as L
import peel_memo as PM

DATA = Path("C:/Users/user/shop4/data")
OUT = DATA / "theattempt-1204"
# rig extension (same as peel_memo_n12.py): caches must cover masks < 2^12
if len(PM.POPCOUNT) < 4096:
    PM.POPCOUNT.extend(bin(m).count("1") for m in range(len(PM.POPCOUNT), 4096))
if len(D.BITS_CACHE) < 4096:
    D.BITS_CACHE.extend(tuple(D.bits(m)) for m in range(len(D.BITS_CACHE), 4096))
assert PM.POPCOUNT is not None and len(PM.POPCOUNT) == 4096
A000112 = {0: 1, 1: 1, 2: 2, 3: 5, 4: 16, 5: 63, 6: 318, 7: 2045, 8: 16999,
           9: 183231, 10: 2567284, 11: 46749427, 12: 1104891746}
M64 = (1 << 64) - 1

# ---------------------------------------------------------------- basic masks
PC = [bin(i).count("1") for i in range(1 << 13)]


def bits(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m ^= b


def up_masks(down, n):
    up = [0] * n
    for i in range(n):
        d = down[i]
        while d:
            b = d & -d
            d ^= b
            up[b.bit_length() - 1] |= 1 << i
    return up


# ---------------------------------------------------------------- automorphisms
def aut_perms(down, n):
    """All automorphisms of P as tuples perm[i] = image of i (list, id first)."""
    if n == 0:
        return [()]
    up = up_masks(down, n)
    dinv = [(PC[down[i]], PC[up[i]]) for i in range(n)]
    freq = {}
    for c in dinv:
        freq[c] = freq.get(c, 0) + 1
    order = sorted(range(n), key=lambda i: (freq[dinv[i]], dinv[i]))
    perm = [-1] * n
    used = [False] * n
    out = []

    def rec(k):
        if k == n:
            out.append(tuple(perm))
            return
        i = order[k]
        di = dinv[i]
        for j in range(n):
            if used[j] or dinv[j] != di:
                continue
            ok = True
            for kk in range(k):
                ii = order[kk]
                jj = perm[ii]
                if ((down[i] >> ii) & 1) != ((down[j] >> jj) & 1):
                    ok = False
                    break
                if ((down[ii] >> i) & 1) != ((down[jj] >> j) & 1):
                    ok = False
                    break
            if ok:
                perm[i] = j
                used[j] = True
                rec(k + 1)
                used[j] = False
                perm[i] = -1

    rec(0)
    return out


# ---------------------------------------------------------------- extensions
def ideal_masks(down, n):
    """All ideal masks of P (down-closed subsets), ascending."""
    full = (1 << n) - 1
    size = 1 << n
    ord_d = [0] * size
    out = [0]
    for S in range(1, size):
        b = S & -S
        i = b.bit_length() - 1
        od = ord_d[S ^ b] | down[i]
        ord_d[S] = od
        if od & (full ^ S) == 0:
            out.append(S)
    return out


def extensions(down, n):
    """Extension data (D,U): D = strict down-set (ideal), U = strict up-set
    (filter) of the new element, D subset of D(U).  Byte-identical semantics
    to census_n8_lib.expand_children."""
    full = (1 << n) - 1
    size = 1 << n
    up = up_masks(down, n)
    # ideals by incremental OR
    ord_d = [0] * size
    ideals = [0]
    for S in range(1, size):
        b = S & -S
        i = b.bit_length() - 1
        od = ord_d[S ^ b] | down[i]
        ord_d[S] = od
        if od & (full ^ S) == 0:
            ideals.append(S)
    # upsets + intersection of down-sets
    ord_u = [0] * size
    inter = [full] * size
    upsets = []
    for U in range(size):
        if U == 0:
            upsets.append((0, full))
            continue
        b = U & -U
        i = b.bit_length() - 1
        pu = U ^ b
        ou = ord_u[pu] | up[i]
        ord_u[U] = ou
        iv = inter[pu] & down[i]        # intersection over ALL of U (any U)
        inter[U] = iv
        if ou & (full ^ U) == 0:
            upsets.append((U, iv))
    out = []
    for dd in ideals:
        for U, iv in upsets:
            if dd & ~iv == 0:
                out.append((dd, U))
    return out


def make_child(down, n, D, U):
    nd = list(down)
    nd.append(D)
    bit = 1 << n
    u = U
    while u:
        b = u & -u
        u ^= b
        nd[b.bit_length() - 1] |= bit
    return tuple(nd)


def relabel(mask, a):
    r = 0
    while mask:
        b = mask & -mask
        mask ^= b
        r |= 1 << a[b.bit_length() - 1]
    return r


def orbit_reps(down, n, auts, exts):
    """One (D,U) representative per Aut(P)-orbit (lexicographic min of orbit)."""
    if len(auts) == 1:
        return exts
    seen = set()
    out = []
    for (Dm, U) in exts:
        best = None
        for a in auts:
            t = (relabel(Dm, a), relabel(U, a))
            if best is None or t < best:
                best = t
        if best not in seen:
            seen.add(best)
            out.append(best)
    return out


# ---------------------------------------------------------------- marked key
rng = random.Random(0xA5EED3)
MIX = [[rng.getrandbits(64) for _ in range(17)] for _ in range(17)]
MIX2 = [[rng.getrandbits(64) for _ in range(17)] for _ in range(17)]


def profile_hash(Q, m, z, ds, us):
    """Order-independent 64-bit hash of the (down,up)-profile of Q - z."""
    s = 0
    for i in range(m):
        if i == z:
            continue
        d = ds[i] - ((Q[i] >> z) & 1)
        u = us[i] - ((Q[z] >> i) & 1)
        s += MIX[d][u]
    return s & M64


def profile_hash2(Q, m, z, ds, us, ss, up):
    """2-chain refinement: multiset of (d_i, u_i, #2-chains ending at i)."""
    s = 0
    dz, uz = ds[z], us[z]
    for i in range(m):
        if i == z:
            continue
        zi = (Q[i] >> z) & 1
        d = ds[i] - zi
        u = us[i] - ((Q[z] >> i) & 1)
        q = ss[i]
        if zi:
            q -= dz
        q -= PC[Q[i] & up[z]]
        s += MIX2[d][u] ^ (q * 0x9E3779B97F4A7C15 & M64)
    return s & M64


def subdiv_hash(Q, m, z, ds, us):
    """Order-independent hash of the (down,up)-profile of subdiv(Q,z).

    subdiv(Q,z) replaces z by w1<w2 with down(w1)=down(z), up(w2)=up(z).
    Its profile is the profile of Q-z with three changes:
      * w1 contributes (d_z, 1),  w2 contributes (d_z+1, u_z);
      * every j < z gains one element above it:  u_j -> u_j + 1.
    """
    h = profile_hash(Q, m, z, ds, us)
    h -= MIX[ds[z]][us[z]]
    h += MIX[ds[z]][1] + MIX[ds[z] + 1][us[z]]
    d = Q[z]
    while d:
        b = d & -d
        d ^= b
        j = b.bit_length() - 1
        h += MIX[ds[j]][us[j] + 1] - MIX[ds[j]][us[j]]
    return h & M64


def canon_pinned(Q, m, z):
    """COMPLETE invariant of the marked poset (Q,z): canonical form of Q with z
    pinned at label m-1 and the other m-1 labels block-sorted by (down,up).
    (Q,z) =~ (Q',z')  <=>  canon_pinned equal."""
    up = up_masks(Q, m)
    dinv = [(PC[Q[i]], PC[up[i]]) for i in range(m)]
    others = [i for i in range(m) if i != z]
    classes = sorted(set(dinv[i] for i in others))
    blocks = [[i for i in others if dinv[i] == c] for c in classes]
    slot_block = []
    for bi, blk in enumerate(blocks):
        slot_block += [bi] * len(blk)
    perm = [-1] * m
    inv = [-1] * m
    used = [False] * m
    best = [None]

    def leaf_code():
        nd = [0] * m
        for ni in range(m):
            oi = perm[ni]
            d = Q[oi]
            r = 0
            while d:
                b = d & -d
                d ^= b
                r |= 1 << inv[b.bit_length() - 1]
            nd[ni] = r
        return tuple(nd)

    def rec(pos):
        if pos == m - 1:
            perm[pos] = z
            inv[z] = pos
            used[z] = True
            code = leaf_code()
            if best[0] is None or code < best[0]:
                best[0] = code
            used[z] = False
            inv[z] = -1
            perm[pos] = -1
            return
        bi = slot_block[pos]
        for oi in blocks[bi]:
            if used[oi]:
                continue
            perm[pos] = oi
            inv[oi] = pos
            used[oi] = True
            rec(pos + 1)
            used[oi] = False
            inv[oi] = -1
            perm[pos] = -1

    rec(0)
    return best[0]


def subdiv(Q, m, z):
    """Q with z replaced by a 2-chain w1<w2 (w1 inherits down(z), w2 up(z)).
    Complete invariant of the marked poset (Q,z) after canonicalisation."""
    wz = Q[z]                       # elements below z
    nd = [0] * (m + 1)
    # new labelling: 0..m-1 keep their labels except z is dropped;
    # we need a compact relabel.  Build old->new map.
    newid = {}
    nxt = 0
    for i in range(m):
        if i != z:
            newid[i] = nxt
            nxt += 1
    nw1 = nxt
    nw2 = nxt + 1
    for i in range(m):
        if i == z:
            continue
        d = Q[i]
        r = 0
        for j in bits(d):
            if j == z:
                continue
            r |= 1 << newid[j]
        nd[newid[i]] = r
    d1 = 0
    for j in bits(wz):
        d1 |= 1 << newid[j]
    nd[nw1] = d1
    nd[nw2] = (1 << nw1) | d1        # w2 above w1 and everything below z
    # elements above z must be above w2
    for i in range(m):
        if i == z:
            continue
        if (Q[i] >> z) & 1:
            nd[newid[i]] |= 1 << nw2
    return tuple(nd)


class Counter:
    def __init__(self):
        self.raw = 0
        self.orbits = 0
        self.accepted = 0
        self.h1cmp = 0
        self.h2cmp = 0
        self.isocalls = 0
        self.iso_sec = 0.0
        self.aut_calls = 0
        self.aut_sec = 0.0
        self.aut_trivial_profile = 0
        self.sec = 0.0


def accept_child(Q, x, ctr, use_h2=True, time_iso=True):
    """KEY(Q,x) minimal over z in Q ?  (x = the newly added element index)"""
    m = len(Q)
    up = up_masks(Q, m)
    ds = [PC[Q[i]] for i in range(m)]
    us = [PC[up[i]] for i in range(m)]
    h1x = profile_hash(Q, m, x, ds, us)
    h2x = [None]
    isx = [None]

    def get_h2(z):
        if h2x[0] is None:
            ss = [0] * m
            for i in range(m):
                s = 0
                for j in bits(Q[i]):
                    s += ds[j]
                ss[i] = s
            h2x[0] = (ss, profile_hash2(Q, m, x, ds, us, ss, up))
        return h2x[0][1], h2x[0][0]

    for z in range(m):
        if z == x:
            continue
        ctr.h1cmp += 1
        h1z = profile_hash(Q, m, z, ds, us)
        if h1z < h1x:
            return False
        if h1z > h1x:
            continue
        if use_h2:
            ctr.h2cmp += 1
            if h2x[0] is None:
                h2x[0] = subdiv_hash(Q, m, x, ds, us)
            h2z = subdiv_hash(Q, m, z, ds, us)
            if h2z < h2x[0]:
                return False
            if h2z > h2x[0]:
                continue
        ctr.isocalls += 1
        t0 = time.time() if time_iso else 0.0
        if isx[0] is None:
            isx[0] = canon_pinned(Q, m, x)
        ctz = canon_pinned(Q, m, z)
        if time_iso:
            ctr.iso_sec += time.time() - t0
        if ctz < isx[0]:
            return False
    return True


# ---------------------------------------------------------------- census
def load_level(path, n):
    import struct
    fmt = struct.Struct(f"<{n}H")
    data = open(path, "rb").read()
    assert len(data) % fmt.size == 0
    return [fmt.unpack_from(data, i) for i in range(0, len(data), fmt.size)]


def census_one(level, n, verbose=True, use_h2=True):
    """Run one level from a list of (arbitrary-labeling) representatives."""
    t0 = time.time()
    ctr = Counter()
    nxt = []
    t_aut = 0.0
    for P in level:
        k = n - 1
        if k == 0:
            auts = [()]
        else:
            upP = up_masks(P, k)
            prof = {(PC[P[i]], PC[upP[i]]) for i in range(k)}
            if len(prof) == k:
                auts = [tuple(range(k))]
                ctr.aut_trivial_profile += 1
            else:
                t1 = time.time()
                auts = aut_perms(P, k)
                t_aut += time.time() - t1
                ctr.aut_calls += 1
        exts = extensions(P, k) if k else [(0, 0)]
        ctr.raw += len(exts)
        reps = orbit_reps(P, k, auts, exts)
        ctr.orbits += len(reps)
        for (Dm, U) in reps:
            Q = make_child(P, k, Dm, U)
            if accept_child(Q, k, ctr, use_h2=use_h2):
                ctr.accepted += 1
                nxt.append(Q)
    ctr.aut_sec = round(t_aut, 3)
    ctr.sec = round(time.time() - t0, 3)
    f = {"n": n, "raw": ctr.raw, "orbits": ctr.orbits,
         "accepted": ctr.accepted, "a000112": A000112[n],
         "ok": len(nxt) == A000112[n],
         "h1cmp": ctr.h1cmp, "h2cmp": ctr.h2cmp, "iso_calls": ctr.isocalls,
         "iso_sec": round(ctr.iso_sec, 3), "aut_calls": ctr.aut_calls,
         "aut_trivial_profile": ctr.aut_trivial_profile,
         "aut_sec": ctr.aut_sec,
         "parents": len(level),
         "raw_per_accepted": round(ctr.raw / max(1, ctr.accepted), 3),
         "orbits_per_accepted": round(ctr.orbits / max(1, ctr.accepted), 3),
         "iso_per_accepted": round(ctr.isocalls / max(1, ctr.accepted), 3),
         "us_per_orbit": round(ctr.sec * 1e6 / max(1, ctr.orbits), 2),
         "sec": ctr.sec}
    if verbose:
        print(f"[orbit n={n}] parents={len(level)} raw={ctr.raw} orbits={ctr.orbits} "
              f"accepted={ctr.accepted} A000112={A000112[n]} "
              f"raw/acc={f['raw_per_accepted']:.2f} h1cmp={ctr.h1cmp} "
              f"iso={ctr.isocalls} iso_s={ctr.iso_sec:.2f} "
              f"aut_nontriv={ctr.aut_calls}/{len(level)} aut_s={ctr.aut_sec:.2f} "
              f"{ctr.sec}s ({f['us_per_orbit']}us/orbit)", flush=True)
    return f, nxt


def census(nmax, verbose=True, dump=None, use_h2=True):
    level = [()]                     # level-0: one empty poset
    faces = []
    total_t = time.time()
    for n in range(1, nmax + 1):
        t0 = time.time()
        ctr = Counter()
        nxt = []
        t_aut = 0.0
        for P in level:
            k = n - 1
            if k == 0:
                auts = [()]
            else:
                upP = up_masks(P, k)
                prof = {(PC[P[i]], PC[upP[i]]) for i in range(k)}
                if len(prof) == k:
                    auts = [tuple(range(k))]
                    ctr.aut_trivial_profile += 1
                else:
                    t1 = time.time()
                    auts = aut_perms(P, k)
                    t_aut += time.time() - t1
                    ctr.aut_calls += 1
            exts = extensions(P, k) if k else [(0, 0)]
            ctr.raw += len(exts)
            reps = orbit_reps(P, k, auts, exts)
            ctr.orbits += len(reps)
            for (Dm, U) in reps:
                Q = make_child(P, k, Dm, U)
                if accept_child(Q, k, ctr, use_h2=use_h2):
                    ctr.accepted += 1
                    nxt.append(Q)
        ctr.aut_sec = round(t_aut, 3)
        ctr.sec = round(time.time() - t0, 3)
        ok = len(nxt) == A000112[n]
        faces.append({"n": n, "raw": ctr.raw, "orbits": ctr.orbits,
                      "accepted": ctr.accepted, "a000112": A000112[n], "ok": ok,
                      "h1cmp": ctr.h1cmp, "h2cmp": ctr.h2cmp,
                      "iso_calls": ctr.isocalls,
                      "iso_sec": round(ctr.iso_sec, 3),
                      "aut_calls": ctr.aut_calls,
                      "aut_trivial_profile": ctr.aut_trivial_profile,
                      "aut_sec": ctr.aut_sec,
                      "raw_per_accepted": round(ctr.raw / max(1, ctr.accepted), 3),
                      "orbits_per_accepted": round(ctr.orbits / max(1, ctr.accepted), 3),
                      "iso_per_accepted": round(ctr.isocalls / max(1, ctr.accepted), 3),
                      "sec": ctr.sec})
        if verbose:
            print(f"[orbit n={n}] raw={ctr.raw} orbits={ctr.orbits} "
                  f"accepted={ctr.accepted} A000112={A000112[n]} "
                  f"raw/acc={ctr.raw/max(1,ctr.accepted):.2f} "
                  f"h1cmp={ctr.h1cmp} h2cmp={ctr.h2cmp} iso={ctr.isocalls} "
                  f"iso_s={ctr.iso_sec:.2f} aut_nontriv={ctr.aut_calls}"
                  f"/{len(level)} aut_s={ctr.aut_sec:.2f} {ctr.sec}s", flush=True)
        if not ok:
            raise SystemExit(f"MISMATCH at n={n}: {len(nxt)} != {A000112[n]}")
        if dump and n in dump:
            _dump_level(nxt, n, dump[n])
        level = nxt
    if verbose:
        print(f"[orbit] total {time.time()-total_t:.2f}s")
    return faces, level


def _dump_level(level, n, path):
    fmt = struct.Struct(f"<{n}H")
    with open(path, "wb") as f:
        for rep in sorted(level):
            f.write(fmt.pack(*rep))
    print(f"[dump] {len(level)} level-{n} representatives -> {path}")


def main():
    args = sys.argv[1:]
    use_h2 = "--noh2" not in args
    fp = OUT / "desk3-orbit-faces.json"
    old = json.load(open(fp)) if fp.exists() else {}
    if "--from9" in args:
        n = 10
        for a in args:
            if a.isdigit():
                n = int(a)
        t0 = time.time()
        lvl = load_level(OUT / "desk3-level9-reps.bin", 9)
        print(f"[from9] loaded {len(lvl)} level-9 reps in {time.time()-t0:.2f}s", flush=True)
        f, nxt = census_one(lvl, n, use_h2=use_h2)
        old[str(n)] = f
        json.dump(old, open(fp, "w"), indent=1)
        print(f"saved -> {fp}  ok={f['ok']}")
        return
    nmax = int(args[0]) if args and args[0].isdigit() else 8
    dump = {}
    if "--dump9" in args:
        dump[9] = str(OUT / "desk3-level9-reps.bin")
    faces, level = census(nmax, dump=dump, use_h2=use_h2)
    for f in faces:
        old[str(f["n"])] = f
    json.dump(old, open(fp, "w"), indent=1)
    print(f"saved -> {fp}")


if __name__ == "__main__":
    main()
