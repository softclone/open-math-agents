# deskL — K-2PT: the two-maximal slice of GAP-PEEL, closed down to two walls

**Shop:** `C:/Users/user/shop4` · **desk:** `data/theattempt-1204e/` · **date:** 2026-12-04
**Builds on:** deskK (`theattempt-1204d/deskK-peel.md`: K-MIN, K-SLOT, K-2PT, K-REW),
deskJ (`theattempt-1204c/deskJ-induction.md`: J-IND, J1, J3, z*),
deskF (`theattempt-1204b/deskF-forward-attack.md`: F1 total order, monotonicity, F-AP),
deskH (`theattempt-1204b/deskH-deletion-structure.md`), deskI
(`theattempt-1204c/deskI-STEP-close.md`: Thm SP, Theorem X).
**Law:** GP841 — every number in this file is produced by code in this directory
(`deskL_*.py` → `deskL_*.json`). Light Python only, exhaustive rigs up to n=9, no
C-core runs. Writes confined to `theattempt-1204e/`.

---

## 0. Status in one box

**K-2PT is not proved here.** But the slice is now *two* named statements instead of
the single opaque heredity claim of deskK, and one of its two branches is **closed
unconditionally**.

What is new and proved below:

1. **Theorem L-SLOT (exact two-slot theorem, §2).** For *any* poset with exactly two
   maximal elements `a,b`, the value `p(a,b)` is an explicit finite sum over the
   linear extensions of `R = Q−{a,b}` (formula L-SLOT.1). deskK's K-SLOT
   (`I_b ⊆ I_a ⇒ p(a,b) ≤ 1/2`) is its **nested corollary**, now with an exact
   equality case; deskK's proof of it ("the slots with `b` before `a` are dominated")
   was an assertion, not a derivation, and the equality clause was not derived.
2. **Theorem L-ONE (exact one-slot theorem, §3)** and its "room form" (§3.2), which
   turns every `p(a,y)` into a count of *rooms above* a down-set.
3. **Theorem L-2+2 (per-LE inequality, §4)** — a pointwise (hence expectation-level)
   inequality for the 2+2 configuration, with the strictness analysis. It is the
   correct local tool for the |Max|=2 slice, where the cyclic-sum engine of desk2/F1
   is *vacuous* (a 2+2 contains no incomparable triple). It also **kills the naive
   2+2 lemma** (§4.3: 47 census counterexamples).
4. **Theorem L-STRUCT (§5)** — the correct replacement for deskK's K-2PT-STRUCT:
   `I_a ∪ I_b = R`, every `A×B` pair is incomparable, `B ≠ ∅`,
   `A = ∅ ⇒ I_b = R`, and `U = R∖I_a ≠ ∅`. **deskK's K-2PT-STRUCT(1) (“`I_b = R`”) is
   not proved there**: its argument ("otherwise `r` would be maximal") is false, and
   the statement is exactly the open condition K-2PT-A.
5. **Theorem L-U0 / L-U1 (§6, §7)** — the `|U| ≤ 1` branch is **closed**:
   * `U = ∅` forces `p(a,b) ≤ 1/2` (so it cannot occur);
   * the series sub-case of `|U| ≥ 2` (every element of `U` above all of `I_a`) also
     forces an interior pair (Lemma L-U2-SERIES, §7.3);
   * `|U| = 1`, `U = {y}`, gives the **exact law**
     `p(a,b) = (1+q)/(2+q)`, `q = Pr[y last in a uniform LE of R] = e(R−y)/e(R)`.
     Hence `p(a,b) ≥ 2/3 ⟺ q = 1 ⟺ y is the greatest element of R`; and then
     `Q = I_a ⊕ B3`, `R = I_a ⊕ B1` is interior-free. This is K-2PT in that branch.
6. **Theorem L-RED (§8)** — the reduction: `K-2PT-A ∧ K-2PT-U2 ⇒ K-2PT ⇒` the
   |Max|=2 case of GAP-PEEL, where
   > **K-2PT-A**  `p(a,b) ≥ 2/3 ⇒ I_a ⊆ I_b` (i.e. `A := I_a∖I_b = ∅`);
   > **K-2PT-U2** `A = ∅` and `|U| ≥ 2 ⇒ Q has an interior pair`.
   Everything else in the slice is proved.
7. **Exhaustive verification, two independent ways, n ≤ 9** (§11): the direct
   census of all **68,120** |Max|=2 posets (18 interior-free, all with the
   `X ⊕ B3` structure, `p(a,b) = 2/3`, `Q−a` good and `Q−b` bad 18/18), and the
   constructive scan of all **1,444,605** triples `(R, I_a, I_b)` with `|R| ≤ 7`
   (= every |Max|=2 poset with at most 9 elements, exactly once per orientation),
   in which the interior-free cases are **exactly** the `X ⊕ B3` forms (36 = 2·18).

What is *not* new: the overall status. K-2PT and GAP-PEEL remain open; the n≤12
census of prior desks (≈1.1e9 posets, zero interior-free non-block-chains) is cited,
not re-run. K-2PT-U2 is the exact place where the width≥3, N-containing regime of
K-MIN enters this slice — see §9.

**Second pass (§13, added after the first version of this paper).** A later session
found that the maximal-element bookkeeping of the slice is exact and trivial, and it
changes the shape of the residual:

* **L-LEDGER (§13.1):** for *any* poset with `|Max(Q)| = 2 = {a,b}`,
  `P(a last) = 1 − p(a,b)` and `P(b last) = p(a,b)` **exactly**. So `λ_a + λ_b = 1`,
  and for interior-free `Q` (`a ≺ b`) the ledger reads `λ_a ≤ 1/3 ≤ λ_b`. This
  identifies deskK's empirical creation parameter `λ = 2/3` as nothing but
  `λ_b = p(a,b)`, and `z* = a` as the unique maximal element with `λ ≤ 1/3`.
* **K-CREATE-LOW (§13.2)** — a *single* named residual: no pair is created by
  deleting a maximal element `z` with `P(z last) ≤ 1/3`. By L-LEDGER this implies
  the brief's K-2PT (`Q−a` interior-free) **with no structural hypothesis at all**,
  so it also covers the `A = I_a∖I_b ≠ ∅` regime that forced §8's `K-2PT-A`
  (Theorem L-RED2). It is one interior pair wide: **11,684** low-`λ` created pairs
  over **5,272** census posets at `n ≤ 8`, every one of them in a `Q` that already
  has an interior pair.
* **L-U2-BC (§13.3):** `K-2PT-U2` is **proved** whenever `R` is a block chain, by
  deskJ's J3 extension grammar (E1 impossible, E2 forces `|U| = 1`). Since in a
  minimal counterexample `R` interior-free would force `R` a block chain, the U2 wall
  is exactly the creation event at `a`.


---

## 1. Setup, notation, standing facts

