# The peeled-Fibonacci boundary observation, burned from the other end

**Desk:** combinatorial derivation (keeper steer 2026-12-03).
**Claim under test:** `tight(n)/n!` runs Fibonacci *minus deviations* — measured
`1,2,3,5,8,12,18` for `n=3..9` vs Fibonacci `1,2,3,5,8,13,21`, deviations `0,0,0,0,0,1,3`.
**Method:** derive the count from the *peel structure* (not a numeric fit), exhibit the
escape families as explicit posets, turn the derivation into a peel-memo census algorithm,
validate it against the shop DP rig at `n<=7`, and measure the speed face.
**GP841:** every number below is printed in-code by the cited script; none is hand-written.

Reproduce:
```
python scripts/peel_structure.py   > data/peel-structure-out.txt   # structure theorem + escape arithmetic
python scripts/peel_escapes.py     > data/peel-escapes-out.txt     # explicit escape posets (matrices)
python scripts/peel_memo.py validate 3 4 5 6                       # per-class #ext exact vs ideal_dp
python scripts/peel_memo.py validate 7                             # n=7 full (background; ~9 min ideal_dp pass)
```
Artifacts: `data/peel-structure-out.txt`, `data/peel-escapes-out.txt`,
`data/peel-escape-families.json`, `data/peel-block-reps.json`,
`data/peel-memo-validate.json`, `data/peel-memo-speed-n7.json`.

---

## 1. Ground (shop census, all measured)

`tight` = posets whose **only** fair pairs sit exactly on the 1/3–2/3 boundary
(`tight_posets_all_fair_pairs_on_boundary`). Census sources: `data/census-n56.json`
(`results.n4..n7`), `data/census-n8.json`, `data/census-n9w2*.json`.

| n | tight(n) labeled | tight(n)/n! | Fibonacci F_{n-1} | deviation |
|---|---|---|---|---|
| 3 | 6        | 1  | 1  | 0 |
| 4 | 48       | 2  | 2  | 0 |
| 5 | 360      | 3  | 3  | 0 |
| 6 | 3600     | 5  | 5  | 0 |
| 7 | 40320    | 8  | 8  | 0 |
| 8 | 483840   | 12 | 13 | 1 |
| 9 | 6531840  | 18 | 21 | 3 |

Because every tight class has `|Aut|=1` (proved below), `tight(n)/n!` **is** the number of
*unlabeled* tight classes `t(n)`. So the question is purely about unlabeled peel structure.

---

## 2. Structure theorem: tight = ordinal sums of two blocks

**Theorem (verified n=3..9, `peel_structure.py`).** A poset is tight iff it is an ordinal
sum of blocks

- `B1 = (0,)` — a singleton;
- `B3 = (4,0,0)` — `chain_2 ⊔ chain_1` (element `2 < 0`, element `1` isolated): **the n=3 seed**;

with **at least one `B3`**. Every such poset has width 2, `|Aut|=1`, and
`linExt = 3^(#B3 blocks)` (values observed: `{3,9,27}`).

*Proof strategy (cardinality squeeze).*
1. **Subset:** every block-model poset is tight — checked per-poset with `ideal_dp.pair_stats`
   (`all_tight=True` for every composition at n=3..9).
2. **Count:** the number of block compositions of `n` into parts `{1,3}` with ≥1 part `3` is
   `c(n)-1`, where `c(n)=c(n-1)+c(n-3)`, `c(0)=c(1)=c(2)=1` (the `-1` removes the all-`1`
   composition = the chain, which has no `B3`). Each block poset has `|Aut|=1`, so it contributes
   exactly `n!` labelings. Hence block-model labelings = `n!·(c(n)-1)`.
3. **Equality:** `n!·(c(n)-1)` equals the census `tight(n)` for every n=3..9 (table below).
   Block-model labelings ⊆ tight labelings with equal finite cardinality ⇒ **equality**.

| n | c(n) | t(n)=c(n)-1 | census tight(n) | n!·t(n) | match | widths | linExt |
|---|---|---|---|---|---|---|---|
| 3 | 2  | 1  | 6       | 6       | ✓ | [2] | [3] |
| 4 | 3  | 2  | 48      | 48      | ✓ | [2] | [3] |
| 5 | 4  | 3  | 360     | 360     | ✓ | [2] | [3] |
| 6 | 6  | 5  | 3600    | 3600    | ✓ | [2] | [3,9] |
| 7 | 9  | 8  | 40320   | 40320   | ✓ | [2] | [3,9] |
| 8 | 13 | 12 | 483840  | 483840  | ✓ | [2] | [3,9] |
| 9 | 19 | 18 | 6531840 | 6531840 | ✓ | [2] | [3,9,27] |

