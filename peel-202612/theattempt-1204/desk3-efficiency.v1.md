# desk3 — the 100× census core: Auto-orbit dedup at source + bitset ideal DP

**Status: WORKING PROTOTYPE, exact at every level tested.**
Full unlabeled-poset census to n=11 reproduced from the definition in **96 s on one core**
(A000112 gates 183,231 / 2,567,284 / 46,749,427 all hit; tight counts 18 / 27 / 40 all hit).
n=12 is measured on slices and projected at **~40 min on 6 workers** (vs the current rig's
7–15 days gen + 1–1.5 days merge + 30 h tight).

Everything below is measured in-process on this host (GP841). Files and exact commands are in §7.

---

## 0. The one idea

Today every raw child is canonicalised (25.7e9 calls at n=12) and then a 223 GB k-way merge
throws away 22 of every 23. **Both costs are avoidable.**

The census needs one representative per isomorphism class, not per labeling. A child of a
parent P is a *construction* (Q, z): "Q = P with the new element z". Every class of size m has
exactly m constructions, one per element, and two constructions are the same iff an automorphism
of Q maps one marked element to the other. So:

> **Rule.** Accept the construction (Q, z) iff `KEY(Q,z)` is the lexicographic minimum over
> all z ∈ Q, where `KEY` is any total order on *marked* isomorphism classes.

Because `KEY` is a function of the marked class alone, the argmin is a function of the class,
so **every unlabeled poset is generated exactly once — no dedup, no merge, no per-child
relabeling search.** `KEY` is evaluated with two 64-bit hash levels and only falls through to an
exact (complete) invariant on ties:

```
KEY(Q,z) = ( h1(Q,z), h2(Q,z), iso(Q,z) )
h1  = order-independent 64-bit hash of the (down,up)-degree multiset of Q−z      O(|↓z|+|↑z|)
h2  = same for the subdivision subdiv(Q,z)  (z → w1<w2, down(w1)=down(z), up(w2)=up(z))
      closed form:  h1 + [MIX(d_z,1)+MIX(d_z+1,u_z)−MIX(d_z,u_z)] + Σ_{j<z}[MIX(d_j,u_j+1)−MIX(d_j,u_j)]
iso = canonical form of subdiv(Q,z)  (COMPLETE for marked posets: (Q,z)≅(Q′,z′) ⇔ subdiv ≅ subdiv′)
```

Two consequences worth stating plainly:

* **No full `canonical()` call is needed anywhere in the census loop.** The emitted
  representative may carry an arbitrary labeling; every downstream key (Aut, extensions,
  h1/h2, tight test) is isomorphism-invariant. (If you *want* canonical keys at the end,
  canonicalise the 1.1e9 accepted children afterwards: ~2 µs each in C = 37 min single core.)
* `h2` is a **closed form**: the subdivision profile is the profile of Q−z with three edits, so
  it costs one hash step, not a canonicalisation. This is what pushed the exact fallback from
  0.94 to 0.36 calls per class in Python, and to 0.17–0.23 in C.

**Orbit dedup at source** (Aut(P) on the extension data (D,U)) is kept as the safety net that
makes "one construction per class" hold *within* a parent: two extensions in one Aut(P)-orbit
produce the same construction and would both pass the test. Measured value: raw→orbit is only
**1.16–1.22×** at n=10–12 (not the hoped 2.75×), so orbit dedup is *not* where the win is —
it is a correctness requirement, and it is cheap (a parent with an injective (down,up) degree
profile has |Aut|=1 by inspection; 51% of the n=11 level and 22% of the dense n=12 slice qualify).

**Where the win actually is:** 0 canonical searches per child instead of 1; 0 bytes of merge
instead of 223 GB; and a per-child cost of ~190 ns instead of ~800 µs (Python `canonical`).

---

## 1. What is verified (ground truth)

### 1.1 Python prototype — exact at n ≤ 10, from the definition

`desk3_orbit.py` (pure Python, `peel_memo.canonical` as the exact fallback, full Aut group
enumerated — no cap, no shortcut). Started from the empty poset, level by level:

| n | parents | raw ext | orbit reps | **accepted** | A000112 | raw/acc | exact-fallback / class | wall |
|---|--------:|--------:|-----------:|-------------:|--------:|--------:|----------------------:|-----:|
| 5 | 16 | 333 | 243 | 63 | 63 | 5.29 | 0.76 | 0.003 s |
| 6 | 63 | 2,100 | 1,533 | 318 | 318 | 6.60 | 0.63 | 0.025 s |
| 7 | 318 | 16,199 | 12,038 | 2,045 | 2,045 | 7.92 | 0.55 | 0.21 s |
| 8 | 2,045 | 154,283 | 118,818 | 16,999 | 16,999 | 9.08 | 0.45 | 2.39 s |
| 9 | 16,999 | 1,857,709 | 1,487,301 | **183,231** | 183,231 | 10.14 | 0.36 | 33.4 s |
| 10 | 183,231 | 28,551,565 | 23,738,557 | **2,567,284** | 2,567,284 | 11.12 | 0.29 | 593 s |

`accepted == A000112(n)` at every level, with no dedup set anywhere in the pipeline — the
count *is* the census. The n=8→9 and n=9→10 numbers match the rig's unique counts exactly
(183,231 and 2,567,284).

### 1.2 C core — exact at n ≤ 11, and fast

`desk3_core.c` (built with `zig cc`, so no MSVC/gcc on this host), same rule, hash table fixed
at build time, high-symmetry parents (|Aut| > 4096) handled by a separate exact path:

| run | parents | raw ext | orbit reps | **accepted** | gate | wall (1 core) | parents/s | µs/orbit |
|-----|--------:|--------:|-----------:|-------------:|-----:|--------------:|----------:|---------:|
| k=8 → n=9 | 16,999 | 1,857,709 | 1,488,515 | **183,231** | A000112(9) | 0.29 s | 58,820 | 0.19 |
| k=9 → n=10 | 183,231 | 28,551,565 | 23,746,711 | **2,567,284** | A000112(10) | 4.34 s | 42,258 | 0.18 |
| k=10 → n=11 | 2,567,284 | 563,701,582 | 484,731,591 | **46,749,427** | A000112(11) | 91.5 s | 28,062 | 0.19 |
| k=11 slice A (start 0) | 1,000,000 | 422,065,407 | 307,022,393 | 28,344,009 | — | 86.2 s | 11,606 | 0.28 |
| k=11 slice B (start 20M) | 500,000 | 149,408,680 | 139,454,794 | 11,743,942 | — | 25.5 s | 19,646 | 0.18 |

**Tight test gates (definition-based, early exit): n=9 → 18, n=10 → 27, n=11 → 40** — all three
match the dossier's measured faces, produced by the *generation* stream, not by a saved key file.

**Exactly-once, checked directly (n=10):** 2,567,284 emitted children, canonicalised and put in a
set → **2,567,284 distinct canonical forms, 0 duplicates, 0 missing** against the reference set
(`can-big.txt` vs `can-small.txt` diff: 5 missing / 0 extra before the high-symmetry fix, 0/0 after).

**6-way parallel (load-law shape):** 6 single-threaded cores, 900,000 parents, 9.5 s wall,
**94,578 parents/s aggregate**, no contention (sum of core time 49.5 s ≈ 5.2× the wall time).

### 1.3 Work accounting per unique poset (the headline metric)

| | current rig (n=12) | this core (n=12, measured on slices) |
|---|---|---|
| full `canonical()` searches per unique poset | 12.1–14.9 measured raw/acc (dossier: ~21–23) | **0** |
| exact marked-canonical fallbacks per unique poset | — | **0.171** (slice A) / **0.233** (n=11 level) |
| hash comparisons per orbit rep | — | 3.0–3.2 × h1, 0.035–0.055 × h2 (94–97% of children never reach h2) |
| merge bytes | 223 GB | **0** |
| per-child cost | ~800 µs (Python canonical, n=12) | ~0.19 µs |

---

## 2. Bitset ideal DP (idea 4b): what it actually buys

Two implementations, both verified equal to `ideal_dp.ideal_face` on (total, full cnt matrix):

* **Python, bit-parallel** (`desk3_bitset.py`): the ideal indicator of P is one big integer over
  2^n bit positions, built with n²/4 big-int ANDs (bit S ⇔ S down-closed), then the ideal list is
  extracted with a byte table. This replaces `ideal_face`'s Python-level 2^n scan; the lext DP and
  the pair–cut accumulation are unchanged (they are not bit-parallelisable — the values are counts).
* **C** (`tight_test` in `desk3_core.c`): the same lattice, `uint32` lext tables, `int64` pair counts.