**Representation.** `down` is a tuple of `n` ints, `down[x]` = bitmask of elements
strictly below `x` (the deskJ/desk1 disk format). `p(x,y) = Pr[x before y]` over a
uniform random linear extension (exact `Fraction`, ideal-lattice DP). A pair is
**interior** if `x∥y` and `1/3 < p(x,y) < 2/3`; **interior-free** = no interior pair.

**The slice.** `Q` is a finite poset with `Max(Q) = {a,b}`, `a∥b`;
`R = Q−{a,b}`; `I_a = ↓a∩R`, `I_b = ↓b∩R` (down-sets of `R`);
`A = I_a∖I_b`, `B = I_b∖I_a`, `C = I_a∩I_b`, `U = R∖I_a`.
For interior-free `Q`, F1 (deskF, proved) makes `≺` a total order; `a` denotes the
**≺-least maximal** element and `b` the ≺-greatest, so `p(a,b) ≥ 2/3` and
`p(b,a) ≤ 1/3`. `z* = a` is deskJ's canonical peel. Note `Q−a = R⊕B1` **iff**
`I_b = R` (i.e. iff `A = ∅`); that equivalence is itself one of the things at stake
below.

**Standing facts reused (proved elsewhere, read-only).**
- **F1** (deskF): interior-free `⇒` the relation `x ≺ y ⟺ x<y or (x∥y and
  p(x,y)≥2/3)` is a total order extending `<`.
- **Monotonicity** (deskF §1): `x ≤ x' ⇒ p(x,y) ≥ p(x',y)` and `p(y,x) ≤ p(y,x')`.
- **J1** (deskJ): interior-free `Q`, `z` maximal, `Q−z` a chain ⇒ `Q` is a chain or
  `chain_{n−2} ⊕ B3`.
- **Cyclic sum** (desk2, used by F1): for pairwise incomparable `x,y,z`,
  `1 < p(x,y)+p(y,z)+p(z,x) < 2`.
- **Census ground truth**: no interior-free poset at `n ≤ 12` other than block
  chains (prior desks). Independent recount in this desk: **68,120** |Max|=2 posets
  at `n ≤ 9` (1, 2, 7, 27, 134, 814, 6258, 60877 at n=2..9).

**The gap bijection (used three times below).** Let `z` be maximal in `Q`,
`P = Q−z`, `m = |P|`, `I = ↓z∩P`. Every `τ ∈ LE(P)` and every *gap*
`g ∈ {k+1, …, m}` (where `k` is the 0-indexed position in `τ` of the last element
of `I`, `k = −1` if `I = ∅`; `g` = the number of `P`-elements placed before `z`)
gives exactly one linear extension of `Q`, and every linear extension of `Q` arises
exactly once:

  `LE(Q) ↔ {(τ, g) : τ ∈ LE(P), g ∈ {k_I(τ)+1, …, m}}`,  so  `e(Q) = Σ_τ (m − k_I(τ))`.

Two maximal elements are handled by inserting both into `τ ∈ LE(R)`; the pair
`(g_a, g_b)` of gaps determines the relative order of `a,b` (`g_a < g_b` ⇒ `a`
before `b`; `g_a = g_b` ⇒ two orders).

---

## 2. Theorem L-SLOT — the exact two-slot theorem

> **Theorem L-SLOT.** *Let `Q` be any poset with exactly two maximal elements
> `a, b`, `R = Q−{a,b}`, `m = |R|`. For `τ ∈ LE(R)` and a down-set `I ⊆ R` put*
> `k_I(τ)` = *0-indexed position in `τ` of the last element of `I` (−1 if `I=∅`)*,
> `S_I(τ) = {k_I(τ)+1, …, m}`, `A(τ) = |S_{I_a}(τ)| = m − k_{I_a}(τ)`,
> `B(τ) = |S_{I_b}(τ)| = m − k_{I_b}(τ)`. *Then*

> **(L-SLOT.1)**  `p(a,b) = Σ_τ N(τ) / Σ_τ W(τ)`,  `W = A·B + |S_a∩S_b|`,
> `N = #{ (g_a,g_b) ∈ S_a×S_b : g_a < g_b } + |S_a∩S_b|`.

*Proof.* Insert `a` and `b` into `τ`. A placement is valid iff every element of
`I_a` precedes `a` and every element of `I_b` precedes `b`, i.e. `g_a ∈ S_a` and
`g_b ∈ S_b`. If `g_a ≠ g_b` the relative order of `a,b` is forced; if `g_a = g_b`
both orders occur. Hence the number of linear extensions is `W(τ)`, and the number
with `a` before `b` is `N(τ)`. Summing over `τ`. ∎

