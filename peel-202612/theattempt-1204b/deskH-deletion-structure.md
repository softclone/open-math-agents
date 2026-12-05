# deskH — The deletion structure of tight posets

Date: 2026-12-04. Desk H. Brief: prove the deletion-structure theorem for
block chains, verify it on the full census lists n ≤ 12, and measure the
tight-density faces. Companion code and raw faces in this directory
(`delib.py`, `ext_enum_all.py`, `block_del_check.py`, `parse_dump.py`,
`analyze_census.py`, `census_elem_del.py`, `del_bc.py`, `d12_verify.py`,
`scan_rel.py`, `density_faces.py`; JSON faces alongside).
GP841: every number below was computed by this code, not by hand.

---

## 0. Status in one box

**Proved here.**

* **Theorem D (element deletion in block chains).** For a block chain `Q` and
  an element `z`: `Q − z` is a block chain **iff** `z` is a point of a `B1`
  block or the free point of a `B3` block. Consequently every tight `Q` has
  **exactly one** maximal element `z` with `Q − z` tight or a chain, and it is
  canonical: the top `B1` point, or the free point of the top `B3`.
* **Theorem E (maximal point-extension grammar).** For a block chain `P`, a new
  maximal element `z` above an ideal `I` gives a tight `Q = P + z` **iff**
  (E1) `I = P` and `P` is tight, or (E2) `P = I ⊕ B1 ⊕ B1` (the top two blocks
  are singletons) and `Q = I ⊕ B3`. Nothing else is tight.
* **Corollary (grammar/bijection).** `tight(n+1) = {P⊕B1 : P tight(n)} ⊔
  {I⊕B3 : I ∈ BC(n−2)}`, a bijection; hence `t(n+1) = t(n) + t(n−2) + 1`, the
  supergolden recurrence, by a structural bijection.
* **Theorem F (equivalence).** Given E and the already-proved point-parallel
  rigidity (desk1 Lemma 4.4), the general deletion statement (D) is
  **equivalent** to the forward classification `tight ⟹ block chain`
  (T1(⟹)). The whole remaining content of the forward direction is the
  multiple-maximal-element case of (D).

**Verified on census data.**

* Census tight lists produced by the C core at n = 9, 10, 11 (18, 27, 40
  distinct forms) and n = 12 (59 forms, **identical canonical form sets on
  seed s1 and seed s2**). Every form is a block chain; every form has exactly
  one good maximal deletion, landing in the census tight set at n−1 or on the
  chain.
* Full single-element deletion rule checked on the census lists: 270 + 440 +
  708 single-element deletions at n = 10, 11, 12, **0 violations**.
* The tail-slice datum is structural: the 59 tight forms at n = 12 can only be
  generated from the **171** distinct one-element deletions of the 59 block
  chains, and all 171 sit in the last 2,752,901 rows of the 46,749,427-row
  level-11 file (last 5.89 %), inside slice 5. Slices 0–4 are zero for **any**
  hash seed and **any** canonical-key choice.

**Open.** (D) for arbitrary posets (equivalently T1(⟹), by Theorem F).
The case `|Max(Q)| = 1` is a one-line proof; only `|Max(Q)| ≥ 2` is open.

---

## 1. Setup

A finite poset is **tight** if it has at least one fair pair and no strictly
interior pair, i.e. every incomparable pair has `Pr[x<y] ∈ {1/3, 2/3}` and at
least one pair exists. Write `B1` for the one-point poset and
`B3 = chain2 ⊔ point = {p<q, r free}`. A **block chain** (BC) is an ordinal sum
of `B1` and `B3` blocks; `BC≥1` means at least one `B3`.

* **Theorem A** (desk1, proved): every `BC≥1` poset is tight, with
  `e(P) = 3^k` (`k` = number of `B3` blocks), every incomparable pair exactly
  `1/3` or `2/3`, width 2, and trivial automorphism group.
* **Theorem T1(⟹)** (open in general, verified through n = 12): every tight
  poset is a `BC≥1`.
* **Lemma 4.4** (desk1, proved; re-verified here): for a block chain `J`,
  `J ⊔ point` is interior-free **iff** `J = chain2`. Equivalently, the only
  block chain that can sit in parallel with a maximal point without creating
  an interior pair is the `B3` seed. Re-verified for all block chains of size
  2..12: **186 checked, 0 violations** (`lemma44_check.py`).

