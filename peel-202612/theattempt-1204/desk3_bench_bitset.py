#!/usr/bin/env python3
"""desk3_bench_bitset.py -- bitset ideal-lattice DP vs the rig's ideal_face.

Samples real classes from the measured level files at n=10,11,12 and times
  ideal_dp.ideal_face        (what peel_memo_n12.tight_test calls)
  ideal_dp.ideal_face2       (ideal_lattice DFS variant)
  desk3_bitset.ideal_face_bitset2  (big-int ideal indicator + list DP)
verifying total + full cnt matrix equality on every sampled poset.
GP841: all numbers measured here.
"""
import sys, time, json, struct, random
from pathlib import Path

sys.path.insert(0, "C:/Users/user/shop4/scripts")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import ideal_dp as D
import desk3_bitset as B
import desk3_orbit as O          # side effect: extends BITS_CACHE / POPCOUNT to 4096

OUT = Path("C:/Users/user/shop4/data/theattempt-1204")
DATA = Path("C:/Users/user/shop4/data")
random.seed(3)


def sample(path, k, cnt):
    size = k * 2
    n = Path(path).stat().st_size // size
    idx = sorted(random.sample(range(n), min(cnt, n)))
    out = []
    with open(path, "rb") as f:
        for i in idx:
            f.seek(i * size)
            out.append(struct.unpack(f"<{k}H", f.read(size)))
    return out


def bench(ps, n, reps=1):
    t = {"ideal_face": 0.0, "ideal_face2": 0.0, "bitset2": 0.0}
    bad = 0
    for down in ps:
        for name, fn in (("ideal_face", D.ideal_face),
                         ("ideal_face2", D.ideal_face2),
                         ("bitset2", B.ideal_face_bitset2)):
            t0 = time.perf_counter()
            for _ in range(reps):
                r = fn(down, n)
            t[name] += (time.perf_counter() - t0) / reps
        a = D.ideal_face(down, n)
        c = B.ideal_face_bitset2(down, n)
        if a["total"] != c["total"] or a["cnt"] != c["cnt"]:
            bad += 1
    m = len(ps)
    return {k2: round(v / m * 1e6, 2) for k2, v in t.items()}, bad


def main():
    res = {}
    for n, path in ((10, OUT / "desk3-level10-reps.bin"),
                    (11, DATA / "peel-n11-level11-sorted.bin"),
                    (12, DATA / "peel-n11-level11-sorted.bin")):
        # n=10: level-10 file has 10-element rows -> test as n=10
        # n=11: level-11 file rows (11 elements) tested as 11-element posets
        # n=12: children of sampled level-11 parents
        if n == 12:
            pars = sample(DATA / "peel-n11-level11-sorted.bin", 11, 40)
            import desk3_orbit as O
            ps = []
            for P in pars:
                for ch in O.L.expand_children(P, 11):
                    ps.append(ch)
                    if len(ps) >= 60:
                        break
                if len(ps) >= 60:
                    break
        else:
            ps = sample(path, n, 60)
        reps = 1 if n >= 12 else 3
        t, bad = bench(ps, n, reps)
        sp = round(t["ideal_face"] / t["bitset2"], 2) if t["bitset2"] else 0
        print(f"n={n} sampled={len(ps)} mismatches={bad} us/poset "
              f"ideal_face={t['ideal_face']} ideal_face2={t['ideal_face2']} "
              f"bitset2={t['bitset2']} speedup={sp}x", flush=True)
        res[str(n)] = {"sampled": len(ps), "mismatches": bad, "us": t, "speedup": sp}
    json.dump(res, open(OUT / "desk3-bitset-faces.json", "w"), indent=1)
    print("saved -> desk3-bitset-faces.json")


if __name__ == "__main__":
    main()