**Corollary 1 (nested case — this is deskK's K-SLOT, exact).** If `I_b ⊆ I_a` then
`k_{I_b} ≤ k_{I_a}` pointwise, so `S_b ⊇ S_a`, `B ≥ A`, and for every `τ`

  `N/W = (A+1) / (2(B+1)) ≤ 1/2`,  with equality iff `A = B`;

hence `p(a,b) ≤ 1/2`, and `p(a,b) = 1/2` **iff** `S_a = S_b` for every `τ`
**iff** `I_a = I_b`.

*Proof of the per-τ value.* With `S_a ⊆ S_b`, `#{g_a<g_b} = Σ_{g∈S_a}(m−g) =
A(A−1)/2` and `|S_a∩S_b| = A`, so `N = A(A+1)/2`, `W = A(B+1)`. The equality
statement: `A=B` for all `τ` forces `max I_a = max I_b` in every `τ`; if
`I_a ≠ I_b` pick `u` maximal in `I_a∖I_b` and an extension of `R` with `u` last
in `I_a` — then `max I_b ≠ u`. ∎

**Corollary 2 (reverse nesting).** If `I_a ⊆ I_b` (so `A ≥ B`) then for every `τ`

  `N/W = (A − B/2 + 1/2) / (A+1) ≥ 1/2`,  with equality iff `A = B`.

**Corollary 3 (`U = ∅` is impossible).** If `I_a = R` then `A(τ) = 1` for every
`τ`, so `N = 1`, `W = B+1` and `p(a,b) = Σ_τ 1/(B+1) / e(R) ≤ 1/2 < 2/3`,
contradicting F1 (`p(a,b) ≥ 2/3`). Hence **`U = R∖I_a ≠ ∅`** in every interior-free
|Max|=2 poset.

**Verification (GP841).**
- **L-SLOT.1 exact:** every |Max|=2 poset with `n ≤ 7`, both orientations — **985**
  checks, **0** mismatches (rig `deskL_verify.V1`; exact `Fraction` equality between
  the formula and the ideal-DP value).
- **Corollary 1 on the full n≤9 census:** **45,601** nested orientations, **0**
  violations of `p(a,b) ≤ 1/2`; **4,902** orientations with `p(a,b) = 1/2`, of which
  **0** have `I_a ≠ I_b` (rig `deskL_faces2.F7`).
- **Corollary 3:** 2,451 posets at n≤9 with `U = ∅`; the maximum of `p(a,b)` over
  them is exactly **1/2**; **0** are interior-free (`deskL_faces.F2`).

---

## 3. Theorem L-ONE — the exact one-slot theorem

> **Theorem L-ONE.** *Let `z` be maximal in `Q`, `P = Q−z`, `m = |P|`,
> `I = ↓z∩P`. For `y ∈ P` with position `j_y(τ)` in `τ ∈ LE(P)`:*

> **(L-ONE.1)**  `p(z,y) = Σ_τ max(0, j_y(τ) − k_I(τ)) / Σ_τ (m − k_I(τ))`.

*Proof.* By the gap bijection, `z` precedes `y` in the extension `(τ,g)` iff
`g ≤ j_y`; there are `max(0, j_y − k_I)` such gaps. ∎

**3.2 The room form.** Write `r_z(τ) = m−1−j_z(τ)` for the number of `P`-elements
*after* `z`, and `ρ(τ) = r_{I}(τ) := m−1−k_I(τ)` ("room above `max I`"). Then
`j_y − k_I = ρ − r_y`, so

  **(L-ONE.2)**  `p(z,y) = Σ_τ max(0, ρ(τ) − r_y(τ)) / Σ_τ (m − k_I(τ))`.

In words: `p(a,y)` counts the extensions in which `a`'s insertion room *exceeds*
`y`'s room, i.e. in which some element of `I_a` sits above `y`.

**Verification.** **5,925** exact checks (all posets `n ≤ 7`, all maximal `z`, all
`y`), **0** mismatches (`deskL_verify.V2`).

---

## 4. Theorem L-2+2 — the per-LE inequality (and the death of the naive 2+2 lemma)

> **Theorem L-2+2.** *Let `α < a` and `β < b` in any poset. Then pointwise on
> linear extensions,*
> **(L-2+2.1)** `1(α<β) + 1(a<β) ≤ 1(a<b) + 1(α<b)`,
> *and hence, in expectations,*
> **(L-2+2.2)** `p(α,β) + p(a,β) ≤ p(a,b) + p(α,b)` and (adding the instance with
> the two chains exchanged) `p(α,β) ≤ p(a,b)`.

*Proof.* Per extension: if `a<β` then `α<a<β<b` gives `a<b` and `α<b` (LHS 2 ⇒
RHS 2). If `α<β` but not `a<β` then `α<β<b` gives `α<b` (LHS 1 ⇒ RHS ≥ 1). If
neither, LHS 0. Exchanging the roles of `(α,a)` and `(β,b)` gives the second
instance; summing the two instances gives `2p(α,β) ≤ 2p(a,b)`. ∎

**4.3 The naive 2+2 lemma is false.** One is tempted to conclude "an induced 2+2 with
both tops maximal forces an interior pair among its four cross pairs". That is
**false**: on the full census n≤7 there are **640** such configurations of which
**47** have all four cross pairs extreme (`deskL_probe.P3`, witnesses e.g.
`n=6, down=[0,37,1,0,8,0]`, `p(α,β)=4/15, p(α,b)=2/3, p(a,β)=1/15, p(a,b)=1/3`).
The failure of the naive lemma is exactly why the |Max|=2 slice is hard: the local
2+2 shape is *not* self-contradictory, so the proof must use the global hypothesis
(interior-freeness of **all** pairs), not a four-element subposet.

**4.4 What L-2+2 does give, and why it is not enough.** In the 2+2 coming from
`α ∈ A`, `β ∈ B` (L-STRUCT below), all four pairs of (L-2+2.2) are incomparable and
extreme, and `p(a,b) ≥ 2/3`. Parametrising by the six orders of `{α,a,β,b}`
(`t₁=αaβb, t₂=αβab, t₃=αβba, t₄=βαab, t₅=βαba, t₆=βbαa`) one has
`p(α,β)=t₁+t₂+t₃`, `p(a,β)=t₁`, `p(a,b)=t₁+t₂+t₄`, `p(α,b)=1−t₆`. The extremality
of the first, second and fourth pairs and `p(a,b) ≥ 2/3` are *simultaneously
satisfiable*: e.g. `t₁ = 2/3`, `t₂=t₃=t₄=0`, `t₅+t₆ = 1/3` gives
`p(α,β)=p(a,β)=p(a,b)=2/3` and `p(α,b)=1−t₆ ≥ 2/3`. So L-2+2 **cannot** close the
`A ≠ ∅` branch; the census confirms the gap (6 posets at n≤9 with `A≠∅` and
`p(a,b)=2/3`, §8). This is recorded as an honest limit.

**Verification.** **87,794** configurations on the full census n≤9 (`6,620` at n≤8
plus `81,174` at n=9), **0** violations of (L-2+2.2) (`deskL_verify.V3`).

---

## 5. Theorem L-STRUCT — what is actually true about `I_a, I_b`

> **Theorem L-STRUCT.** *Let `Q` be any poset with `Max(Q) = {a,b}`, `a∥b`. Then*
> 1. **`I_a ∪ I_b = R`.** Every `r ∈ R` is below `a` or below `b`.
> 2. **Every `A × B` pair is incomparable**: `α ∈ I_a∖I_b`, `β ∈ I_b∖I_a` ⇒ `α∥β`.
> 3. **If `Q` is interior-free and `p(a,b) ≥ 2/3`, then `B ≠ ∅`**
>    (else `I_b ⊆ I_a` and Corollary 1 gives `p(a,b) ≤ 1/2`).
> 4. **`I_a ⊆ I_b ⇒ I_b = R`** (by 1.), and then `Q−a = R ⊕ B1` and
>    `Q−b = R + a` with `a` maximal above `I_a`.
> 5. **`U = R∖I_a ≠ ∅`** (Corollary 3).

*Proof.* (1) `r` is not maximal, so `r < s` for some `s`; iterating upwards in the
finite order, `r` lies below a maximal element, i.e. below `a` or `b`. (2) If
`α < β` then `α < β < b` puts `α ∈ I_b`, contradiction; if `β < α` then
`β < α < a` puts `β ∈ I_a`, contradiction. (3),(4),(5) as in §2. ∎

**Correction to deskK §4.** deskK's **K-2PT-STRUCT(1)** asserts `I_b = R` with the
proof "every `r∈R` is below `b` because otherwise `r` would be a maximal element of
`Q` distinct from `a,b`". That inference is wrong: if `r ∥ b` then `r < a` (by (1)),
so `r` is not maximal at all. `I_b = R` is *equivalent* to `A = ∅`, which is the
open condition K-2PT-A. What survives of deskK §4 is: `Q−a` is interior-free iff
`R` is (series transparency with a top `B1`), which is the reduction to K-2PT; the
clauses (1)–(3) of that theorem must be read conditionally on `A = ∅`.

**Verified:** on all 18 interior-free |Max|=2 cells at n≤9: `A = ∅` 18/18,
`I_b = R` 18/18, `I_a ⊊ I_b` 18/18, `p(a,b) = 2/3` 18/18 (`deskL_cells.L1`).

---

## 6. Theorem L-U0 — `U = ∅` never happens

Already Corollary 3, restated for the slice: *in an interior-free |Max|=2 poset,
`I_a ≠ R`.* Verified twice: analytically (§2) and on the 2,451 census posets with
`U = ∅` (max `p(a,b) = 1/2`, none interior-free).

---

## 7. Theorem L-U1 — the `|U| = 1` branch is closed

> **Theorem L-U1.** *Assume `A = ∅` (so `I_b = R`), and `U = R∖I_a = {y}`. Then*
> **(L-U1.1)**  `p(a,b) = (1+q)/(2+q)`,  where
> `q = Pr[ y is last in a uniform LE of R ] = e(R−y)/e(R)`.
> *Consequently* `p(a,b) ≥ 2/3 ⟺ q = 1 ⟺ y is the greatest element of `R`
> (`y` above every other element of `R`).

*Proof.* `I_b = R` gives `k_{I_b}(τ) = m−1`, i.e. `B(τ) = 1`, for every `τ`. Since
`I_a = R∖{y}`: if `y` is last in `τ` then the last element of `I_a` sits at
`m−2` and `A(τ) = 2`; otherwise the last element of `R` belongs to `I_a` and
`A(τ) = 1`. So `A(τ) ∈ {1,2}` and `A = 2 ⟺ y` last. With `B = 1`,
`W = A·1 + 1 = A+1` and `N = (A−1) + 0 + 1 = A` (Corollary-2 formula). Therefore

  `p(a,b) = Σ_τ A(τ) / Σ_τ (A(τ)+1) = e(R)(1+q) / e(R)(2+q) = (1+q)/(2+q)`.

The map `q ↦ (1+q)/(2+q)` is strictly increasing on `[0,1]` with values
`[1/2, 2/3]`; it equals `2/3` iff `q = 1` iff `y` is last in *every* linear
extension of `R` iff `y` is above everything in `R`. ∎

**Corollary (K-2PT in the `|U| ≤ 1` branch).** If `|U| = 1` and `p(a,b) ≥ 2/3`, then
`U = {y}` with `y` the top of `R`, hence `R = I_a ⊕ B1`, `Q = I_a ⊕ B3` (the top
three `{a,b,y}`: `y<b`, `y∥a`, `a∥b`), and `R` is interior-free by series heredity.
So K-2PT holds whenever `|U| ≤ 1`.

**Exact law verified:** **4,870** orientations with `A=∅`, `I_b=R`, `|U|=1` in the
full n≤9 census: **0** mismatches of (L-U1.1) with `q = e(R−y)/e(R)`; **406** of
them have `p(a,b) ≥ 2/3`, and **all 406** have `q = 1` (`deskL_u1.py`). The formula's
range on the data is `[7/13, 11/17] ⊂ [1/2, 2/3)` for `q < 1`, exactly as predicted.

**Worked witness.** `n=4, down=[0,9,1,0]` (`0<1, 0<2, 3<1`): `Max={1,2}`,
`a=2, b=1`, `I_a={0}`, `I_b={0,3}`, `U={3}`, `R={0,3}` is an antichain so
`q = 1/2`, and (L-U1.1) predicts `p(a,b) = (3/2)/(5/2) = 3/5` — the DP value is
`3/5` (`deskL_faces.F4`).

**7.3 A first slice of K-2PT-U2 (proved): the series sub-case.**

> **Lemma L-U2-SERIES.** *Assume `A = ∅`, `|U| ≥ 2`, and every element of `I_a` is
> below every element of `U` (equivalently `Q = I_a ⊕ Q[U∪{a,b}]`). Then `Q` has an
> interior pair.*

*Proof.* Write `T = Q[U∪{a,b}]`: `a ∥ U`, `a ∥ b`, and `b` above `U`, so
`T = ({a} ⊔ U)` with `b` above all of `U`. By series transparency (deskH Thm D)
`p`-values inside `T` are those of `Q`.
(i) If `U` contains incomparable `y,y'`, the induced subposet `{a,y,y',b}` (with
`a∥y, a∥y', a∥b, y∥y', y<b, y'<b`) has exactly 8 linear extensions and
`p(y,y') = 1/2`: an interior pair.
(ii) If `U` is a chain `y_1<…<y_r` (`r ≥ 2`), then `T = {a} ⊔ chain_{r+1}` and
`p(a,y_i) = i/(r+2)` (`a` sits in a uniformly random one of the `r+2` slots). The
open interval `((r+2)/3, 2(r+2)/3)` has length `(r+2)/3 ≥ 4/3 > 1`, so it contains
an integer; its least such integer `i` satisfies `i ≤ (r+2)/3 + 1 ≤ r` for `r ≥ 2`,
so `1 ≤ i ≤ r` and `p(a,y_i) ∈ (1/3,2/3)`: an interior pair. ∎