The census independently confirms T1(⟹) through n = 12 (0 counterexamples in
1,104,891,746 unlabeled posets at n = 12); so on the verified range,
tight = BC≥1 exactly.

Notation: for `z ∈ Q`, `z` is **maximal** if nothing is above it; `I = ↓z`
is its down-set (an ideal), and `J = Q \ I` is the set of elements incomparable
to `z` (a filter, because `z` is maximal).

---

## 2. Theorem D — deleting one element from a block chain

**Theorem D1 (element-deletion rule).** Let `Q` be a block chain and `z ∈ Q`.
Then `Q − z` is a block chain **iff** `z` is a point of a `B1` block or the
free point of a `B3` block. In a tight `Q` with `k` `B3` blocks this gives
exactly `n − 2k` removable elements.

*Proof.* If `z` is a `B1` point, deleting it removes one block and leaves the
ordinal sum of the remaining blocks. If `z = r`, the free point of a `B3`,
then `B3 − r = chain2 = B1 ⊕ B1`, so the block splits into two singleton
blocks and the result is again a block chain. If `z = p` (bottom of the
2-chain in `B3`), then `B3 − p = antichain2`; if `z = q` (top), then
`B3 − q = antichain2` as well. A block-chain decomposition is the unique
decomposition into ordinal-sum-indecomposable factors; `B1` and `B3` are
indecomposable, `antichain2` is indecomposable but is neither `B1` nor `B3`.
So the residual `antichain2` factor prevents `Q − z` from being a block chain.
(Indecomposability of `B3`: its incomparable pairs `(p,r)`, `(q,r)` cannot be
split across an ordinal sum, since an ordinal sum has all cross pairs
comparable.) ∎

**Theorem D2 (unique maximal good deletion).** Let `Q` be a tight block chain
(`BC≥1`, `n ≥ 3`). Then there is **exactly one** maximal element `z` such that
`Q − z` is tight or a chain:

* if the top block is `B1` with point `z`: `Q − z` is the block chain below it,
  tight iff it still contains a `B3`, else a chain;
* if the top block is `B3` with elements `p<q` and free `r`: the maximal
  elements are `q` and `r`; deleting `r` gives the block chain below with the
  top block replaced by `chain2` (tight iff a `B3` remains, else a chain);
  deleting `q` gives a top `antichain2` block, with `Pr[p<r] = 1/2` strictly
  interior, so it is neither tight nor a chain.

*Proof.* The only maximal elements lie in the top block. The `B1` case is
immediate. In the `B3` case, `Q − r` is `I ⊕ B2 = I ⊕ B1 ⊕ B1`, a block chain;
`Q − q` is `I ⊕ antichain2` and by series transparency the pair `(p,r)` keeps
probability `1/2`, an interior pair. ∎

So the **canonical deletion** is well defined: peel the top `B1` point, or the
free point of the top `B3`. Every tight block chain descends uniquely along
maximal deletions to a chain.

### Verified faces

Block models (all `c(n) − 1` compositions with a 3), n = 4..12
(`block_del_check.json`):

| n | tight Q | exactly 1 good | 0 good | >1 good | good→tight | good→chain | bad maximal deletions |
|---|---------|----------------|--------|---------|-----------|-----------|-----------------------|
| 4 | 2 | 2 | 0 | 0 | 1 | 1 | 1 |
| 5 | 3 | 3 | 0 | 0 | 2 | 1 | 1 |
| 6 | 5 | 5 | 0 | 0 | 4 | 1 | 2 |
| 7 | 8 | 8 | 0 | 0 | 7 | 1 | 3 |
| 8 | 12 | 12 | 0 | 0 | 11 | 1 | 4 |
| 9 | 18 | 18 | 0 | 0 | 17 | 1 | 6 |
| 10 | 27 | 27 | 0 | 0 | 26 | 1 | 9 |
| 11 | 40 | 40 | 0 | 0 | 39 | 1 | 13 |
| 12 | 59 | 59 | 0 | 0 | 58 | 1 | 19 |