The maximal-antichain layer decomposition of a block poset is a composition of `n` into
`1`s and `2`s **ending in 1 with no adjacent 2s** (a `B3` block contributes layers `2,1`;
a `B1` contributes `1`). This is the peel signature used in §4.

---

## 3. WHY Fibonacci appears at low n — the peel-structure derivation

The peel recurrence (proven in `scripts/bridge2_n6.lean`, theorem `linExt_rec`, line 155):

```
linExt(P) = Σ_{m maximal in P} linExt(P \ m)
```

Counting tight **classes** by their top block gives a recurrence on `t(n)`:

- **Top block `B1`** (top layer size 1): peel the single top element → a tight poset on `n-1`.
  Contributes `t(n-1)`.
- **Top block `B3`** (top layer size 2): the two top maximals are **asymmetric** — one lies above
  the block's bottom singleton, one is isolated. Peeling them *individually* does **not** leave a
  tight poset; the block must be peeled **as a unit of 3**. Removing it leaves an arbitrary
  block-prefix on `n-3` (possibly the all-`B1` chain). Contributes `c(n-3) = t(n-3)+1`.

Hence the **true recurrence is 3-step**:

```
t(n) = t(n-1) + t(n-3) + 1          (verified n=6..9 in peel_structure.py)
```

The `+1` is exactly the case "a `B3` block sitting on top of a pure chain".

**The Fibonacci mirage.** Width 2 *suggests* a 2-step peel — "top layer has size 1 or 2, peel 1 or 2
elements" — i.e. `f(n)=f(n-1)+f(n-2)`. That model is **wrong** for tight posets: the size-2 top
layer of a `B3` block is not a free 2-antichain peel. But the two recurrences share their small
seeds:

```
t:  1, 2, 3, 5, 8, 12, 18, ...   (t(n)=t(n-1)+t(n-3)+1)
F:  1, 2, 3, 5, 8, 13, 21, ...   (f(n)=f(n-1)+f(n-2))
        identical through n=7
```

At `n=8` the 2-step adds `f(6)=5` (the phantom "peel-2" branch) while the 3-step adds `t(5)+1=4`:
first divergence `13 vs 12`. At `n=9`: `21 vs 18`. **Fibonacci is the 2-peel overcount; the
deviations are the structures that overcount admits and the true 3-peel excludes.**

---

## 4. The escape families (explicit posets)

The phantom "peel-2" branch counts width-2 posets with **two adjacent 2-antichain layers**.
Two adjacent 2-antichains create a *symmetric* incomparable pair ⇒ an **interior 1/2 fair pair**
⇒ **not tight**. These are precisely the escapes.

Counting (`peel_structure.py`, `peel_escapes.py`):
```
e(n) = F_{n-3} - t(n-3) - 1 = #compositions of (n-4) into {1,2} containing "22"
d(n) = Σ_{k=8..n} e(k) = F_{n-1} - t(n)        (the cumulative deviation)
```

| n | e(n) | d(n) | actual dev F_{n-1}-(c(n)-1) | match |
|---|---|---|---|---|
| 8  | 1  | 1  | 1  | ✓ |
| 9  | 2  | 3  | 3  | ✓ |
| 10 | 4  | 7  | 7  | ✓ |
| 11 | 8  | 15 | 15 | ✓ |
| 12 | 15 | 30 | 30 | ✓ |

**Distinctness by construction** (`peel_escapes.py`): `E(8) = { layers [1]+c+[2,1] : c an
adj22-composition of 4 }`; `E(n) = {P ⊕ B1 : P∈E(n-1)} ∪ {fresh [1]+c+[2,1]}`. Carried escapes
end in ≥2 trailing 1s, fresh ones end in exactly `[2,1]` ⇒ no collisions ⇒ `|E(n)|=d(n)`.
Every escape verified width-2 and **non-tight** via `ideal_dp` (interior probs all `1/2`).

### n=8 — 1 escape class (deviation 1)
Layers `[1,2,2,2,1]`, `linExt=8`, width 2, `|Aut|=8`, 3 interior `1/2` pairs, **tight=False**.
Adjacency (row `i` below col `j`):
```
0 1 1 1 1 1 1 1
0 0 0 1 1 1 1 1
0 0 0 1 1 1 1 1
0 0 0 0 0 1 1 1
0 0 0 0 0 1 1 1
0 0 0 0 0 0 0 1
0 0 0 0 0 0 0 1
0 0 0 0 0 0 0 0
```

### n=9 — 3 escape classes (deviation 3)
All `linExt=8`, width 2, `|Aut|=8`, 3 interior `1/2` pairs, **tight=False**.