*Verified:* **603** triples at `|R| ≤ 6` satisfy the hypothesis; **0** are
interior-free (`deskL_faces3.F12`). The general `|U| ≥ 2` case, where some element of
`U` is *not* above `I_a`, is K-2PT-U2 and remains open.

---

## 8. The reduction, and the two named residuals

> **Theorem L-RED.** *Assume*
> **(K-2PT-A)** *for interior-free `Q` with `|Max(Q)| = 2` and `a` the ≺-least
> maximal: `I_a ⊆ I_b`;*
> **(K-2PT-U2)** *with `A = ∅` and `|U| ≥ 2`, `Q` has an interior pair.*
> *Then K-2PT holds: `R = Q−{a,b}` is interior-free, hence `Q−a = R⊕B1` is
> interior-free (or a chain), and the |Max|=2 case of GAP-PEEL follows.*

*Proof.* K-2PT-A gives `I_a ⊆ I_b`, so by L-STRUCT(4) `I_b = R` and `Q−a = R⊕B1`.
By L-STRUCT(5) `U ≠ ∅`. If `|U| = 1`, L-U1 gives `U = {top}` and `R = I_a⊕B1` is
interior-free. If `|U| ≥ 2`, K-2PT-U2 says `Q` has an interior pair, contradicting
interior-freeness; so this case does not occur. In both cases `Q−a` is
interior-free, i.e. the canonical peel `z* = a` is good. ∎

**Why the residuals are the *sharp* ones.**
- **K-2PT-A cannot be weakened to a numerical condition.** `p(a,b) = 2/3` holds also
  with `A ≠ ∅`: 6 census counterexamples at n≤9 (e.g. `n=6, down=[0,37,1,0,8,0]`,
  `p(a,b)=2/3`, `A≠∅`, 2 interior pairs) — `deskL_faces.F3` (45,103 agreements,
  6 disagreements). So `p(a,b) = 2/3` does **not** characterise the structure, and a
  proof of K-2PT-A must use interior-freeness of the other pairs.
