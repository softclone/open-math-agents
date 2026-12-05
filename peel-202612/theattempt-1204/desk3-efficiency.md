# desk3 — the 100× census core: Aut-orbit dedup at source + canonical construction path

**Status: WORKING PROTOTYPE, exact at every level tested, 3 independent hash seeds.**
The full unlabeled-poset census to n=11 is reproduced from the definition in **~95 s on one core**
(A000112 gates 183,231 / 2,567,284 / 46,749,427 all hit; tight counts 18 / 27 / 40 all hit).
n=12 is measured on slices and projected at **~35–40 min on 6 workers** (vs the current rig's
7–15 days gen + 1–1.5 days merge + 30 h tight).

Every number below is measured in-process on this host (GP841). Files and commands in §7.

---

## 0. The one idea

Today every raw child is canonicalised (12–23 full `canonical()` searches per surviving class at
n=12) and then a 223 GB k-way merge throws away 22 of every 23 records. **Both costs are avoidable.**

The census needs one representative per isomorphism class, not per labeling. A child of a parent P
is a *construction* (Q, z): "Q = P with the new element z". Every class of size m has exactly m
constructions, one per element, and two constructions are the same iff an automorphism of Q maps
one marked element to the other. So:

> **Rule.** Accept the construction (Q, z) iff `KEY(Q,z)` is the lexicographic minimum over all
> z ∈ Q, where `KEY` is a total order on *marked* isomorphism classes.

Because `KEY` is a function of the marked class alone, the argmin is a function of the class, so
**every unlabeled poset is generated exactly once — no dedup, no merge, no per-child relabeling
search.** `KEY` is evaluated with two 64-bit hash levels and falls through to a complete invariant
only on ties:

```
KEY(Q,z) = ( h1(Q,z), h2(Q,z), iso(Q,z) )
h1  = order-independent 64-bit hash of the (down,up)-degree multiset of Q−z     O(|↓z|+|↑z|)
h2  = the same hash one refinement level up: the profile of Q−z with z replaced by the
      2-chain w1<w2 (down(w1)=down(z), up(w2)=up(z)), in closed form
      h1 + [MIX(d_z,1)+MIX(d_z+1,u_z)−MIX(d_z,u_z)] + Σ_{j<z}[MIX(d_j,u_j+1)−MIX(d_j,u_j)]
iso = canonical form of Q with z PINNED at label m−1, the other m−1 labels block-sorted
      by (down,up) degree.  COMPLETE for marked posets: (Q,z) ≅ (Q′,z′) ⇔ equal forms.
```

Two consequences worth stating plainly:

* **No full `canonical()` search is needed anywhere in the census loop.** The emitted
  representative may carry an arbitrary labeling; every downstream key (Aut, extensions, h1/h2,
  tight test) is isomorphism-invariant. (If you want canonical *keys* at the end, canonicalise the
  1.1e9 accepted children afterwards: ~2 µs each in C = 37 min single core, 6 min on 6 workers.)
* `h2` is a **closed form** (three table edits), not a canonicalisation. Switching from a bare
  profile hash to this refinement cut the exact-fallback rate from **0.94 to 0.36** calls/class in
  Python and to **0.17–0.23** in C.

**Orbit dedup at source** (Aut(P) acting on the extension data (D,U): D = strict down-set,
U = strict up-set of the new element) is kept as the safety net that makes "one construction per
class" hold *within* a parent: two extensions in one Aut(P)-orbit give the same construction and
would both pass the test. Measured value: raw→orbit is only **1.16–1.22×** at n=10–12, so orbit
dedup is **not** where the win is — it is a correctness requirement, and it is cheap (a parent with
an injective (down,up) degree profile has |Aut|=1 by inspection; 51% of the n=11 level and 22% of
the dense n=12 slice qualify).

**Where the win is:** 0 canonical searches per child instead of 1, ~190 ns per child instead of
~800 µs, and 0 bytes of merge instead of 223 GB.