**(a) layers `[1,2,2,2,1,1]`** (the n=8 escape carried by a top singleton):
```
0 1 1 1 1 1 1 1 1
0 0 0 1 1 1 1 1 1
0 0 0 1 1 1 1 1 1
0 0 0 0 0 1 1 1 1
0 0 0 0 0 1 1 1 1
0 0 0 0 0 0 0 1 1
0 0 0 0 0 0 0 1 1
0 0 0 0 0 0 0 0 1
0 0 0 0 0 0 0 0 0
```
**(b) layers `[1,1,2,2,2,1]`** (fresh, bottom singleton padded):
```
0 1 1 1 1 1 1 1 1
0 0 1 1 1 1 1 1 1
0 0 0 0 1 1 1 1 1
0 0 0 0 1 1 1 1 1
0 0 0 0 0 0 1 1 1
0 0 0 0 0 0 1 1 1
0 0 0 0 0 0 0 0 1
0 0 0 0 0 0 0 0 1
0 0 0 0 0 0 0 0 0
```
**(c) layers `[1,2,2,1,2,1]`** (fresh, interior singleton):
```
0 1 1 1 1 1 1 1 1
0 0 0 1 1 1 1 1 1
0 0 0 1 1 1 1 1 1
0 0 0 0 0 1 1 1 1
0 0 0 0 0 1 1 1 1
0 0 0 0 0 0 1 1 1
0 0 0 0 0 0 0 0 1
0 0 0 0 0 0 0 0 1
0 0 0 0 0 0 0 0 0
```

The lift to unlabeled classes is automatic: each matrix is one isomorphism class
(`|Aut|=8` = the swap symmetry of each adjacent 2-antichain pair, `2·2·2=8` for the three
adjacent-22 pairs in the n=8 core; carried/padded variants preserve it).

---

## 5. Algorithmic harvest: `scripts/peel_memo.py`

**Idea.** The peel recurrence is `ideal_dp.ideal_face`'s prefix DP
`lext[I] = Σ_{i maximal in I} lext[I\i]` — but memoized on **ideals of one labeled poset**.
The peel-memo memoizes the *same* recurrence on **unlabeled canonical forms**, so isomorphic
peels across *different* parents share one computation. The harvest is the collapse from
labeled to unlabeled:

| n | labeled posets (A001035) | unlabeled classes (A000112, measured) |
|---|---|---|
| 6 | 130,023   | 318  |
| 7 | 6,129,859 | 2045 |

*(The task brief quoted "n=7 = 3486"; the measured/A000112 value is **2045**. GP841: report the
measured truth.)*

**Components.**
- `gen_unlabeled(n)`: canonical augmentation — grow each `(k-1)`-class by one element via
  `census_n8_lib.expand_children`, canonicalize, dedupe. Counts match A000112 exactly
  (`1,2,5,16,63,318,2045`). Canonical key = min over invariant-block-respecting relabelings of the
  **ordered** relabeled down-tuple (a *complete* isomorphism invariant — the `sorted` variant
  collapses non-isomorphic posets and undercounts 318→315; fixed).
- `PeelMemo.linext`: `linExt(P)=Σ_{m maximal} linExt(peel(P,m))`, memo keyed by canonical form.
- `aut_count`: `|Aut|` by backtracking **isomorphism** `P→P` with degree-invariant pruning.
- **Label bridge:** labeled count of a class = `n!/|Aut|`; aggregate labeled `#ext` =
  `Σ_class (n!/|Aut|)·linExt(class)`.

### Validation faces (exact match required, n<=7)
`peel_memo.py validate` — for **every** unlabeled class, peel-memo `#ext == ideal_dp.ideal_face #ext`,
the multiplicity bridge is verified by the isomorphism check, and the aggregate labeled `#ext` sum
equals an **independent full labeled census** (`census_n56.gen_posets` + `analyze` per poset):

| n | unlabeled classes | labeled posets | labeled #ext (peel-memo = ideal_dp) | per-class exact | bridge |
|---|---|---|---|---|---|
| 3 | 5    | 19      | 42        | ✓ | ✓ |
| 4 | 16   | 219     | 960       | ✓ | ✓ |
| 5 | 63   | 4231    | 42840     | ✓ | ✓ |
| 6 | 318  | 130023  | 3473280   | ✓ | ✓ |
| 7 | 2045 | 6129859 | 485997120 | ✓ | ✓ |

n=7: memo entries = 2451, canonical calls = 7973 (vs 6.1M labeled DPs avoided).

### Speed face (both rigs FULL, incl. generation; measured)
| n | peel-memo | ideal_dp full census | speedup |
|---|---|---|---|
| 6 | 0.072 s (gen 0.035 + ext/aut 0.037) | 4.66 s   | ~65×  |
| 7 | 0.874 s (gen 0.438 + ext/aut 0.436) | 523.59 s | **×599** |