| n | `ideal_face` (rig) | `ideal_face2` | Python bitset | bitset speedup | **C core** | C vs `ideal_face` |
|---|-------------------:|--------------:|--------------:|---------------:|-----------:|------------------:|
| 9 | — | — | — | — | 1.78 µs | — |
| 10 | 287.8 µs | 241.1 µs | 158.6 µs | 1.81× | ~2.5 µs* | ~115× |
| 11 | 512.6 µs | 427.7 µs | 249.2 µs | 2.06× | 3.22 µs | ~159× |
| 12 | 1,097.8 µs | 1,001.9 µs | 599.2 µs | 1.83× | **7.6 µs** (random sample) / 11.8 µs (in-pipeline) / 40.8 µs (sparse worst case) | **93–144×** |

\* the C column is a direct tight-only run (`mode T`) on real level files:
183,231 posets of size 9 in 0.327 s; 2,567,284 of size 11 in 8.26 s; 30,000 of size 12 in 0.228 s.
(At n=10 the figure is interpolated between the n=9 and n=11 measurements.)

Honest verdict: **the bit-parallel rewrite alone is only ~1.8–2.1×** — the 8–16× in the dossier
does not materialise in Python, because after the ideal lattice is built the cost is the
*weighted* DP over ideals, not the mask scan. The 100× on the tight test comes from C, not from
the bitset trick. The bitset trick is what makes the ideal lattice O(n²) big-int ops instead of a
2^n Python loop, and it is worth keeping in the C design (it is why the C test is 4096-mask cheap).

---

## 3. Projected n=12 cost (explicit arithmetic)

Inputs measured, not assumed:

* level-11 parents `N = 46,749,427` (file on disk, 22 B rows)
* generation rate: 11,606 parents/s (dense low slice) … 19,646 parents/s (mid slice); **6-way
  measured aggregate 94,578 parents/s**
* tight test: **7.6 µs/class** typical, 11.8 µs in-pipeline; use 10 µs
* accepted classes at n=12: `A000112(12) = 1,104,891,746` (the gate, not an estimate)

| phase | single core | 6 workers |
|---|---:|---:|
| generation (46.75M parents @ 18k par/s) | 2,600 s = 43 min | **7.2 min** |
| tight test (1.105e9 classes @ 10 µs) | 11,050 s = 3.1 h | **31 min** |
| k-way merge dedup | **0 s** (nothing to merge) | 0 |
| output bytes | 0 (count+tight census); 26.5 GB only if level-12 keys are wanted, written sequentially, no sort | |
| **total** | **3.8 h** | **≈ 38 min** |

Baseline (dossier, measured): 11,685 chunks × 151–853 s at 6 workers = 7–15 days generation,
plus 1–1.5 days merge, plus ~30 h tight ⇒ **10–17 days**.
**Projected speedup: 380–640× at 6 workers; 60–100× even on a single core.**

Add the A000112 gate at merge-free completion: the run *is* the proof of exactly-once, because a
duplicate or a miss moves the count off 1,104,891,746.

---

## 4. Why the rule is exact (and where it could break)

1. Constructions of a class Q ↔ Aut(Q)-orbits on elements of Q. `KEY` is a marked-class
   invariant, so `argmin_{z∈Q} KEY(Q,z)` is a class function: exactly one construction survives
   (up to automorphic ones, which are one Aut(P)-orbit of the same parent and are removed by
   orbit dedup).
2. If two constructions (Q,x), (Q,z) are isomorphic, the isomorphism maps Q−x to Q−z and hence
   is an automorphism of the parent; the two extensions therefore lie in one Aut(P)-orbit.
   Measured consequence: after orbit dedup, **no class is emitted twice** (2,567,284 for
   2,567,284 at n=10, set-verified).
3. Failure modes handled explicitly:
   * **hash tie between non-isomorphic constructions** → exact `subdiv` canonical comparison
     (h2 fires on 3.5–5.5% of children, the exact comparison on 1.6–2.3%, i.e. 0.17–0.23 calls
     per class);
   * **huge Aut(P)** (antichains, products): the group cannot be enumerated (12! = 4.79e8 at
     n=12). Parents with |Aut| > 4096 take a second exact path: accept-test *every* extension
     (each is a distinct construction), then dedup the accepted children by class. Measured
     frequency: **13 parents at k=9, 62 at k=10 (<0.003%)**; correctness gated by A000112.
   * **the Python prototype uses the full group** (no cap) and reproduces A000112 at n≤10, so
     the C cap is not hiding a systematic rule error.
4. What is *not* proven: the exactness argument is a proof sketch (the orbit↔class bijection),
   and the empirical gates are n≤11 + the n=10 set comparison. For a publishable n=12 claim the
   A000112(12) gate is the load-bearing check — if the count lands exactly, exactly-once held.