---

## 1. What is verified (ground truth)

### 1.1 Python prototype — exact at n ≤ 10, from the empty poset

`desk3_orbit.py`: pure Python, full Aut group enumerated (no cap, no shortcut),
`canon_pinned` as the exact tie-break. Level by level, starting from the empty poset:

| n | parents | raw ext | orbit reps | **accepted** | A000112 | raw/acc | exact fallback / class | wall |
|---|--------:|--------:|-----------:|-------------:|--------:|--------:|----------------------:|-----:|
| 5 | 16 | 333 | 243 | 63 | 63 | 5.29 | 0.76 | 0.003 s |
| 6 | 63 | 2,100 | 1,533 | 318 | 318 | 6.60 | 0.63 | 0.025 s |
| 7 | 318 | 16,199 | 12,038 | 2,045 | 2,045 | 7.92 | 0.55 | 0.21 s |
| 8 | 2,045 | 154,283 | 118,818 | 16,999 | 16,999 | 9.08 | 0.45 | 2.09 s |
| 9 | 16,999 | 1,857,709 | 1,487,301 | **183,231** | 183,231 | 10.14 | 0.36 | 30.4 s |
| 10 | 183,231 | 28,551,565 | 23,738,557 | **2,567,284** | 2,567,284 | 11.12 | 0.29 | 600.6 s |

`accepted == A000112(n)` at every level with **no dedup set anywhere in the pipeline** — the count
*is* the census. The n=8→9 and n=9→10 numbers equal the rig's unique counts (183,231 / 2,567,284).

### 1.2 C core — exact at n ≤ 11, 3 seeds, and fast

`desk3_core.c`, built with `zig cc` (this host has no gcc/clang/MSVC). Same rule; hash table fixed
at build time; parents with |Aut| > 4096 take a separate exact path (§4).

| run | parents | raw ext | orbit reps | **accepted** | gate | wall (1 core) | parents/s | µs/orbit |
|-----|--------:|--------:|-----------:|-------------:|-----:|--------------:|----------:|---------:|
| k=8 → n=9 | 16,999 | 1,857,709 | 1,488,515 | **183,231** | A000112(9) | 0.29 s | 59,646 | 0.19 |
| k=9 → n=10 | 183,231 | 28,551,565 | 23,746,711 | **2,567,284** | A000112(10) | 4.76 s | 38,518 | 0.20 |
| k=10 → n=11 | 2,567,284 | 563,701,582 | 484,731,591 | **46,749,427** | A000112(11) | 89.9 s | 28,541 | 0.19 |
| k=11 slice A (start 0) | 1,000,000 | 422,065,407 | 307,022,393 | 28,343,285 | — | 86.8 s | 11,518 | 0.28 |
| k=11 slice B (start 20M) | 500,000 | 149,408,680 | 139,454,794 | 11,743,803 | — | 25.2 s | 19,810 | 0.18 |

**Seed invariance — the check that caught a real bug.** Three independent hash tables
(HSEED = 0x5EA7D3C0FFEE, 0x1122334455, 0xABCDEF01), whole levels:

| level | seed 1 | seed 2 | seed 3 | truth |
|---|---:|---:|---:|---:|
| k=8 → n=9 | 183,231 | 183,231 | 183,231 | 183,231 |
| k=9 → n=10 | 2,567,284 | 2,567,284 | 2,567,284 | 2,567,284 |
| k=10 → n=11 | 46,749,427 | 46,749,427 | 46,749,427 | 46,749,427 |

With the **first** tie-break (canonical form of the subdivision z→w1<w2) seed 2 produced
**46,749,428** at n=11: one class emitted twice. The subdivision is *not* a complete invariant of
a marked poset — if Q already contains a 2-chain in the same position, an isomorphism can map the
inserted pair onto the existing one, so two non-automorphic marks can share a subdivision.
Replaced by the pinned canonical form (§0), which is complete by construction. All three seeds now
agree at all three levels. **This is why the n=12 A000112 gate is load-bearing, and why the seed
test belongs in any rerun.**