`bad maximal deletions = c(n−3)`: exactly the tight posets whose top block is
`B3`, each contributing the extra maximal element `q`. The good deletion map
`Q ↦ Q − z*` has fibres of size 1 or 2 only; fibre size 2 occurs exactly for
`Q` of the form `I ⊕ B3` (the two preimages of `I ⊕ B1 ⊕ B1` are
`I ⊕ B1 ⊕ B1 ⊕ B1` and `I ⊕ B3`), giving `t(n−3)` fibres of size 2 at level n
— measured: 18 at n = 12 (= t(9)), 12 at n = 11 (= t(8)).

Census lists (C-core forms, `analyze_census.json`, `d12_verify.json`):

| n | records | distinct forms | exactly 1 good | 0 | >1 | good→tight(n−1) | good→chain |
|---|---------|----------------|----------------|---|----|------------------|------------|
| 10 | 27 | 27 | 27 | 0 | 0 | 26 | 1 |
| 11 | 40 | 40 | 40 | 0 | 0 | 39 | 1 |
| 12 | 59 | 59 | 59 | 0 | 0 | 58 | 1 |

The full element-deletion rule on the census lists (`census_elem_del.py`;
targets are the census tight set at n−1 plus the chain):
n = 10: 270 deletions, 0 violations, removable counts `{4:4, 6:15, 8:8}`;
n = 11: 440 deletions, 0 violations, `{5:10, 7:21, 9:9}`;
n = 12: 708 deletions, 0 violations, `{4:1, 6:20, 8:28, 10:10}`.
In every case removable ⇔ role `B1` or `free`, non-removable ⇔ role `p` or `q`.

---

## 3. Theorem E — the maximal point-extension grammar

**Theorem E.** Let `P` be a block chain, `z` a new element that is maximal in
`Q = P + z`, `I = ↓_P(z)`, `J = P \ I`. Then `Q` is tight **iff** one of:

* **(E1)** `I = P` and `P` is tight; then `Q = P ⊕ B1`;
* **(E2)** `J = chain2`; then `P = I ⊕ B1 ⊕ B1` and `Q = I ⊕ B3`, tight for
  every block chain `I` (including `I = ∅`, giving `B3`).

*Proof.*

**Case A: `I` is a union of complete blocks.** Then `I` is a prefix of blocks
and `J` a suffix. Every element of `I` is below every element of `J`, and `z`
is above `I`, incomparable to `J`; hence
`Q = I ⊕ (B1 ⊔ J)`, with `B1 = {z}`.

* If `J = ∅`: `Q = P ⊕ B1`, and by series transparency every within-`P` pair
  keeps its probability. So `Q` tight ⟺ `P` tight (E1).
* If `J ≠ ∅`: `B1 ⊔ J` is a factor of the ordinal sum, so an interior pair
  there is interior in `Q`. By point-parallel rigidity (Lemma 4.4), the block
  chain `J` has `B1 ⊔ J` interior-free **iff** `J = chain2`. Since a block
  chain of size 2 is `chain2` only when it is two singleton blocks, this is
  exactly `P = I ⊕ B1 ⊕ B1`, and then `Q = I ⊕ B3`, tight by Theorem A (E2).
  For every other nonempty `J`, `Q` has an interior pair.

**Case B: `I` cuts through a block.** The cut block is `B3` (a `B1` has only
the two complete-block ideals). Write
`P = X ⊕ B3 ⊕ R` with `X`, `R` block chains (possibly empty) and
`I = X ⊕ I_0`, where `I_0` is a proper nonempty non-complete ideal of `B3`:
`I_0 ∈ {{r}, {p}, {p,r}, {p,q}}`. Then `Q = X ⊕ S` where `S` consists of the
four elements `{p<q, r, z}` with `z` above `I_0`, together with the block chain
`R` placed above all of `B3` and incomparable to `z`. Series transparency
reduces tightness of `Q` to tightness of `S`; we show `S` always has an
interior pair.