`data/peel-memo-speed-n7.json`: `peel_memo_s=0.874, ideal_dp_s=523.586, speedup=599.07,
unlabeled_classes=2045, labeled_posets=6129859, labeled_ext_sum=485997120, ext_match=True`.
The win is structural: ~2.4k memoized unlabeled DPs replace 6.1M per-labeled-poset DPs.

---

## 6. Lean-stitch implication: what a peel-memo certificate needs

The recurrence is already kernel-proven: `bridge2_n6.lean` `linExt_rec`
(`(linExt (n+1) r).card = ∑ m ∈ maximals r, (linExt n (peel r)).card`), via the `peelPerm`/
`unpeelPerm` bijection (`fiber_card`). A peel-memo **certificate** lifts this from one poset to a
whole census. It needs four ingredients:

1. **Memo table per unlabeled class** — a finite table `{(canonical_i, ext_i, aut_i)}`.
   Each `ext_i` is justified *locally* by `linExt_rec`: `ext_i = Σ_{m maximal} ext(peel_i,m)`,
   where each peel's value is another table entry (or the base `ext(∅)=1`). The kernel checks the
   recurrence per entry — no global DP re-run.
2. **Label-bridge lemma** — `labeled_count(class_i) = n! / aut_i`, with `aut_i = |Aut(P_i)|`
   established by an explicit automorphism enumeration (the `aut_count` isomorphism check).
   Aggregate: `total_#ext = Σ_i (n!/aut_i)·ext_i`.
3. **Canonical-form completeness** — the canonical key is a *complete* isomorphism invariant
   (so memo dedup is sound: equal keys ⇔ isomorphic). In Lean: `canonical P = canonical Q ↔ P ≅ Q`.
   The ordered-relabel-min construction gives this; the `sorted` shortcut does **not** (it merges
   non-isomorphic posets — the 318→315 bug is the concrete counterexample to guard against).
4. **Generation completeness** — canonical augmentation yields every unlabeled poset of size `n`
   exactly once (every `n`-poset deletes to an `(n-1)`-poset that regenerates it). In Lean: a
   surjectivity + no-duplicates lemma over the augmentation step.

**Kernel certificate shape (sketch).**
```
structure PeelMemoCert (n : Nat) where
  table   : List (CanonPoset × Nat × Nat)        -- (canonical_i, ext_i, aut_i)
  rec_ok  : ∀ entry ∈ table, ext_i = ∑ m∈maximals, ext(peel entry m)   -- by linExt_rec
  canon_complete : ∀ P Q, canonical P = canonical Q ↔ Nonempty (P ≅ Q)
  gen_complete   : ∀ P : Poset n, ∃! entry ∈ table, canonical P = entry.canonical
  aut_ok  : ∀ entry, aut_i = Fintype.card (Aut P_i)
  bridge  : total_ext = ∑ entry, (n! / aut_i) * ext_i                  -- label-bridge lemma
```
The kernel verifies `rec_ok` entry-by-entry against the already-proven `linExt_rec`, checks
`canon_complete`/`gen_complete` once (the structural lemmas), and reads off `bridge` as arithmetic.
The expensive part (6.1M DPs) is replaced by ~2.4k local recurrence checks + two structural lemmas.

**Boundary-class corollary.** Restricting the table to the block-model classes (§2) gives a
*closed-form* certificate for the tight census: `tight(n) = n!·(c(n)-1)`, `c(n)=c(n-1)+c(n-3)`,
with the escape families (§4) as the explicit witnesses that the Fibonacci 2-peel overcount is
exactly `d(n)=F_{n-1}-(c(n)-1)`. The deviation is not noise — it is a named, constructible family.

---

## 7. Summary

- **Why Fibonacci:** tight classes are ordinal sums of `B1` and `B3=chain₂⊔chain₁`; the true peel
  recurrence is **3-step** `t(n)=t(n-1)+t(n-3)+1`, which numerically coincides with the 2-step
  Fibonacci recurrence through n=7 (small-seed coincidence), then diverges.
- **What peels away:** the deviations `1,3,7,15,30,...` are the **adjacent-2-antichain-layer**
  width-2 posets (interior `1/2` fair pairs) that the phantom 2-peel admits — exhibited explicitly
  at n=8 (1 class) and n=9 (3 classes) as adjacency matrices.
- **Harvest:** `peel_memo.py` counts `#ext` by memoizing the proven peel recurrence on unlabeled
  canonical forms; exact match vs `ideal_dp` on all classes n=3..7, label bridge verified by
  isomorphism check, **×599 speedup at n=7** (0.87s vs 523.59s, both rigs full).
- **Lean stitch:** a peel-memo certificate = memo table + per-entry `linExt_rec` checks +
  canonical-completeness + generation-completeness + label-bridge lemma.