**Tight-test gates** (definition-based, early exit), from the generated stream:

| n | tight found | dossier face | wall |
|---|---:|---:|---:|
| 9 | **18** | 18 | 0.58 s |
| 10 | **27** | 27 | 12.8 s |
| 11 | **40** | 40 | 320.5 s |

**Exactly-once, checked at the set level (n=10):** 2,567,284 emitted children canonicalised and
put in a set → 2,567,284 distinct forms, 0 duplicates, 0 missing (`can-big.txt` / `can-small.txt`
diff). That diff also caught an earlier high-symmetry-path bug (5 classes missing, 0 extra), which
was fixed and re-gated.

**6-way parallel (load-law shape):** 6 single-threaded cores, 900,000 parents, **9.5 s wall,
94,578 parents/s aggregate**, sum of core time 49.5 s ≈ 5.2× the wall — no contention, no host
distress (each process is ~1 core, no engine cache touched).

### 1.3 Work accounting per unique poset (the headline metric)

| | current rig (n=12) | this core (n=12, measured on slices) |
|---|---|---|
| full `canonical()` searches per unique poset | 12.1–14.9 measured raw/acc (dossier: ~21–23) | **0** |
| exact marked-canonical fallbacks per unique poset | — | **0.171** (slice B) / **0.233** (n=11 level) |
| hash comparisons per orbit rep | — | 3.0–3.2 × h1, 0.035–0.055 × h2 (94–97% of children never reach h2) |
| merge bytes | 223 GB | **0** |
| per-child cost | ~800 µs (Python canonical, n=12) | ~0.19 µs |

---

## 2. Bitset ideal DP (idea 4b): what it actually buys

Two implementations, both verified equal to `ideal_dp.ideal_face` on (total, full cnt matrix):

* **Python, bit-parallel** (`desk3_bitset.py`): the ideal indicator of P is one big integer over
  2^n bit positions (bit S set ⇔ S down-closed), built with n²/4 big-int ANDs; the ideal list is
  extracted with a byte table. This replaces `ideal_face`'s Python-level 2^n scan; the lext DP and
  the pair–cut accumulation stay as they are (they are weighted counts, not bit operations).
* **C** (`tight_test` in `desk3_core.c`): the same lattice, `uint32` lext tables, `int64` pair
  counts, early exit on the interior-pair test.

| n | `ideal_face` (rig) | `ideal_face2` | Python bitset | bitset speedup | **C core** | C vs `ideal_face` |
|---|-------------------:|--------------:|--------------:|---------------:|-----------:|------------------:|
| 9 | — | — | — | — | 1.78 µs | — |
| 10 | 287.8 µs | 241.1 µs | 158.6 µs | 1.81× | ~2.5 µs | ~115× |
| 11 | 512.6 µs | 427.7 µs | 249.2 µs | 2.06× | 3.22 µs | ~159× |
| 12 | 1,097.8 µs | 1,001.9 µs | 599.2 µs | 1.83× | **7.6 µs** random / 11.8 µs in-pipeline / 40.8 µs sparse worst case | **93–144×** |

C column = direct tight-only runs (`mode T`) on real level files: 183,231 posets of size 9 in
0.327 s; 2,567,284 of size 11 in 8.26 s; 30,000 of size 12 in 0.228 s; the n=10 figure is
interpolated.

Honest verdict: **the bit-parallel rewrite alone is only ~1.8–2.1×** — the 8–16× in the dossier
does not materialise in Python, because once the ideal lattice exists the cost is the *weighted* DP
over ideals, not the 2^n mask scan. The 100× on the tight test comes from C. The bitset idea is
still right for the C design: it is why the lattice costs O(n²) big-int-equivalent ops and the
whole test fits in 3.2 µs at n=11.

---

## 3. Projected n=12 cost (explicit arithmetic)