- **K-2PT-U2 cannot be weakened to a numerical condition either.** `|U| ≥ 2` with
  `p(a,b) ≥ 2/3` is common (634 of the 1,304 `|U|=2` triples with `|R| ≤ 6`), and
  there are posets with `|U| = 2`, `p(a,b) = 2/3` and only **one** interior pair
  (`n=5, down=[0,21,1,16,0]`) — `deskL_verify.V6`. So again the proof must use all
  pairs, not a statistic.
- **Both residuals are genuine**: without interior-freeness each fails, with the
  witnesses above; and K-2PT-A∧K-2PT-U2 is *sufficient* by L-RED.

**Status of K-2PT after this desk:**
`K-2PT ⟸ K-2PT-A ∧ K-2PT-U2`, with the `|U| ≤ 1` branch proved outright (§7) and
both residuals verified exhaustively at n ≤ 9 (§11) and implied by the n ≤ 12
census of prior desks.

---

## 9. Why the residual sits where it does — the mechanism table

Over **all** triples `(R, I_a, I_b)` with `A = ∅`, `I_b = R` and `|R| ≤ 6` (i.e. all
such `Q` with `|Q| ≤ 8`, exhaustively), classified by `|U|` and by whether the single
element of `U` is the top of `R` (`deskL_faces2.F6`):

| `\|U\|` | `U` = top of `R`? | triples | interior-free | min # interior pairs |
|---|---|---|---|---|
| 0 | – | 405 | **0** | 1 |
| 1 | no | 827 | **0** | 2 |
| 1 | **yes** | 88 | **12** | 0 |
| 2 | – | 1304 | **0** | 1 |
| 3 | – | 1416 | **0** | 1 |
| 4 | – | 1222 | **0** | 1 |
| 5 | – | 797 | **0** | 2 |
| 6 | – | 318 | **0** | 2 |

Reading: **interior-freeness occurs only in the `|U| = 1, U = top` row**, and there
exactly for those `R` with `R = I_a ⊕ B1` interior-free (in that row `Q = I_a ⊕ B3`,
so `Q` is interior-free iff `I_a` is) — 12 of the 88. Every other row has zero
interior-free members. The `|U| = 0` row is killed analytically by Corollary 3; the
`|U| = 1, U ≠ top` row is killed analytically by L-U1 (`q < 1 ⇒ p(a,b) < 2/3`);
**only `|U| ≥ 2` is left**, which is K-2PT-U2. (Minimum-violation profile for
`A=∅`, `I_b=R`: `|U|=2,3,4` need at least 1 interior pair, `|U|=5,6` at least 2 —
`deskL_faces3.F11`.)

**Where the interior pair appears when `|U| ≥ 2`.** Over the minimal-violation cases
(`|R| ≤ 6`, `|U| = 2`, `p(a,b) ≥ 2/3`, exactly one interior pair) the pair is of
three kinds: an `(a,y)` pair (**8** cases), an `R`-pair straddling `U` and `I_a`
(**7**), an `R`-pair inside `U` (**5**) — `deskL_faces3.F9`. There is no single pair
family that always fails.

**Two tempting short-cuts are refuted by the data.**
1. *“It suffices to control the `(a,y)` pairs.”* False: of the **5,057** triples with
   `A=∅`, `I_b=R`, `|U| ≥ 2` and `|R| ≤ 6`, **1,520** have *all* `(a,y)` (`y∈U`)
   extreme, and **729** of those still have `p(a,b) ≥ 2/3` (maximum `7/8`)
   (`deskL_faces3.F10`). So the `(a,y)` pairs do not force `p(a,b) < 2/3`.
2. *“`p(a,b) = 2/3` characterises the `B3` top.”* False (6 witnesses, §8).
The obstruction is genuinely global — consistent with K-2PT-U2 being the width≥3
wall of K-MIN in this slice (`|U| ≥ 2` is the only way the two-maximal slice can be
"wide").

**The `p(a,b)` identity in general (`A = ∅`).** From L-SLOT with `B ≡ 1`:
`p(a,b) = Σ_τ A(τ) / Σ_τ (A(τ)+1)`, and by the room form (§3.2)
`p(a,y) = Σ_τ max(0, ρ(τ) − r_y(τ)) / Σ_τ (A(τ)+1)` where `ρ = m−1−k_{I_a}` and
`r_y = m−1−j_y`. These two identities are the complete bookkeeping of the slice;
K-2PT-U2 is the statement that they cannot all be extreme simultaneously when
`|U| ≥ 2`. (For `|U| = 1` the first identity degenerates to `(1+q)/(2+q)`, §7.)

---

## 10. Special cases proved outright (summary)

| hypothesis | conclusion | proof |
|---|---|---|
| `U = ∅` | impossible | Corollary 3 |
| `\|U\| = 1` | `U = {top}`, `Q = I_a⊕B3`, K-2PT holds | L-U1 |
| `R` a chain | K-2PT holds (vacuously: chains are interior-free) | trivial; 7 of the 18 cells |
| `\|R\| ≤ 1` | `Q = B3` (or `antichain₂`, which is not interior-free) | direct; `\|R\|=1` ⇒ `\|U\|=1` and `U` = the top |
| `\|U\| ≥ 2` | **open** | K-2PT-U2 (this contains e.g. `I_a = ∅` with `\|R\| ≥ 2`) |
| `A ≠ ∅` | **open** | K-2PT-A |

---

## 11. Verification faces (all numbers from code)