**Counting lemma.** In `S`, let `m = |R|`. A linear extension of `S` is a
linear extension `L_0` of the 4-element poset `S_0 = B3 + z` (above `I_0`),
together with a linear extension of `R` inserted after all of `B3`; `z` is
incomparable to `R`. If `z` is **not last** in `L_0`, then `z` precedes some
element of `B3`, hence precedes all of `R`: exactly one placement relative to
the fixed `R`-extension. If `z` **is last** in `L_0`, it may be placed in any of
the `m+1` gaps around the `R`-sequence. Hence each `L_0` carries weight
`w(L_0) = 1` or `m+1`. Enumerating the ≤ 8 extensions of `S_0` (exact integer
counts `A = |E(S_0)|`, `a = #{z last}`, `B = #{x<y}`, `b = #{x<y and z last}`)
gives:

| `I_0` | interior pair | Pr formula | `(A,a,B,b)` | range over `m ≥ 0` |
|-------|---------------|------------|-------------|--------------------|
| `{r}` | `(r,p)` | `(m+3)/(3m+6)` | (6,3,3,1) | `(1/3, 1/2]` |
| `{p}` | `(q,r)` | `(m+3)/(3m+8)` | (8,3,3,1) | `(1/3, 1/2]` |
| `{p,r}` | `(p,r)` | `(2m+3)/(3m+5)` | (5,3,3,2) | `(1/2, 2/3)` |
| `{p,q}` | `(q,r)` | `(m+2)/(3m+4)` | (4,3,2,1) | `(1/3, 1/2]` |

Each probability is strictly inside `(1/3, 2/3)` for every `m ≥ 0`
(`count_lemma.py`), so `S` has an interior pair and `Q` is not tight. ∎

The four formulas were also checked by direct DP for all block chains `R` of
size 0..5: they depend only on `m`, not on the composition of `R`
(`cut_inside.py`).

### Exhaustive check of Theorem E

All block chains `P` of size 2..11, all ideals `I` (`ext_enum_all.py`;
`ext_enum.json`):

| n (size of P) | maximal extensions | tight | explained by E1/E2 | unexplained |
|---|---|---|---|---|
| 2 | 3 | 1 | 1 | 0 |
| 3 | 10 | 2 | 2 | 0 |
| 4 | 19 | 3 | 3 | 0 |
| 5 | 30 | 5 | 5 | 0 |
| 6 | 54 | 8 | 8 | 0 |
| 7 | 94 | 12 | 12 | 0 |
| 8 | 153 | 18 | 18 | 0 |
| 9 | 250 | 27 | 27 | 0 |
| 10 | 408 | 40 | 40 | 0 |
| 11 | 654 | 59 | 59 | 0 |

The tight column reproduces `t(n+1)` exactly. **The tight family is fragile:**
of 408 maximal extensions of block chains at size 10 only 40 are tight; of 654
at size 11 only 59 are.

**Corollary (bijection and recurrence).** Every tight `Q` at `n+1` has a top
block `B1` or `B3`. Mapping `Q` to `Q` minus its top block gives a bijection

    tight(n+1)  ≅  tight(n)  ⊔  BC(n−2),
    Q = P ⊕ B1  ↦  P (tight),      Q = I ⊕ B3  ↦  I (block chain).

Hence `t(n+1) = t(n) + c(n−2) = t(n) + t(n−2) + 1`, with `c(m) = c(m−1) +
c(m−3)` the composition count. This is the supergolden recurrence obtained by
a structural bijection, not by generating functions. (The one-element
canonical deletion is the composite of this bijection with the split
`B3 → B1 ⊕ B1`; it is a surjection onto `tight(n) ⊔ {chain_n}` with fibres 1
or 2, as measured in §2.)

---

## 4. Induction consequence — (D) is equivalent to the forward direction

Let **(D_n)** be: every tight poset `Q` on `n+1` elements has a maximal element
`z` with `Q − z` tight or a chain.

**Theorem F.** Assume Theorem E and Lemma 4.4. Then for every `n`:
`(D_n)` holds **iff** every tight poset on `n+1` elements is a block chain
(`BC≥1`).

*Proof.*

*(⟸)* If `Q` is a tight block chain, Theorem D2 supplies the maximal `z`.

*(⟹)* Induct on `n`. Let `Q` be tight on `n+1` and let `z` be the maximal
element given by `(D_n)`, `P = Q − z`.

* If `z` is above all of `P` (`I = P`): `Q = P ⊕ B1`. By series transparency
  `P` is tight (an interior pair of `P` would be interior in `Q`, and `Q` has
  a fair pair only from `P`), so by induction `P = BC≥1`, and `Q = P ⊕ B1` is
  a block chain.