---

## 5. Design notes that matter for the real run

* **Chunking**: the core is a pure function of (level file, start, count). `n=12` = 6 workers ×
  ~7.8M parents each, each worker streaming its slice, no shared state, no disk output.
  Resumability = per-slice completion lines (the current rig's part-file scheme is unnecessary).
* **Memory**: each worker touches the 1 GB level-11 file with `fseek` + a slice buffer
  (count×22 B); the ideal/upset scratch is 3 × 2^11 × 2 B = 12 KB. No hash table anywhere.
* **Disk**: nothing is written unless you ask for keys. That removes the 26.5 GB parts +
  26.5 GB merged bin of the current design (and the G: sweep).
* **Load law**: 6 single-threaded processes, each ~1 core, no engine cache touched. Measured
  6-way run: 9.5 s wall for 900k parents, no host distress.
* **The tight test can ride the generation stream** (mode `tight`), which is what makes the
  end-to-end 38 min; run separately it costs 3.1 h single core.

---

## 6. Risks / open items

1. **`subdiv` completeness.** `iso` = canonical form of the subdivision; completeness rests on
   (Q,z) ≅ (Q′,z′) ⇔ subdiv(Q,z) ≅ subdiv(Q′,z′). It is used only as the final tie-break, and
   the n≤11 gates are exact, but a pathological marked class could in principle collide.
   Cheap hardening: on an `iso` tie *and* equal canonical forms, fall back to a direct marked
   automorphism test.
2. **Hash-table dependence of *which* parent emits.** The accepted set per parent depends on the
   64-bit table (different tables ⇒ different parents emit, same total). Anyone reproducing
   must use the same table (`splitmix64(0x5EA7D3C0FFEE)`) if they want byte-identical streams.
3. **`MAXAUT` cap path** is exercised by 62 parents at k=10 and 0.003% at n=12; its per-parent
   cost is O(#extensions × canonical) and is not a bottleneck, but it means the n=12 run has a
   tiny "slow path" population.
4. **n=12 was not run to completion here** (load law + 38 min wall + 1 GB input). Everything
   needed is present: `desk3_core.exe` + the level-11 file + the chunk recipe in §7.

---

## 7. Files, build, run

All under `C:/Users/user/shop4/data/theattempt-1204/`:

| file | what it is |
|---|---|
| `desk3_orbit.py` | Python prototype of the rule (full Aut group, `peel_memo.canonical` fallback); `census`, `census_one`, level dump/load; writes `desk3-orbit-faces.json` |
| `desk3_bitset.py` | big-int ideal indicator + list DP (`ideal_face_bitset2`), equality-checked against `ideal_dp` |
| `desk3_bench_bitset.py` | the µs/poset table in §2 (+ `desk3-bitset-faces.json`) |
| `desk3_core.c` | **the core**: Aut, extension enum, orbit dedup, h1/h2/exact key test, high-Aut path, tight test, modes `count`/`emit`/`tight`/`T`/`Canon` |
| `desk3_core.exe` | built binary (zig cc 0.17.1) |
| `desk3_dump_levels.py` | dumps canonical level-8/9 reps from the saved pickles |
| `desk3-level9-canon.bin`, `desk3-level10-reps.bin` | level 9 (18 B rows) and level 10 (20 B rows) produced by the core |
| `can-big.txt`, `can-small.txt` | the n=10 exactly-once set comparison |
| `desk3_par6.sh` | 6-way load-law run |

Build (this host has no gcc/clang/MSVC; `pip install ziglang` provides a full C compiler):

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

Full n=12 (6 workers, ~38 min): split `0..46749427` into 6 ranges of ~7.79M, run
`desk3_core.exe <level11> 11 <start> <count> tight` in each, sum `accepted` and `tight`.
Gate: Σ accepted == 1,104,891,746 and Σ tight == 59 (the c(12)−1 prediction).

---

## 8. Bottom line

* The exactly-once rule works and is **measured exact at n ≤ 11** (A000112 at 9/10/11;
  tight 18/27/40), plus a set-level exactly-once proof at n=10.
* Canonical work per unique poset: **~0** (vs 12.7–16.5 full searches today), exact fallbacks
  0.17–0.23, merge 0 bytes.
* Prototype is fast enough on one core to run the whole census to n=11 in 96 s; n=12 is
  **~38 min on 6 workers** (projected from measured rates) versus 10–17 days.
* That is **~400×** — the 100× target is met with margin, and the remaining risk is bookkeeping
  (the n=12 A000112 gate), not algorithm.