Measured inputs, not assumptions:

* level-11 parents `N = 46,749,427` (file on disk, 22 B rows)
* generation 11,518–19,810 parents/s single core; **94,578 parents/s measured 6-way aggregate**
* tight test 6.9 µs/class at n=11 (in-pipeline), 7.6 µs at n=12 (random sample); use 9 µs
* accepted classes at n=12: `A000112(12) = 1,104,891,746` (the gate, not an estimate)

| phase | single core | 6 workers |
|---|---:|---:|
| generation (46.75M parents @ 18k par/s) | 2,600 s = 43 min | **7–8 min** |
| tight test (1.105e9 classes @ 9 µs) | 9,940 s = 2.8 h | **28 min** |
| k-way merge dedup | **0 s** (nothing to merge) | 0 |
| output | 0 bytes for a count+tight census; 26.5 GB only if level-12 keys are wanted, sequential, unsorted | |
| **total** | **3.6 h** | **≈ 36 min** |

Baseline (dossier, measured): 11,685 chunks × 151–853 s at 6 workers = 7–15 days generation, plus
1–1.5 days merge, plus ~30 h tight ⇒ **10–17 days**.
**Projected speedup: 400–650× at 6 workers; 65–110× on a single core.**

---

## 4. Why the rule is exact (and where it could break)

1. Constructions of a class Q ↔ Aut(Q)-orbits on elements of Q. `KEY` is a marked-class invariant,
   so `argmin_{z∈Q} KEY(Q,z)` is a class function: exactly one construction survives — up to
   automorphic ones, which are one Aut(P)-orbit of the same parent and are removed by orbit dedup.
2. If (Q,x) ≅ (Q,z) then the isomorphism maps Q−x to Q−z and hence is an automorphism of the
   parent, so the two extensions lie in one Aut(P)-orbit. Measured: no class is emitted twice
   (set-verified at n=10; count-verified at n=11 for three hash tables).
3. Failure modes handled explicitly:
   * **hash tie between non-isomorphic constructions** → `canon_pinned` comparison (h2 fires on
     3.5–5.5% of children, the exact comparison on 1.6–2.3%, i.e. 0.17–0.23 calls per class);
   * **huge Aut(P)** (antichains, products): the group cannot be enumerated (12! = 4.79e8 at
     n=12). Parents with |Aut| > 4096 take a second exact path: accept-test *every* extension
     (each is a distinct construction), then dedup the accepted children by class. Measured:
     **3 / 13 / 62 parents at k=8 / 9 / 10 (< 0.003%)**.
4. What is *not* proven: the orbit↔class argument is a proof sketch, and the empirical gates are
   n ≤ 11 plus the n=10 set comparison. For a publishable n=12 claim the A000112(12) gate is the
   load-bearing check — if the count lands exactly, exactly-once held (a duplicate and a miss
   would have to cancel exactly, which the seed test makes implausible).

---

## 5. Design notes for the real run