* Otherwise Theorem E applies to the block chain `P` (induction gives `P = BC`
  if `P` is tight, and a chain is a block chain). E1 is the previous case;
  E2 gives `Q = I ⊕ B3`, a block chain.

The base `n = 2` is immediate (`B3` from `chain2`). ∎

**Where the SP case enters (the antichain decomposition, precisely).** In the
induction, the only non-series step is Case A of Theorem E with `J ≠ ∅`:
the split

    Q = I ⊕ (B1 ⊔ J),      I = ↓z,   J = {x : x incomparable to z},

is an ordinal sum of `I` with the **parallel composition** of the one-element
antichain `{z}` and the filter `J`. Tightness of `Q` is inherited by the
factor `B1 ⊔ J`, and point-parallel rigidity (Lemma 4.4) forces `J = chain2`.
Thus the forward classification reduces to the SP/parallel case for a single
point against a block chain — not to the mixed two-block-chain case
(desk1's GAP-X), which is never needed. Case B of Theorem E (the cut through a
`B3` block) is settled locally by the four-row counting lemma, with no SP
input. This is the precise sense in which "deletion structure + antichain
decomposition reduces the forward classification to the SP case": the split is
taken at the singleton antichain `{z}` (which is the whole maximal antichain
when `|Max(Q)| = 1`), and the hard configuration is the parallel factor
`{z} ⊔ J` over the common ideal `I`; the SP rigidity lemma is exactly what
kills every `J ≠ chain2`.

**Where the remaining hardness sits.** If `|Max(Q)| = 1`, `(D_n)` is automatic:
the unique maximal `z` is above everything, so `Q = (Q−z) ⊕ B1`, and `Q` tight
implies `Q−z` tight by series transparency. So the *entire* open content of
`(D_n)` — and hence of T1(⟹) by Theorem F — is the case `|Max(Q)| ≥ 2`. In
that case `Max(Q)` is an antichain of size ≥ 2, and one must exhibit one of its
elements whose deletion is tight or a chain. This is the sharp form of the
dossier's route (a): induction on the maximal-antichain decomposition.

**Consequence.** The forward direction is no longer "prove the classification
by global probability estimates"; it is "prove a peeling statement at
posets with at least two maximal elements". The block-chain case of that
statement is Theorem D2, proved; the census verifies it for every tight poset
through n = 12.

---

## 5. Census verification

### 5.1 Tool

`desk3_core.c` was copied and extended with a dump in `tight` mode: for every
tight child it writes `(parent_index:int64, parent_masks:k×u16,
child_masks:(k+1)×u16)`. Two builds were made from the copy, one with the
default seed (`HSEED=0x5EA7D3C0FFEE`, "s1") and one with
`HSEED=0x1122334455` ("s2"). Both were counter-checked against the shipped
binaries on 2,000 parents: the counters (raw/orbits/accepted/h1cmp) match
**exactly** for each seed, so the dump build reproduces the original engines.

### 5.2 Tight lists

| n | parent file | parents | accepted | A000112(n) | tight | distinct forms | = block models |
|---|-------------|---------|----------|------------|-------|----------------|----------------|
| 9 | `desk3-level8-canon.bin` | 16,999 | 183,231 | 183,231 | 18 | 18 | yes |
| 10 | `desk3-level9-reps.bin` | 183,231 | 2,567,284 | 2,567,284 | 27 | 27 | yes |
| 11 | `desk3-level10-reps.bin` | 2,567,284 | 46,749,427 | 46,749,427 | 40 | 40 | yes |
| 12 | eligible subset (see §6) | 6,402 | 83,374 (s1, subset) | — | 59 | 59 | yes |

For n ≤ 11 the accepted counts are the OEIS gate, and the parent instruction's
3-seed completeness result makes the lists seed-robust. For n = 12 the
A000112 gate is the s1 full-census run (sum 1,104,891,746); the seed-swap
check failed on **accepted counts** in slice 5:

* s1 (`desk3_core.exe`, OEIS-gated run): accepted 168,131,951;
* s2 (`desk3_core_s2.exe`): accepted 168,488,063, i.e. +356,112 (+0.212 %).

The tight counts are 59 on both, and the **canonical form sets are identical**:

| seed | tight records | distinct forms | equal to block-model set |
|------|---------------|----------------|--------------------------|
| s1 | 59 | 59 | yes |
| s2 | 59 | 59 | yes |

`s1 == s2` as sets of canonical forms. The 40 forms obtainable from the last
2,000,000 rows alone are a subset of the 59 (`d12_verify.json`), so the union
with the earlier part of slice 5 is the full set. This is the disclosure the
parent asked for: **the form set is seed-stable even though the slice-5
accepted count is not.** The A000112(12) gate is the s1 full run; no such gate
is claimed for s2 (its slice-5 accepted count is the one that differs), and
the seed check is exactly the equality of the 59 canonical forms.

### 5.3 The inserted element and the census parent

For each tight child the core records the parent and the new element `z`
(index k). `roles.py` classifies `z` in a block chain by its incomparable set:
`B1` (nothing incomparable), `free` (two incomparable elements, which are
comparable to each other), `p` (one incomparable element, `z` below its chain
partner), `q` (one incomparable, `z` above its chain partner). The classifier
was validated on all block chains of size ≤ 10 (692 elements, 0 errors).

| n | `B1` | `free` | `p` | `q` | parent BC | parent not BC | parent relations |
|---|------|--------|-----|-----|-----------|---------------|------------------|
| 10 | 7 | 10 | 7 | 3 | 17 | 10 | 32–35 of 36 |
| 11 | 11 | 11 | 10 | 8 | 22 | 18 | 40–44 of 45 |
| 12 | 10 | 15 | 12 | 22 | 25 | 34 | 49–55 of 55 |

In every row: parent is a block chain ⇔ `z` is `B1` or `free`; parent is not a
block chain ⇔ `z` is `p` or `q`. This is exactly Theorem D1 read backwards.
The canonical construction key often chooses `p` or `q` (34 of 59 at n = 12),
so "the parent is tight or a chain" is **false** for the census parent; the
true structural statement is "the parent is a one-element deletion of a block
chain" (the set `Del(BC)` of §6).  On seed s2 the same 59 forms are emitted
from parents at indices 43,996,526 … 46,749,425 with 48–54 relations and roles
`{q:22, B1:14, free:17, p:6}` (`d12_seed_faces.json`); the parent set changes
with the key, the form set does not.

### 5.4 Face invariants of the census forms

For all census forms at n = 9, 10, 11 (`census_faces.py`):

* `e(Q) = 3^k` with `k` = number of `B3` blocks, `e ∈ {3, 9, 27}`;
* exactly `2k` fair pairs, all at exactly `1/3` or `2/3`, none interior;
* width 2 for every form.

Distribution of `k`:

| n | k=1 | k=2 | k=3 | k=4 |
|---|-----|-----|-----|-----|
| 9 | 7 | 10 | 1 | — |
| 10 | 8 | 15 | 4 | — |
| 11 | 9 | 21 | 10 | — |
| 12 (block models) | 10 | 28 | 20 | 1 |

---

## 6. The tail-slice datum is structural

The harvest datum was: all 59 tight posets at n = 12 came from the
lexicographically last slice (parents 38,957,855–46,749,426 of the sorted
level-11 file); slices 0–4 contributed zero. This is not an accident of the
sort order. Here is the exact reason.

**Step 1 (parent relation bound).** If `Q` is a tight block chain at size 12
with `k` `B3` blocks and `z ∈ Q`, then `P = Q − z` has at least `48` of the
`55 = C(11,2)` relations. Case check: `z` a `B1` point → `55 − 2k`; `z` free →
`57 − 2k`; `z = p` or `q` → `56 − 2k`; and `k ≤ 4`. Minimum over all `Q`, `z`:
`56 − 8 = 48` (achieved by deleting `p`/`q` from `(3,3,3,3)`). Computed over
all 59 block models and all 12 elements each: **min 48 of 55**
(n = 10: min 30 of 36; n = 11: min 39 of 45).