| face | statement | count | result | rig |
|---|---|---|---|---|
| L-SLOT.1 | two-slot formula exact | 985 | 0 bad | `deskL_verify.V1` |
| L-SLOT.1 (n≤9, nested) | `I_b⊆I_a ⇒ p(a,b) ≤ 1/2` | 45,601 | 0 bad | `deskL_faces2.F7` |
| L-SLOT equality | `p(a,b)=1/2 ⇒ I_a=I_b` | 4,902 | 0 bad | `deskL_faces2.F7` |
| L-ONE.1 | one-slot formula exact | 5,925 | 0 bad | `deskL_verify.V2` |
| L-2+2 | per-LE inequality | 87,794 | 0 bad | `deskL_verify.V3` |
| L-STRUCT / cells | 18 interior-free `\|Max\|=2` posets: `A=∅`, `I_b=R`, `U={top}`, `p(a,b)=2/3`, `R` interior-free | 18 | 18/18 | `deskL_cells.L1`, `deskL_faces.F1` |
| cells, decomposition | `Q = I_a ⊕ B3` (top three `{a,b,u}`) | 18 | 18/18 | `deskL_faces.F1` |
| cells, peel | `Q−a` good, `Q−b` bad | 18 | 18/18 | `deskL_faces.F5` |
| L-U1 | `p(a,b) = (1+q)/(2+q)`, `q=e(R−y)/e(R)` | 4,870 | 0 bad; 406 with `p≥2/3`, all `q=1` | `deskL_u1.py` |
| L-U0 | `U=∅ ⇒ p(a,b) ≤ 1/2` | 2,451 | max `=1/2`, 0 interior-free | `deskL_faces.F2` |
| constructive scan | all `(R,I_a,I_b)`, `\|R\|≤6` (all `\|Max\|=2` `Q` with `\|Q\|≤8`): interior-free ⇒ `A=∅ ∧ I_b=R ∧ \|U\|=1 ∧ U=top` | 119,109 | 24 interior-free, 0 failures | `deskL_verify.V5` |
| constructive scan | same, `\|R\| ≤ 7` (= all `\|Max\|=2` `Q` with `\|Q\|≤9`) | 1,444,605 | 36 interior-free, 0 failures | `deskL_v5_7.json` |
| census recount | `#\|Max\|=2` posets n≤9 | 68,120 | matches deskK M4 | `deskL_check` |
| 2+2 refutation | naive 2+2 lemma false | 640 configs | 47 all-extreme | `deskL_probe.P3` |
| monotonicity | `x<y ⇒ p(x,z) ≥ p(y,z)` | 25,158 | 0 bad | `deskL_probe.P2` |
| sharpness A | `A≠∅` with `p(a,b)=2/3` | 6 witnesses | `n=6,[0,37,1,0,8,0]` | `deskL_faces.F3` |
| sharpness U2 | `\|U\|=2`, `p(a,b)=2/3`, 1 interior pair | witnesses | `n=5,[0,21,1,16,0]` | `deskL_verify.V6` |
| sharpness U1 | `\|U\|=1`, `U≠top` | witnesses | `n=4,[0,9,1,0]`, `p=3/5` | `deskL_faces.F4` |
| mechanism | interior-pair kind at `\|U\|=2`, min violation | 20 | 8 a / 7 straddle / 5 inside-U | `deskL_faces3.F9` |
| mechanism | `(a,y)`-only route | 5,057 triples | 1,520 all-`(a,y)`-extreme, 729 with `p(a,b)≥2/3` | `deskL_faces3.F10` |
| mechanism | min #interior pairs by `\|U\|` | `\|U\|=2..6` | 1,1,1,2,2 | `deskL_faces3.F11` |
| L-U2-SERIES | `I_a` below all of `U`, `\|U\|≥2` | 603 | 0 interior-free | `deskL_faces3.F12` |

**Reproduce:**

```
cd data/theattempt-1204e
python deskL_probe.py 7          # P1 K-SLOT(n<=7), P2 monotonicity, P3 2+2
python deskL_cells.py 9          # L1/L3/L4 census cells
python deskL_verify.py           # V1..V6  (~75 s; writes deskL_verify.json)
                                 #   V5(7) separately: 1.44M triples, ~5.5 min
python deskL_faces.py            # F1..F5
python deskL_faces2.py           # F6 mechanism table, F7 K-SLOT n<=9, F8
python deskL_u1.py               # L-U1 exact law
python deskL_faces3.py           # F9-F12 mechanism + series sub-case
```
`deskL_v5_7.json` comes from `V5(7)` (≈ 5.5 min, 1.44M triples).

**Receipts index (all in `theattempt-1204e/`).**

| file | rig | contents |
|---|---|---|
| `deskL_lib.py` | library | down-mask API on top of `deskK_lib`/`deskJ_lib`/`desk1_lib`/`deskF_lib`/`ideal_dp` (read-only reuse), `two_max_structure`, `two_max_order` |
| `deskL_probe.py` / `.json` | P1–P3 | K-SLOT n≤7 (504 nested, 0 viol.), monotonicity (25,158, 0 viol.), 2+2 refutation (640 configs, 47 all-extreme) |
| `deskL_22.py` / `.json` | P3b | 2+2 candidate identities: `p(α,β)+p(a,β) < p(a,b)+p(α,b)` in 640/640; `p(α,β)·p(a,b) > p(α,b)·p(a,β)` in 640/640 (the second is an unexplained uniform face, not used) |
| `deskL_cells.py` / `.json` | L1–L4 | the 18 interior-free `\|Max\|=2` cells at n≤9 with full structure; near-miss distribution; 68,120 `\|Max\|=2` census |
| `deskL_verify.py` / `.json` | V1–V6 | L-SLOT.1 exact (985), L-ONE.1 exact (5,925), L-2+2 (87,794), cells (18), constructive scans (119,109 / 1,444,605), sharpness witnesses |
| `deskL_faces.py` / `.json` | F1–F5 | `Q = I_a⊕B3` 18/18; `U=∅` (2,451, max p=1/2); `p(a,b)=2/3` vs structure (45,103 agree / 6 disagree); `\|U\|=1` non-top witnesses; `Q−a` good / `Q−b` bad 18/18 |
| `deskL_faces2.py` / `.json` | F6–F8 | mechanism table; K-SLOT n≤9 (45,601 nested, 4,902 equality, 0 viol.); `U=∅` ratio face |
| `deskL_u1.py` / `.json` | L-U1 | exact law `p(a,b) = (1+q)/(2+q)` on 4,870 cases, 0 bad; 406 with `p≥2/3`, all `q=1` |
| `deskL_v5_7.json` | V5(7) | the full constructive scan at `\|R\| ≤ 7` (1,444,605 triples) |
| `deskL_faces3.py` / `.json` | F9–F12 | interior-pair kinds at `\|U\|=2`; refutation of the `(a,y)`-only route; min-violation profile by `\|U\|`; the series sub-case of K-2PT-U2 |

---

## 12. Bottom line

1. **The two-slot bookkeeping of the |Max|=2 slice is now exact** (L-SLOT, L-ONE,
   L-U1) and every lemma is a statement about the linear extensions of `R` and the
   two positions `k_{I_a}, k_{I_b}`. deskK's K-SLOT and K-2PT-STRUCT are replaced by
   proved versions.
2. **The `|U| ≤ 1` branch is closed**: `U=∅` is impossible and `|U|=1` forces the
   top-B3 structure with `p(a,b) = (1+q)/(2+q)`, so K-2PT holds there; in the
   `|U| ≥ 2` half, the series sub-case (all of `U` above all of `I_a`) is also
   proved to carry an interior pair (L-U2-SERIES).
3. **K-2PT is now exactly two statements** — `K-2PT-A` (`A=∅`, i.e. `I_b = R`) and
   `K-2PT-U2` (`|U| ≥ 2 ⇒ interior pair`) — both verified exhaustively at n≤9 (two
   independent scans, 68,120 census posets / 1,444,605 constructive triples) and
   both implied by the n≤12 census. Neither can be replaced by a numerical
   condition on `p(a,b)` (6 + 1 census counterexamples).