* **Chunking**: the core is a pure function of (level file, start, count). n=12 = 6 workers ×
  ~7.79M parents each, each streaming its slice, no shared state, no disk output. Resumability =
  one completion line per slice (the rig's part-file scheme is unnecessary).
* **Memory**: each worker seeks into the 1 GB level-11 file and holds its slice (count × 22 B);
  ideal/upset scratch = 3 × 2^11 × 2 B = 12 KB. No hash table anywhere.
* **Disk**: nothing is written unless keys are requested — that removes the 26.5 GB parts +
  26.5 GB merged bin of the current design (and the G: sweep).
* **Load law**: 6 single-threaded processes, ~1 core each, no engine cache; measured 6-way run
  9.5 s wall / 900k parents with no distress.
* **The tight test rides the generation stream** (mode `tight`), which is what makes ~36 min
  end-to-end possible; run separately it costs 2.8 h single core.

---

## 6. Risks / open items

1. **`canon_pinned` completeness** is the load-bearing invariant of the tie-break. It is complete
   by construction (equal forms ⇔ same labeled poset with the mark in the same slot), and the
   n≤11 × 3-seed gates are exact. The earlier subdivision variant failed exactly here, which is
   why this is stated as the invariant rather than an optimisation.
2. **Hash-table dependence of *which* parent emits.** The accepted set per parent depends on the
   64-bit table (different tables ⇒ different parents emit, same total — measured). Reproducing a
   byte-identical stream requires the same table (`splitmix64(HSEED)`, default 0x5EA7D3C0FFEE).
3. **The high-Aut path** is exercised by 3/13/62 parents at k=8/9/10; its cost is
   O(#extensions × canonical) and it is not a bottleneck, but it exists.
4. **n=12 was not run to completion here** (load law + 1 GB input + ~36 min wall). Everything
   needed is present: `desk3_core.exe`, the level-11 file, the chunk recipe in §7.

---

## 7. Files, build, run

All under `C:/Users/user/shop4/data/theattempt-1204/`:

| file | what it is |
|---|---|
| `desk3_orbit.py` | Python prototype (full Aut group, `canon_pinned` fallback); `census`, `census_one`, level dump/load; writes `desk3-orbit-faces.json` |
| `desk3_bitset.py` | big-int ideal indicator + list DP (`ideal_face_bitset2`), equality-checked against `ideal_dp` |
| `desk3_bench_bitset.py` | the µs/poset table in §2 (+ `desk3-bitset-faces.json`) |
| `desk3_core.c` | **the core**: Aut, extension enum, orbit dedup, h1/h2/`canon_pinned` key test, high-Aut path, tight test; modes `count`/`emit`/`tight`/`T`/`Canon` |
| `desk3_core.exe`, `desk3_core_s2.exe`, `desk3_core_s3.exe` | built binaries (three hash seeds) |
| `desk3_dump_levels.py` | dumps canonical level-8/9 reps from the saved pickles |
| `desk3-level9-canon.bin`, `desk3-level10-reps.bin` | level 9 (18 B rows), level 10 (20 B rows) |
| `can-big.txt`, `can-small.txt` | the n=10 exactly-once set comparison |
| `desk3_par6.sh` | 6-way load-law run |

Build (no gcc/clang/MSVC on this host; `ziglang` is a pip-installable full C compiler):

```sh
python -m pip install ziglang            # 102 MB wheel, one-off
python -m ziglang cc -O2 -o desk3_core.exe desk3_core.c
```

Run:

```sh
# one slice, count only
./desk3_core.exe desk3-level10-reps.bin 10 0 2567284 count
# generation + tight test (the n=12 pipeline shape)
./desk3_core.exe C:/Users/user/shop4/data/peel-n11-level11-sorted.bin 11 20000000 500000 tight
```

Full n=12 (~36 min on 6 workers): split `0..46749427` into 6 ranges of ~7.79M, run
`desk3_core.exe <level11> 11 <start> <count> tight` in each, sum `accepted` and `tight`.
Gate: Σ accepted == 1,104,891,746 and Σ tight == 59 (the c(12)−1 prediction).
Re-run one slice with `desk3_core_s2.exe` and check the six slices still sum to the same
`accepted` — the seed test is the cheap consistency check that caught the tie-break bug.

---

## 8. Bottom line

* The exactly-once rule works and is **measured exact at n ≤ 11** (A000112 at 9/10/11, three hash
  seeds; tight 18/27/40), plus a set-level exactly-once proof at n=10.
* Canonical work per unique poset: **~0** (vs 12.1–14.9 full searches today); exact fallbacks
  0.17–0.23; merge 0 bytes.
* One core runs the whole census to n=11 in ~95 s; n=12 projects to **~36 min on 6 workers**
  (from measured rates) versus 10–17 days ⇒ **~400–650×**.
* The one thing that had to be got right was the completeness of the tie-break; the seed test
  found the failure mode, and the fix is now gated by three seeds × three levels.