**Step 2 (the parent set is exactly `Del(BC12)`).** Define `Del(BC12)` as the
set of isomorphism classes of `Q − z` over all 59 block chains `Q` at size 12
and all `z ∈ Q`. Since every tight `Q` at 12 is one of the 59 block chains,
**every census parent of a tight child lies in `Del(BC12)`** — for any seed
and any canonical-key rule. Computed: 708 deletion pairs, **171 distinct
forms** (`del_bc.py`). Of these 171, 41 are block chains at 11 (40 tight + the
chain) and 130 are not.

**Step 3 (all of `Del` is in the last 5.89 % of the file).** The 171 forms were
located in the sorted level-11 file (`eligible11-rel48.bin` + canonical
matching):

* indices **43,996,526 … 46,749,426**;
* span 2,752,901 rows = **5.89 %** of the 46,749,427-row file;
* slice 5 starts at row 38,957,855, so **all 171 lie inside slice 5**;
* the measured s1 construction parents of the 59 tight children lie at indices
  **43,996,548 … 46,749,426** (relations 49–55), all inside that span.

Therefore a tight child at n = 12 cannot be generated from any parent outside
slice 5, regardless of hash seed or of which element the canonical key
chooses. Slices 0–4 contribute zero structurally.

Two corollaries worth recording:

* The last-2,000,000-rows-only run found only 40 of the 59 because
  `Del(BC12)` starts 752,901 rows before that boundary (43,996,526 vs
  44,749,427). The missing 19 are generated from the earlier part of `Del`.
* The a-priori relation bound alone is not quite enough: 6,402 level-11 posets
  have ≥ 48 relations, and 447 of them lie outside slice 5. They are
  relation-dense but not in `Del(BC12)`. The sharp statement uses `Del`, i.e.
  the deletion structure itself.

**Yields.** 59 tight / 46,749,427 parents = `1.26e-6`; 59 / 6,402
relation-eligible = `9.22e-3`; 59 / 171 `Del` forms = `0.345`. The deletion
closure is tiny: the entire parent universe of the tight family at 12 is 171
posets.

Deletion-closure sizes (`del_closure.json`):

| n | deletion pairs | distinct `Del` | in BC(n−1) | in tight(n−1) | non-BC |
|---|----------------|----------------|------------|----------------|--------|
| 3 | 3 | 2 | 1 | 0 | 1 |
| 4 | 8 | 4 | 2 | 1 | 2 |
| 5 | 15 | 6 | 3 | 2 | 3 |
| 6 | 30 | 10 | 4 | 3 | 6 |
| 7 | 56 | 17 | 6 | 5 | 11 |
| 8 | 96 | 27 | 9 | 8 | 18 |
| 9 | 162 | 43 | 13 | 12 | 30 |
| 10 | 270 | 69 | 19 | 18 | 50 |
| 11 | 440 | 109 | 28 | 27 | 81 |
| 12 | 708 | 171 | 41 | 40 | 130 |

---

## 7. Density faces

`t(n) = c(n) − 1`, `c(n) = c(n−1) + c(n−3)`. Densities are exact fractions
computed in `density_faces.py`:

| n | tight `t(n)` | block chains `c(n)` | all posets A000112(n) | density `t/A` | `t/c` | growth `t(n)/t(n−1)` |
|---|--------------|---------------------|-----------------------|---------------|-------|----------------------|
| 3 | 1 | 2 | 5 | 2.000e-1 | 0.5000 | — |
| 4 | 2 | 3 | 16 | 1.250e-1 | 0.6667 | 2.0000 |
| 5 | 3 | 4 | 63 | 4.762e-2 | 0.7500 | 1.5000 |
| 6 | 5 | 6 | 318 | 1.572e-2 | 0.8333 | 1.6667 |
| 7 | 8 | 9 | 2,045 | 3.912e-3 | 0.8889 | 1.6000 |
| 8 | 12 | 13 | 16,999 | 7.059e-4 | 0.9231 | 1.5000 |
| 9 | 18 | 19 | 183,231 | 9.824e-5 | 0.9474 | 1.5000 |
| 10 | 27 | 28 | 2,567,284 | 1.052e-5 | 0.9643 | 1.5000 |
| 11 | 40 | 41 | 46,749,427 | 8.556e-7 | 0.9756 | 1.4815 |
| 12 | 59 | 60 | 1,104,891,746 | 5.340e-8 | 0.9833 | 1.4750 |