4. **The sharpest single statement to attack next** is K-2PT-U2 in its room form:
   *with `A=∅`, `|U|≥2`, and weights `w(τ) = A(τ)+1 = m+1−k_{I_a}(τ)`, show that
   `E_w[max(0, ρ−r_y)]` is interior for some `y∈U` or that some `R`-pair is* — the
   only place in the two-maximal slice where the width≥3, N-containing regime of
   K-MIN enters. K-2PT-A is its mirror: showing that an `α ∈ I_a∖I_b` forces an
   interior pair among `{α, a, β, b}`-type configurations, where L-2+2 shows the
   local 2+2 is *not* enough and the global hypothesis must be used.

**Honest scope.** This desk closes a branch, not the problem: K-2PT remains open,
and GAP-PEEL with it. What changed is that the |Max|=2 slice no longer hides an
unexamined heredity claim — it has an exact linear-extension bookkeeping, one closed
branch, two named walls, and exhaustive n≤9 verification of everything stated.

---

## 13. Second pass — the creation ledger, and K-2PT as a single creation wall

Rig: `deskL_ledger.py` → `deskL_ledger.json`; helpers `deskL_fam.py` (family
constructor + exact `A`-statistics). All numbers below are printed by that rig.

### 13.1 Theorem L-LEDGER — the two-maximal ledger is exact

> **Theorem L-LEDGER.** *Let `Q` be any poset with exactly two maximal elements,
> `Max(Q) = {a,b}`, and put `λ_z := P(z is last in a uniform linear extension of Q)`
> and `e(P) := #LE(P)`. Then*
>
> **(L-LEDGER.1)**  `λ_a = e(Q−a)/e(Q) = 1 − p(a,b)`,  `λ_b = e(Q−b)/e(Q) = p(a,b)`,
>
> *and hence* `λ_a + λ_b = 1`.

*Proof.* `a` is maximal, so deleting it is a bijection between the linear extensions
of `Q` ending in `a` and the linear extensions of `Q−a`; hence `λ_a = e(Q−a)/e(Q)`.
Because `|Max(Q)| = 2`, every linear extension of `Q` ends in `a` or in `b`. Moreover
“`b` before `a`” holds **iff** `a` is last: if `b` precedes `a`, anything after `a`
would have to be incomparable to the maximal element `a`, hence equal to `b`, which is
already before `a`; so nothing is after `a`. Therefore
`1 − p(a,b) = P(b before a) = P(a last) = λ_a`, and the `b`-statement is the same with
the roles exchanged. ∎

**Corollary L-LEDGER.2 (the slice's ledger).** *If `Q` is interior-free with
`|Max(Q)| = 2` and `a` the ≺-least maximal, then*
`λ_a = 1 − p(a,b) ≤ 1/3` *and* `λ_b = p(a,b) ≥ 2/3`, *with* `λ_a = 1/3`, `λ_b = 2/3`
*on every block-chain cell.*

**What this settles.** deskK's *empirical* creation face (§6 there, face R2b —
“created pairs always have `λ = 2/3`, and `z` is never `z*`”) is not an accident of
the block-chain world and needs no separate mechanism: the parameter of the bad
deletion is `λ_b = p(a,b)`, which is `2/3` exactly on the cells, while the canonical
peel `z* = a` is by L-LEDGER.2 the **unique maximal element with `λ ≤ 1/3`**. The
empirical statement “creation happens only at the bad deletion” is therefore the
statement that creation needs `λ > 1/3` — which is exactly K-CREATE-LOW below.

**Verified (GP841).**
- **L1:** all `|Max(Q)| = 2` posets at `n ≤ 8`, both orientations — **14,484**
  orientations; (L-LEDGER.1) violations **0**; `λ_a + λ_b = 1` violations **0**.
- **L2:** the 18 interior-free cells — `λ_a = 1/3` on **18/18**, `λ_b = 2/3` on
  **18/18**; `Q−a` good **18/18**, `Q−b` good **0/18**.

### 13.2 K-CREATE-LOW — one residual instead of two

> **K-CREATE-LOW (named).** *Let `Q` be interior-free, `z` a maximal element, and
> `(x,y)` a pair that is interior in `Q−z` and extreme in `Q` (a “created” pair). Then
> `P(z last) = e(Q−z)/e(Q) > 1/3`.*

> **Theorem L-RED2.** *K-CREATE-LOW ⇒ K-2PT in the form of the brief: every
> interior-free `Q` with `|Max(Q)| = 2`, `a` the ≺-least maximal, has `Q−a`
> interior-free (a chain is the degenerate case).*

*Proof.* Suppose `Q−a` has an interior pair `(x,y)`, i.e. `1/3 < p_{Q−a}(x,y) < 2/3`.
`Q` itself is interior-free, so `p_Q(x,y) ≤ 1/3` or `p_Q(x,y) ≥ 2/3`: the pair is
created by deleting the maximal element `a`. By L-LEDGER.2, `P(a last) = 1 − p(a,b) ≤
1/3`, contradicting K-CREATE-LOW. Hence `Q−a` is interior-free. ∎

**Why this is a sharper reduction than L-RED.** L-RED (`K-2PT-A ∧ K-2PT-U2 ⇒ K-2PT`)
routes through `A = I_a∖I_b = ∅`; L-RED2 never mentions `A`, `B`, `U` or `I_b`, and it
covers the `A ≠ ∅` regime as well — which is the regime §8's `K-2PT-A` exists to
exclude. Together with §13.3 it also recovers `K-2PT-U2`: under `A = ∅`, `Q−a` being
interior-free gives `R` interior-free; in the minimal-counterexample framework `R` is
then a block chain, and J3 (`L-U2-BC`) forces `|U| = 1`. The price is that
K-CREATE-LOW is a statement about *all* interior-free posets, not only the
`|Max| = 2` slice — which is the honest shape of the obstruction: creation of an
interior pair by a maximal deletion is a property of `Q−z`, and the slice can only see
the `|Max| = 2` instance of it.

**Sharpness of K-CREATE-LOW (L4).** On the full census `n ≤ 8`: **29,127** created
ordered pairs in total, of which **11,684** (over **5,272** distinct posets `Q`) have
`λ ≤ 1/3`. **Every one of those `Q` already has an interior pair**: the minimum number
of interior pairs of `Q` over the 5,272 witnesses is **1**, and the number of witnesses
with `Q` interior-free is **0**. So K-CREATE-LOW cannot be relaxed to “at most one
interior pair”: a single interior pair in `Q` already admits low-`λ` creation. (The
`λ`-histogram of the 29,127 created pairs, top values: `1/4` 843, `1/2` 482, `1/3`
389, `2/7` 350, `3/8` 339, `2/5` 296, `2/3` 279 … — the value `2/3` is just one entry
among many, which is why the interior-free hypothesis, not the value of `λ`, is what
matters.)