The tight density is `t(n)/A000112(n) = 5.34e-8` at n = 12. The growth ratio
approaches the supergolden root `1.4655712318767682` from above: excess
`0.00943` at n = 12, `0.01591` at n = 11, `0.03443` at n = 9, 10. The ratio
`t/c` approaches 1: almost every block chain is tight, the exceptions being
exactly the all-`B1` compositions (the chains), one per n.

At n = 12 the census faces are: 59 tight in 1,104,891,746 posets; 59 in
46,749,427 parents; 59 in 6,402 relation-eligible parents; 59 in 171
deletion-closure parents.

---

## 8. Open content and next attacks

1. **Prove (D_n) for `|Max(Q)| ≥ 2`.** By Theorem F this is exactly the
   forward direction (T1(⟹)), hence the equality case of 1/3–2/3. The
   `|Max(Q)| = 1` case is automatic. The block-chain case is Theorem D2.
   The census verifies the statement for every tight poset of size ≤ 12, in
   particular at the first interesting multiple-maximal configurations.
2. **Minimal-counterexample shape.** If `Q` is a minimal counterexample to
   (D), then `|Max(Q)| ≥ 2` and for every maximal `z`, `Q − z` is neither tight
   nor a chain. The maximal antichain `Max(Q)` is then the natural object: the
   pair probabilities between maximal elements and the ideals below them are
   the only free data.
3. **Do not re-derive GAP-X.** The induction of Theorem F uses only the
   point-parallel rigidity (Lemma 4.4), which is proved. The mixed
   block-chain/block-chain parallel case is not on the critical path.
4. **The peeling tree.** Theorem D2 makes the tight family a rooted forest
   under canonical deletion (roots = chains). The bijection of §3 is the
   grammar of that forest. A proof of (D) would show every tight poset lies in
   this forest; the census says the forest contains all of them through 12.

---

## 9. Code appendix (all in `data/theattempt-1204b/`)

| file | role |
|------|------|
| `delib.py` | block chains, bitset tight test, ideals, maximal deletions, faces |
| `desk3_core_d.c`, `desk3_core_d.exe` | `desk3_core.c` + tight dump (seed s1) |
| `desk3_core_d_s2.exe`, `desk3_core_d_s3.exe` | same, seeds 0x1122334455 / 0xABCDEF01 |
| `ext_enum_all.py` → `ext_enum.json` | exhaustive Theorem E check, n = 2..11 |
| `count_lemma.py`, `cut_inside.py` | four-case counting lemma and formulas |
| `block_del_check.py` → `block_del_check.json` | Theorem D on all block models |
| `parse_dump.py`, `analyze_census.py` → `analyze_census.json` | census tight lists, deletion and parent faces |
| `census_elem_del.py` → `census_elem_del.json` | full element-deletion rule on census lists |
| `roles.py` | role of the inserted element (`B1`/`free`/`p`/`q`) |
| `scan_rel.py` → `scan_rel.json`, `eligible11-rel48.bin` | relation-density scan of the level-11 file |
| `del_bc.py` → `del_bc.json` | `Del(BC12)`: 171 forms and their file positions |
| `d12_verify.py` → `d12_verify.json` | s1/s2 form-set equality, n = 12 deletions |
| `density_faces.py` → `density_faces.json` | density table and yields |

Reproduce the main runs:

```
./desk3_core_d.exe desk3-level8-canon.bin   8 0 16999    tight tight-n9.bin
./desk3_core_d.exe desk3-level9-reps.bin    9 0 183231   tight tight-n10.bin
./desk3_core_d.exe desk3-level10-reps.bin  10 0 2567284  tight tight-n11.bin
python scan_rel.py                 # -> eligible11-rel48.bin (6402 rows, rel>=48)
./desk3_core_d.exe    eligible11-rel48.bin 11 0 6402 tight d12-s1-elig.bin
./desk3_core_d_s2.exe eligible11-rel48.bin 11 0 6402 tight d12-s2-elig.bin
python del_bc.py && python d12_verify.py
```

The n = 12 eligible run is complete because every tight child's parent is in
`Del(BC12)` (Theorem D1), and `Del(BC12)` is a subset of the 6,402
relation-eligible parents; the s1 full-slice count is 59 and the eligible run
also emits 59 distinct forms, so no form is lost. Both seeds emit the same 59
forms.