### 13.3 L-U2-BC — K-2PT-U2 is proved when `R` is a block chain

> **Lemma L-U2-BC.** *Assume `A = ∅` (so `I_b = R`, `Q = R⊕B1 + a` above `I_a`),
> that `R` is a block chain, and `|U| ≥ 2`. Then `Q` has an interior pair.*

*Proof.* `P := Q−a = R⊕B1` is a block chain and `a` is maximal in `Q` with down-set
`I_a`, a **proper** ideal of `P` (proper because `I_a ⊆ R ⊊ P`). Apply deskJ **J3**
(proved there; re-verified on every block chain of size ≤ 8 and every ideal): an
interior-free one-point maximal extension of a block chain is exactly E1 (`I_a = P`,
impossible here) or E2 (`P = I_a ⊕ B1 ⊕ B1`, i.e. `R = I_a ⊕ B1`, so `U` is a single
point). `|U| ≥ 2` excludes E2, so `Q` is not interior-free. ∎

**Corollary L-U2-BC.2.** *In a minimal counterexample to GAP-PEEL (all smaller
interior-free posets are block chains), K-2PT-U2 holds; hence a failure of K-2PT-U2
can only occur when `R` is not interior-free, i.e. exactly when the deletion of `a`
creates an interior pair.* So in the minimal-counterexample framework the U2 wall
*is* the creation wall of §13.2.

**Verified (GP841).** **L5:** all `(R, I)` with `R` a block chain, `|R| ≤ 7`, `I`
proper, `|U| ≥ 2` — **152** cases, **0** interior-free (`|U| = 2: 38`, `= 3: 32`,
`= 4: 29`, `= 5: 26`, `= 6: 18`, `= 7: 9`). **L6** (same regime, `|R| ≤ 6`, **79**
cases): the interior pair is an `(a,y)` pair in **41** cases, an `R`-pair and an
`(a,y)` pair in **33**, an `R`-pair only in **5** — J3's “Case B” (the ideal cuts a
`B3` block) is visible as the `(a,y)` pairs, exactly as deskJ's Case B analysis
predicts.

### 13.4 The general `p(a,b)` law, re-derived from the ledger (L3)

With `A = ∅`, `Q−a = R⊕B1`, so `e(Q−a) = e(R)` and L-LEDGER.1 gives
`p(a,b) = 1 − e(R)/e(Q)`. Independently, `e(Q) = Σ_τ (A(τ)+1)` with
`A(τ) = m − k_{I_a}(τ)` the number of valid insertion gaps for `a` (§9), so

  **(13.4.1)**  `p(a,b) = 1 − 1/(1 + E[A]) = E[A]/(E[A]+1)`,

which is the exact law of §9 (and reduces to `(1+q)/(2+q)` when `|U| = 1`, §7).
**Verified:** **L3** — every family member with `|R| ≤ 6` (**5,972** cases):
`e(Q) = Σ_τ(A(τ)+1)` and (13.4.1) both hold, **0** bad.

**A warning from GP841.** Two plausible strengthenings of (13.4.1) were tested and
are **false**, and are recorded so they are not re-attempted:
- *“`p(a,x) = (E[A]−1)/(E[A]+1)` for `x ∈ U ∩ Max(R)`”* — **8,451** counterexamples in
  10,844 checks. Reason: a maximal element of `R` is not last in every linear
  extension of `R` (only `pos_τ(x)` enters L-ONE, not `m−1`).
- *“`α ∈ I_a∖I_b ⇒ p(α,b) = p(a,b)`”* — **22,507** counterexamples in **22,507**
  α-instances (over 9,210 `(Q, labelling)` pairs with `A ≠ ∅`): the identity fails
  *everywhere*, it is not a coincidence at all. Smallest witness
  `B3 = (0,1,0)` with `a = q`: there `I_a∖I_b = {p}`, `p(p,b) = 2/3` while
  `p(a,b) = 1/3`. The cyclic-sum and monotonicity bounds at such an `α` both point the
  same way (`p(α,b) ≥ p(a,b)`), so they cannot give an equality.

### 13.5 Receipts added by the second pass

| face | statement | count | result | rig |
|---|---|---|---|---|
| L1 | `P(a last) = 1−p(a,b)`, `P(b last) = p(a,b)`, `λ_a+λ_b=1` | 14,484 orientations, n≤8 | 0 bad | `deskL_ledger.L1` |
| L2 | cells: `λ_a = 1/3`, `λ_b = 2/3`, `Q−a` good, `Q−b` bad | 18 | 18/18 | `deskL_ledger.L2` |
| L3 | `e(Q)=Σ(A+1)` and `p(a,b)=E[A]/(E[A]+1)`, `A=∅` | 5,972 family cases, `\|R\|≤6` | 0 bad | `deskL_ledger.L3` |
| L4 | created pairs; `λ`-histogram; low-`λ` sharpness | 29,127 created / 11,684 low-`λ` / 5,272 posets | min `#int = 1`, 0 from interior-free `Q` | `deskL_ledger.L4` |
| L5 | `R` block chain, `\|U\|≥2` ⇒ interior pair | 152 | 0 interior-free | `deskL_ledger.L5` |
| L6 | interior-pair kinds in the U2 block-chain regime | 79 | 41 `aJ` / 33 `R+aJ` / 5 `R` | `deskL_ledger.L6` |
| L7 | refutations of two candidate strengthenings | 10,844 + 22,507 | 8,451 + 22,507 counterexamples | `deskL_ledger.L7` |

**Reproduce:** `cd data/theattempt-1204e && python deskL_ledger.py`
(≈12 s, light Python, `n ≤ 8` census, writes `deskL_ledger.json`).

### 13.6 Bottom line of the second pass

`K-2PT ⟸ K-CREATE-LOW`: one statement, no structural hypothesis, covering the
`A ≠ ∅` regime that `K-2PT-A` was there to exclude, and recovering `K-2PT-U2` through
§13.3 once `R` is known to be a block chain. `K-2PT-U2` itself is *proved* outright
when `R` is a block chain (§13.3). The ledger (L-LEDGER) is exact for every two-maximal
poset and explains both deskK's `λ = 2/3` creation face and why the canonical peel
`z*` is the unique maximal element with `λ ≤ 1/3`. What remains open is exactly:

> **K-CREATE-LOW.** *A maximal deletion with `P(z last) ≤ 1/3` cannot create an
> interior pair out of an interior-free poset.*

Verified for every interior-free poset at `n ≤ 12` (all block chains there: the only
creating deletion is the `q`-deletion of a top `B3`, with `λ = 2/3 > 1/3`, face L2) and
one-interior-pair-sharp at `n ≤ 8` (L4: as soon as `Q` carries a single interior pair,
low-`λ` creation occurs, **11,684** witnesses).

