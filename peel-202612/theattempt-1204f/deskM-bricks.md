# deskM — the two bricks of K-2PT at n ≤ 10: the insertion ledger, the sum rule, and what still blocks

**Shop:** `C:/Users/user/shop4` · **desk:** `data/theattempt-1204f/` · **date:** 2026-12-04
**Builds on:** deskL (`theattempt-1204e/deskL-k2pt.md`, incl. **§13 second pass**: L-LEDGER,
K-CREATE-LOW, L-RED2, L-U2-BC), deskK (`theattempt-1204d/deskK-peel.md`: K-MIN, K-SLOT,
K-REW), deskJ (`theattempt-1204c/deskJ-induction.md`: J1, J3), deskI
(`theattempt-1204c/deskI-STEP-close.md`: **Theorem X**, Thm SP), deskF
(`theattempt-1204b/deskF-forward-attack.md`: F1, monotonicity), desk1 (`theattempt-1204`:
Aigner/width-2, block chains).
**Law:** GP841 — every number in this file is produced by a rig in this directory
(`deskM_*.py` → `deskM_*.json`) and re-asserted by `deskM_check.py`. Light Python only
(`n ≤ 10` unlabeled census **direct**, no constructive enumeration, no C-core runs).
Writes confined to `theattempt-1204f/`.

---

## 0. Status in one box

**The two bricks are not closed.** What this desk delivers:

1. **The `n = 10` level of the slice, exhaustively and directly** (§7): all **2,567,284**
   unlabeled posets at `n = 10` scanned; **755,323** of them have `|Max| = 2`;
   **1,510,646** orientations with `p(a,b) ≥ 2/3`; **zero** violations of
   K-2PT-A and **zero** of K-2PT-U2; **9** interior-free cells, all of the
   `X ⊕ B3` form. Cumulative `n ≤ 10`: **823,443** `|Max| = 2` posets,
   **78,000** A-non-empty orientations, **374,354** U2-orientations, **27** cells.
   So **any counterexample to either brick has `n ≥ 11`** (and, by the prior `n ≤ 12`
   block-chain census, `n ≥ 13`).
2. **The insertion ledger of the `A = ∅` branch** (§2), proved and verified on
   **376,805** orientations: `e(Q) = D + 2e(R)`, `p(a,b) = (D+e)/(D+2e)`,
   `λ_a = P(a last) = e/(D+2e)`, where `D = e(R+a) − e(R) = Σ_τ ρ(τ)`; hence
   **`p(a,b) ≥ 2/3 ⟺ D ≥ e ⟺ λ_a ≤ 1/3`**. This is the exact `|Max| = 2` instance of
   L-LEDGER, and it identifies the K-CREATE-LOW threshold with the `D ≥ e` threshold.
3. **Theorem M-SUM** (§3) — a new exact sum rule:
   `Σ_{y∈U} p(a,y) = M2/(D+2e)`, `M2 = Σ_τ C(ρ(τ)+1, 2)`. Its corollaries:
   **(a)** *not all* `(a,y)` can be ≥ 2/3 in an interior-free slice
   (verified: **0** of **31,432** cases); **(b)** for `|U| = 2` an interior-free
   counterexample must have the `ρ`-spectrum `f_0 ≤ f_2 ≤ 4f_0 + 3f_1` — a
   quantitative window that any counterexample must satisfy (§3.2).
4. **Theorem M-TWIN** (§4) — a new, unconditional interior-pair source: two elements
   with equal strict down-set **and** equal strict up-set force `p = 1/2`
   (verified **18,901** twin pairs at `n ≤ 8`, 0 bad; **13,116** twin pairs inside
   `U`, 0 bad). Consequence: an interior-free slice has an *injective* down-set map
   on `U`, which closes U2 in **10,225 of the 31,026** `n ≤ 9` U2-cases.
5. **Two Theorem-X closures, one per brick** (§5.1, §5.1′):
   **K-2PT-U2 is proved when `I_a = ∅`** (deskL §10's own example of the open regime):
   `a` is then isolated, `Q = {a} ⊔ (R⊕B1)` is a nontrivial parallel sum, and an
   interior-free nontrivial parallel sum is exactly `B3`, which has `|U| = 1`.
   **K-2PT-A is proved when `C = I_a∩I_b = ∅`**: then `Q = (A+a) ⊔ (B+b)` is a
   nontrivial parallel sum, so interior-freeness would force `|Q| = 3 < 5`.
6. **Theorem M-RED** (§5.2) — both bricks hold for series-decomposable and for
   parallel-decomposable `Q`; hence **a minimal counterexample to either brick is
   connected and series-indecomposable** (the `|Max| = 2` shadow of K-MIN).
7. **K-CREATE-LOW verified on its entire hypothesis class at `n ≤ 12`** (§8): all
   **185** block chains of size `3..12` (all interior-free posets there, prior census),
   **244** maximal deletions, **59** with `λ ≤ 1/3`, **0** creating an interior pair.
   With L-RED2 this says: the slice is not a place where a weaker creation statement
   can hide — inside the slice `λ_a ≤ 1/3 ⟺ p(a,b) ≥ 2/3`, i.e. **K-CREATE-LOW's
   slice instance *is* K-2PT** (§8.2, M-EQV).
8. **A sharp numerical face for the `A ≠ ∅` regime** (§9): with `|B| = 1` and
   `A ≠ ∅`, `p(a,b)` **never** reaches `2/3` on the whole `n ≤ 9` census
   (**23,587** orientations, **5,976** distinct values, max **13/21**, min **2/9**).
   Stated as the named conjecture **M-B1**, with the `|B| = 1` equality case
   (`p = 2/3`) proved to force `A = ∅` in the `A = ∅` branch only (L-U1).
9. **A coverage count** (§9.4): of the 5,336 brick-A orientations, **528** (9.9%) are
   closed by a direct theorem; of the 31,026 U2-orientations, **11,707** (37.7%) are.
   The U2 residual is *exactly* the regime where `R` already has an interior pair
   (152/152 of the `R`-interior-free cases are block chains and are closed by L-U2-BC),
   which is the precise sense in which U2 is the creation wall.
10. **Theorem M-SIB-X (§9.5)** — an exact law for the *sibling* configuration (`u ∈ U`
   maximal in `R` with `↓u∩R = I_a`, the generic shape of the `A = ∅` residual):
   `p(a,u) = (D − C_u)/(D+2e)`, the same denominator as `p(a,b) = (D+e)/(D+2e)`, with
   `C_u = Σ_{x∈U∖{u}} c_R(u,x)`. Verified **5,753/5,753** at `n ≤ 9`. Consequences:
   `p(a,u) < p(a,b)` always (a sibling loses to `b` in the ledger), with
   `p(a,u) ≤ 1/3` when `D = e`; `p(a,u) = 1/3 ⟺ C_u = (2/3)(D−e)` (405/405 both ways);
   and **Theorem M-SIB-ALL** closes U2 outright when *all* of `U` are siblings and
   `|U| ∈ {2,3,4}` (**122** census orientations) — the first proved closure inside the
   "`R` not interior-free" regime. The naive "sibling = twin" guess is refuted (0/5,753
   at `p = 1/2`).

**What remains open** is exactly K-2PT-A, K-2PT-U2 and K-CREATE-LOW, with the residual
narrowed to: connected, series-indecomposable, width ≥ 3, `N`-containing, `R` not a
block chain, `n ≥ 11`, `ρ`-spectrum in the M-SUM window. §6 states all three in their
sharpest form.

---

## 1. Setup, notation, inherited facts

**Representation.** `down` is a tuple of `n` ints; `down[x]` = bitmask of the elements
strictly below `x` (the desk1/deskJ/deskK/deskL disk format). `p(x,y) = Pr[x before y]`
over a uniform random linear extension, computed by the shop ideal-lattice DP
(`scripts/ideal_dp.py`) as exact integers: `cnt[x*n+y]` = `#LEs with x before y`,
`e = cnt` denominator; a pair is **interior** iff `3·cnt > e` and `3·cnt < 2·e`
(no `Fraction` in the hot loop). **Interior-free** = no interior pair.

**The slice.** `Q` a finite poset with `Max(Q) = {a,b}`, `a ∥ b`; `R = Q−{a,b}`;
`I_a = ↓a∩R`, `I_b = ↓b∩R`; `A = I_a∖I_b`, `B = I_b∖I_a`, `C = I_a∩I_b`,
`U = R∖I_a`. Because `I_a ∪ I_b = R` (L-STRUCT(1)), **`U = B` as sets**; we keep both
names (`U` for the room form, `B` for the ladder). For interior-free `Q`, F1 makes `≺`
a total order; `a` is the `≺`-least maximal and `b` the `≺`-greatest, so
`p(a,b) ≥ 2/3`, `p(b,a) ≤ 1/3`.

**Inherited (read-only, proved elsewhere).**
- **L-STRUCT** (deskL §5): `I_a ∪ I_b = R`; every `A×B` pair incomparable; `B ≠ ∅`;
  `I_a ⊆ I_b ⇒ I_b = R`; `U ≠ ∅`.
- **L-SLOT** (deskL §2): `p(a,b) = Σ_τ N(τ)/Σ_τ W(τ)`, `W = A·B + |S_a∩S_b|`,
  `N = #{(g_a,g_b) ∈ S_a×S_b : g_a<g_b} + |S_a∩S_b|`, over `τ ∈ LE(R)`, with
  `S_I(τ) = {k_I(τ)+1,…,m}`.
- **L-ONE** (deskL §3): `p(a,y) = Σ_τ max(0, j_y(τ)−k_I(τ)) / Σ_τ (m−k_I(τ))`.
- **L-LEDGER** (deskL §13.1): for any `|Max| = 2` poset, `P(a last) = 1−p(a,b)`,
  `P(b last) = p(a,b)`; for interior-free slices `λ_a ≤ 1/3 ≤ λ_b`.
- **K-REW** (deskK §6): `p_{Q−z}(x,y) = λ p_Q(x,y) + (1−λ) μ`, `λ = P(z last)`.
- **F1, monotonicity** (deskF).
- **Theorem X** (deskI): an interior-free poset that is a nontrivial parallel sum is
  exactly `B3 = chain₂ ⊔ chain₁`. **Thm SP** (deskI): interior-free and N-free ⇒ block
  chain. **Aigner**: width ≤ 2 and interior-free ⇒ block chain.
- **L-U2-BC** (deskL §13.3): `A = ∅`, `R` a block chain, `|U| ≥ 2` ⇒ interior pair.
- **K-CREATE-LOW / L-RED2** (deskL §13.2).

**Two-slot facts used constantly.** If `I_a ⊆ I_b` (equivalently `A = ∅`, by L-STRUCT(4))
then `k_{I_a} ≤ k_{I_b}` pointwise, `S_b = {m}`, `B(τ) ≡ 1`, and

  **(1.1)**  `W(τ) = A(τ)+1`, `N(τ) = A(τ)`,  `p(a,b) = Σ_τ A(τ)/Σ_τ (A(τ)+1)`

with `A(τ) = m−k_{I_a}(τ) = ρ(τ)+1` and

  **(1.2)**  `ρ(τ) := m−1−k_{I_a}(τ) = #{u ∈ U : u after max I_a in τ}`

(the last equality because `I_a` is a down-set: everything after `max I_a` lies in `U`).

---

## 2. The insertion ledger of the `A = ∅` branch

> **Theorem M-D.** *Let `Q` have `Max(Q) = {a,b}`, `R = Q−{a,b}`, `A = I_a∖I_b = ∅`,
> `m = |R|`, `e = e(R)`, and put*
> `D := Σ_{τ∈LE(R)} ρ(τ) = e(R+a above I_a) − e(R)` *(the total number of valid
> insertion gaps of `a`, minus `e`)*. *Then*

> **(M-D.1)**  `e(Q) = D + 2e`,
> **(M-D.2)**  `p(a,b) = (D+e)/(D+2e)`,
> **(M-D.3)**  `λ_a = P(a last) = e(Q−a)/e(Q) = e/(D+2e) = 1 − p(a,b)`,
> **(M-D.4)**  `p(a,b) ≥ 2/3 ⟺ D ≥ e ⟺ λ_a ≤ 1/3`, *with equality in each iff `D = e`.*

*Proof.* `A = ∅` ⇒ `I_b = R` (L-STRUCT(4)), so `S_b = {m}` and (1.1) applies:
`p(a,b) = Σ(A)/(Σ(A+1)) = Σ(ρ+1)/Σ(ρ+2) = (D+e)/(D+2e)`, which is (M-D.2). For (M-D.1),
`e(Q) = Σ_τ W(τ) = Σ_τ (A(τ)+1) = Σ_τ (ρ(τ)+2) = D+2e`. For (M-D.3), `Q−a = R⊕B1`
(L-STRUCT(4): `I_b = R` means `b` is above all of `R` and `a` is gone), so
`e(Q−a) = e(R) = e`; `a` is maximal, hence `λ_a = e(Q−a)/e(Q)` (delete-the-last
bijection), and L-LEDGER gives `λ_a = 1−p(a,b)`. Comparing with (M-D.2),
`e/(D+2e) = 1−(D+e)/(D+2e)` ✓. Finally (M-D.4): `(D+e)/(D+2e) ≥ 2/3 ⟺ 3D+3e ≥ 2D+4e
⟺ D ≥ e`, and `e/(D+2e) ≤ 1/3 ⟺ 3e ≤ D+2e ⟺ e ≤ D` ✓; equality in all three at
`D = e`. ∎

**Why `D` is the right statistic.** `D` is a *count of insertion gaps*: for each `τ`,
`a` may be inserted in `m+1−k_{I_a}` slots, and `D = Σ_τ (m+1−k_{I_a}) − e` isolates the
slots above `max I_a`. Equivalently `D = Σ_τ ρ(τ)` with `ρ` as in (1.2), i.e. **the
total number of `(τ,u)` incidences with `u ∈ U` placed above `max I_a`**. So `D/e` is
the mean "room" above `I_a`, and (M-D.4) says:

> **`p(a,b) ≥ 2/3` iff the mean room above `I_a` is at least 1.**

**Corollary M-D.5 (the `|U| = 1` rigidity, re-derived).** If `|U| = 1` then `ρ(τ) ∈ {0,1}`
and `ρ(τ) = 1` iff the single element of `U` is above `max I_a` in `τ`. Hence
`p(a,b) = (1+q)/(2+q)` with `q = Pr[y last in LE(R)]`, which is deskL's L-U1 law —
recovered as `D = e·q` in (M-D.2).

**Corollary M-D.6 (the cells have `ρ ≡ 1`).** On all **18** interior-free cells at
`n ≤ 9` the `ρ`-spectrum is `{1}` (`deskM_faces.C1`, 18/18) and on all **9** cells at
`n = 10` likewise (`deskM_sum.cells_n10_rho1`, 9/9), so `D = e`, `M2 = D = e`,
`p(a,b) = 2/3` and `λ_a = 1/3` on every one of the **27** cells. This is the `B3` top:
`U = {y}` with `y` the top of `R` forces `k_{I_a} = m−2` in every `τ`.

**Verified (GP841).**
- **D1** (`deskM_faces.py`, `n ≤ 9`, all `A = ∅` orientations with `p(a,b) ≥ 2/3`):
  31,432 checks of (M-D.1)+(M-D.2), **0** bad; 31,432 checks of (M-D.3), **0** bad;
  the criterion (M-D.4) agrees with the DP value in **all** 31,432 cases.
  `D = e` in **902** cases (those are exactly the `p(a,b) = 2/3` cases), `D ≥ 4e` in
  **8,273** (the `p(a,b) ≥ 5/6` regime).
- **D1′** (`deskM_scan.py`): the same laws on the full `n = 9` and `n = 10` levels,
  **28,073** and **345,373** checks, **0** bad in each.
- **D2** (`deskM_extra.X3`): the 9 cells at `n = 10` have `λ_a = 1/3` and
  `λ_b = 2/3`, `Q−a` good, `Q−b` bad — **9/9**; with deskL's L2 (18/18 at `n ≤ 9`)
  the ledger is exact on all **27** cells.

---

## 3. Theorem M-SUM — the sum rule for the `U`-room

> **Theorem M-SUM.** *In the `A = ∅` branch, with `D`, `e`, `ρ` as in §2,*

> **(M-SUM.1)**  `Σ_{y∈U} p(a,y) = M2/(D+2e)`,  where `M2 := Σ_{τ} C(ρ(τ)+1, 2)`.

*Proof.* `A = ∅` gives `I_b = R` and `S_b = {m}`, so by the two-slot count (as in §2)
the valid `a`-gaps in `τ` are `g ∈ S_a = {k+1,…,m}`, `k = k_{I_a}(τ)`, and `a` precedes
`y ∈ R` iff `g ≤ j_y(τ)`. Hence

  `p(a,y) = Σ_τ #{g ∈ S_a : g ≤ j_y(τ)} / Σ_τ (A(τ)+1)`.

Sum over `y ∈ U` and exchange the order of summation:

  `Σ_{y∈U} p(a,y) = Σ_τ Σ_{g=k+1}^{m} #{y ∈ U : j_y(τ) ≥ g} / (D+2e)`.

For `g ≥ k+1` every element at a position `≥ g` is **in `U`** (positions `> k` are
outside the down-set `I_a`), and the number of positions `≥ g` is `m−g`. Hence
`#{y∈U : j_y ≥ g} = m−g`, and the inner sum is
`Σ_{g=k+1}^{m} (m−g) = Σ_{i=0}^{m−k−1} i = ρ(ρ+1)/2`. Summing over `τ` gives
`Σ_τ ρ(ρ+1)/2 / (D+2e) = M2/(D+2e)`. ∎

(Note `M2 = Σ_τ C(ρ+1,2)`, not `C(ρ+2,2)`: the gap `g = m` contributes `0` because no
`y ∈ R` has `j_y = m`.)

**3.1 Corollary — "not all high".** Two pointwise bounds on the `ρ`-spectrum:

  `ρ(ρ+1)/2 ≤ ((u+1)/2)·ρ`  for `ρ ∈ [0,u]`,  hence  `M2 ≤ ((u+1)/2)·D`,

and `D ≥ e` (which holds because `p(a,b) ≥ 2/3`, M-D.4), and `D ≤ u·e` (because
`ρ ≤ u`).

If all `p(a,y) ≥ 2/3` (`y ∈ U`) then (M-SUM.1) gives `M2 ≥ (2u/3)(D+2e)`. Using
`e ≥ D/u`,

  `(2u/3)(D+2e) ≥ (2u/3)(D + 2D/u) = (2u+4)D/3 > ((u+1)/2)·D ≥ M2`,

because `2(2u+4) > 3(u+1) ⟺ u > −5`. Contradiction. Hence

> **Corollary M-SUM.2.** *In an interior-free `|Max| = 2` poset with `A = ∅` and
> `p(a,b) ≥ 2/3`, not all pairs `(a,y)` (`y ∈ U`) are `≥ 2/3`: there is `y ∈ U` with
> `p(a,y) ≤ 1/3`.*

**Verified:** `deskM_extra.X4` — **0** all-high cases among **31,432** `A = ∅`
orientations at `n ≤ 9` with `p(a,b) ≥ 2/3` (4,383 all-low, 27,049 mixed).

**Verified (M-SUM itself).** **S2** (`deskM_faces.py`): brute-force enumeration of
`LE(R)` for every `A = ∅` orientation with `|R| ≤ 5` — **461** checks, **0** bad.
**S2b** (`deskM_sum.py`): the `ρ`-spectrum computed by an ideal-lattice DP (prefix DP on
`J(R)` + dual DP on `J(R^op)`, no permutation enumeration), cross-checked against the
brute force on **79** cases with `|R| ≤ 4` (**0** disagreements), then applied to **all
31,441** `A = ∅` orientations at `n ≤ 10` (31,432 at `n ≤ 9` plus the 9 cells at
`n = 10`): `Σ_r dist[r] = e(R)`, `Σ_r r·dist[r] = D` and (M-SUM.1) hold in **31,441/31,441**
cases, **0** bad.

**3.2 Corollary — the `|U| = 2` window.** With `u = 2`, `ρ ∈ {0,1,2}`; write
`f_i = #{τ : ρ(τ) = i}`, `e = f_0+f_1+f_2`, `D = f_1+2f_2`, `M2 = f_1+3f_2`. Then
(M-SUM.1) reads `Σ_{y∈U} p(a,y) = (f_1+3f_2)/(2f_0+3f_1+4f_2)`. If both `(a,y)` pairs
were `≥ 2/3` the sum would be `≥ 4/3`, i.e.

  `f_1+3f_2 ≥ (4/3)(2f_0+3f_1+4f_2) ⟺ 0 ≥ 8f_0+9f_1+7f_2`, impossible;

and if both are `≤ 1/3` then the sum is `≤ 2/3`, i.e. `f_2 ≤ 4f_0+3f_1`. So an
interior-free `|U| = 2` slice must be **all-low in the `(a,·)` pairs**:

> **Corollary M-SUM.3.** *`A = ∅`, `|U| = 2`, `p(a,b) ≥ 2/3`, interior-free ⇒
> `f_0 ≤ f_2 ≤ 4f_0 + 3f_1`* (the lower bound is `D ≥ e`).

This is the quantitative window any `|U| = 2` counterexample must satisfy: the
`ρ`-spectrum must be `0/1/2`-flat, with at most `4f_0+3f_1` of the extensions in the
`ρ = 2` state. **Verified:** `deskM_faces.B2` tabulates the 105 `|U| = 2`, `|R| ≤ 5`
cases (83 all-low, 22 mixed, 0 interior-free); the window is non-empty
(e.g. `(f_0,f_1,f_2) = (1,0,1)` satisfies `f_0 ≤ f_2 ≤ 4f_0+3f_1`), so M-SUM alone
does **not** close `|U| = 2` — it locates the obstruction precisely.

**3.3 A remark on what M-SUM cannot do.** For `u ≥ 3` the "split" configurations
(`h` high pairs, `u−h` low) sweep the whole interval `[0,u]`, so the averaging content
of (M-SUM.1) is empty there: only the `|U| = 2` window and the all-high exclusion are
new. This is recorded as a limit, not a defect: the brick is a *global* statement, and a
sum rule is a one-dimensional shadow of it.

---

## 4. Theorem M-TWIN — twins force `p = 1/2`

> **Theorem M-TWIN.** *Let `x ≠ y` be elements of a finite poset `Q` with equal strict
> down-sets and equal strict up-sets (`↓x∖{x} = ↓y∖{y}` and `↑x∖{x} = ↑y∖{y}`, where
> `↑` is the strict up-set). Then `p(x,y) = 1/2`; if moreover `x ∥ y` then `(x,y)` is
> an interior pair.*

*Proof.* The transposition `(x y)` is an automorphism of `Q` (it preserves both
down-sets and up-sets by hypothesis, and it is an involution), so it permutes `LE(Q)`
and maps `{x before y}` bijectively onto `{y before x}`; hence `p(x,y) = p(y,x) = 1/2`.
If `x ∥ y` then `1/3 < 1/2 < 2/3` and the pair is interior. ∎

**Corollary M-TWIN.1 (slice form).** Let `Q` have `Max(Q) = {a,b}` and let `u ≠ v ∈ U`
with `↓u∩R = ↓v∩R` and `↑u∩R = ↑v∩R`. Then `(u,v)` is an interior pair (both are
`< b`, both `∥ a`, so their full down-/up-sets in `Q` agree). Consequently:

> **an interior-free `|Max| = 2` poset has an injective map `u ↦ (↓u∩R, ↑u∩R)` on `U`.**

**A twin candidate that fails (recorded, GP841).** One is tempted to make `a` itself a
twin partner: if `u ∈ U` is maximal in `R` with `↓u∩R = I_a`, then `↓a = ↓u = I_a` —
but `↑a = ∅` (a is maximal and `a ∥ b`) while `b ∈ ↑u`, so `(a,u)` are **not** twins.
The machine agrees: `deskM_extra.X6` finds **5,754** such `(a,u)` instances at `n ≤ 9`
and **p(a,u) = 1/2 in 0 of them**. What *is* true there is a one-sided bound (§9.5,
observation M-SIB): `p(a,u) ∈ [1/3, 4/9]`, so `(a,u)` is already interior in **5,348**
of the 5,754. Twin pairs in the slice can therefore only live strictly inside `U`
(this is M-TWIN.1) — `a` has no twin partner at all, because any maximal element with
down-set `I_a` would have to be `b`, whose down-set is `R ⊋ I_a` when `U ≠ ∅`.

**Verified (GP841).**
- **TW** (`deskM_faces.py`, all **19,448** posets at `n ≤ 8`): **18,901** twin pairs,
  every one at `p = 1/2` (**0** bad), and **0** interior-free posets carry a twin pair.
- **X5** (`deskM_extra.py`, `n ≤ 9` census): **13,116** twin pairs inside `U` across
  **10,225** U2-orientations, every one at `p = 1/2` (**0** bad).
- **U2 bookkeeping** (`deskM_faces.U2`): of the **31,026** U2-orientations at `n ≤ 9`,
  **10,225** are closed by M-TWIN.1/2 alone.

---

## 5. What closes outright

### 5.1 Theorem M-X — U2 holds when `I_a = ∅`

> **Theorem M-X.** *Let `Q` have `Max(Q) = {a,b}`, `A = ∅`, `I_a = ∅`, `|U| ≥ 2`. Then
> `Q` has an interior pair.*

*Proof.* `I_a = ∅` says nothing lies below `a` in `R`; nothing lies above the maximal
`a`; so `a` is comparable to no element of `Q∖{a}` — an isolated point. Hence
`Q = {a} ⊔ Q′` with `Q′ = Q−a = R⊕B1` (because `I_b = R`), a **nontrivial** parallel
sum (both factors nonempty: `|R| = |U| ≥ 2`). If `Q` were interior-free, Theorem X
(deskI, unconditional) would force `Q ≅ B3 = chain₂ ⊔ chain₁`, of size 3; but
`|Q| = |R|+2 ≥ 4`. Contradiction. ∎

This closes the example deskL §10 gave for the open regime ("this contains e.g.
`I_a = ∅` with `|R| ≥ 2`"). **Verified:** `deskM_faces.U2` — **2,449** `I_a = ∅`
U2-orientations at `n ≤ 9`, **0** interior-free (the same holds at `n = 10` by the
scan).

### 5.1′ Theorem M-XA — brick A holds when `C = ∅`

> **Theorem M-XA.** *Let `Q` have `Max(Q) = {a,b}`, `p(a,b) ≥ 2/3`, and
> `C = I_a∩I_b = ∅` (so `I_a = A ≠ ∅` and `I_b = B`). Then `Q` has an interior pair.*

*Proof.* `C = ∅` makes `I_a = A` and `I_b = B` disjoint down-sets with `R = A ⊔ B`
(L-STRUCT(1)). Every `A×B` pair is incomparable (L-STRUCT(2)); `a` is incomparable to
every `β ∈ B` (`β ∉ ↓a`, and `a` is maximal), `b` is incomparable to every `α ∈ A`, and
`a ∥ b`. So the comparability graph of `Q` is the disjoint union of those of
`Q_1 := A∪{a}` and `Q_2 := B∪{b}`: `Q = Q_1 ⊔ Q_2` is a **nontrivial parallel sum**
(`A ≠ ∅` by hypothesis; `B ≠ ∅` because `B = ∅` would give `I_b ⊆ I_a` and K-SLOT
(Cor. 1) would force `p(a,b) ≤ 1/2 < 2/3`). If `Q` were interior-free, Theorem X would
give `Q ≅ B3`, of size 3; but `|Q| = |A|+|B|+2 ≥ 5`. Contradiction. ∎

So both bricks now have a Theorem-X closure: `C = ∅` for brick A, `I_a = ∅` for brick
U2. Both are the "extreme" configuration of their branch (`I_a` disjoint from `I_b`;
`I_a` empty), and the residual is the genuinely *interleaved* case.

### 5.2 Theorem M-RED — series and parallel reductions

> **Theorem M-RED.** *Assume both bricks hold for all posets of size `< n`. Then both
> hold for every poset `Q` of size `n` that is either a nontrivial series sum or a
> nontrivial parallel sum.*

*Proof.* **(a) Series.** `Q = Q_1 ⊕ Q_2`, both nonempty. Maximal elements live in the
top factor, so `Max(Q_2) = {a,b}`; and `I_a(Q) = I_a(Q_2) ∪ Q_1`, `I_b(Q) = I_b(Q_2) ∪ Q_1`,
so `A(Q) = A(Q_2)` and `U(Q) = U(Q_2)`. Series transparency (deskH Thm D) makes `Q_2`
interior-free with the same `p`-values, and `|Q_2| < n`; apply the induction hypothesis
to `Q_2`. **(b) Parallel.** `Q = Q_1 ⊔ Q_2` nontrivial and interior-free ⇒ `Q ≅ B3` by
Theorem X; in `B3` (`Max = {y<b, a}`) we have `A = ∅` and `|U| = 1`, so neither brick
can fail. ∎

**Corollary M-RED.2.** *A minimal counterexample to either brick is connected and
series-indecomposable.* With L-U2-BC (§13.3) and Thm SP/Aigner, a counterexample is
furthermore width ≥ 3, `N`-containing, and (in the minimal-counterexample framework
where all smaller interior-free posets are block chains) has `R` **not** interior-free —
i.e. it is exactly a failure of creation-control. This is the `|Max| = 2` shadow of
deskK's K-MIN(2)/(3)/(5).

### 5.3 The closure table for U2 (`A = ∅`, `|U| ≥ 2`)

| hypothesis | conclusion | source |
|---|---|---|
| `|U| = 0` | impossible | deskL Cor. 3 (L-U0) |
| `|U| = 1` | `U = {top of R}`, `Q = X⊕B3`, K-2PT holds | deskL L-U1 |
| `U` above all of `I_a` (series) | interior pair | deskL L-U2-SERIES |
| `R` a block chain | interior pair | deskL §13.3 L-U2-BC |
| `I_a = ∅` | interior pair | **M-X** (§5.1) |
| two elements of `U` with equal `(↓,↑)` in `R` | interior pair | **M-TWIN.1** (§4) |
| all of `U` are siblings of `a`, `\|U\| ∈ {2,3,4}` | interior pair | **M-SIB-ALL** (§9.5, proved) |
| sibling `u` with `C_u = 0`, `e < D < 4e` | interior pair | **M-SIB-X.3** (§9.5, proved) |
| `Q` series- or parallel-decomposable | reduces to smaller | **M-RED** (§5.2) |
| width ≤ 2 | block chain ⇒ K-2PT | Aigner (deskK §9) |
| `N`-free | block chain ⇒ K-2PT | Thm SP (deskI) |
| **general** | **open** | K-2PT-U2 |

**Brick A closure list** (`A ≠ ∅`, `p(a,b) ≥ 2/3`):

| hypothesis | conclusion | source |
|---|---|---|
| `C = I_a∩I_b = ∅` | interior pair (Thm X) | **M-XA** (§5.1′) |
| two elements of `A` with equal `(↓,↑)` | interior pair | **M-TWIN** (§4) |
| `Q` series- or parallel-decomposable | reduces to smaller | **M-RED** (§5.2) |
| `\|B\| = 1` | `p(a,b) < 2/3` (so the brick's hypothesis fails) | **M-B1** (verified, open) |
| **general** | **open** | K-2PT-A |

---

## 6. The residuals, in their sharpest form

> **K-2PT-A (brick A).** *Let `Q` be interior-free with `Max(Q) = {a,b}`, `a` the
> `≺`-least maximal. Then `A = I_a∖I_b = ∅` (equivalently `I_a ⊆ I_b`, equivalently
> `I_b = R`).*
>
> **Equivalent form (no `≺`).** *For any poset with `Max(Q) = {a,b}` and
> `p(a,b) ≥ 2/3`: `A ≠ ∅ ⇒ Q has an interior pair`.*

> **K-2PT-U2 (brick U2).** *Let `Q` have `Max(Q) = {a,b}`, `A = ∅`, `|U| ≥ 2` and
> `p(a,b) ≥ 2/3`. Then `Q` has an interior pair.*
>
> **Quantitative residual (new, from M-SUM).** *The `ρ`-spectrum must satisfy
> `f_0 ≤ f_2 ≤ 4f_0+3f_1` when `|U| = 2`; when `|U| ≥ 3` the spectrum must avoid the
> all-high corner (`Σ_{y∈U} p(a,y) ≥ 2|U|/3` is impossible).*

> **K-CREATE-LOW (deskL §13.2, the covering residual).** *No maximal deletion `z` with
> `P(z last) ≤ 1/3` creates an interior pair out of an interior-free `Q`.*

**Theorem M-EQV (the slice cannot see a weaker statement).** *Let `Q` be interior-free
with `Max(Q) = {a,b}` and `a` the `≺`-least maximal. Then `λ_a = 1−p(a,b) ≤ 1/3`, and
`λ_a ≤ 1/3 ⟺ p(a,b) ≥ 2/3`. Hence the K-CREATE-LOW instance at `z = a` is exactly the
statement "`Q−a` is interior-free", i.e. the slice instance of K-CREATE-LOW **is**
K-2PT (L-RED2), and its hypothesis is not a restriction but a tautology.*

*Proof.* `λ_a = 1−p(a,b)` is L-LEDGER (any `|Max| = 2` poset), so
`λ_a ≤ 1/3 ⟺ 1−p(a,b) ≤ 1/3 ⟺ p(a,b) ≥ 2/3` by algebra — no use of `A = ∅`. For an
interior-free slice F1 gives `p(a,b) ≥ 2/3` for the `≺`-least maximal, hence
`λ_a ≤ 1/3` (L-LEDGER.2). So the hypothesis holds identically, and the conclusion is
K-2PT. ∎

**Residual geography (all computed, §7/§8).** Any counterexample to either brick is:
`n ≥ 11` (this desk's exhaustive `n ≤ 10` census), `n ≥ 13` (prior `n ≤ 12` census),
connected, series-indecomposable, width ≥ 3, `N`-containing, `R` not a block chain, and
(in the `A = ∅` branch) inside the M-SUM window. It is **not** enough to control the
`(a,y)` pairs (deskL F10), **not** implied by `p(a,b) = 2/3` (6 witnesses, deskL F3),
and **not** a local `2+2` statement (deskL §4.3, 47 all-extreme 2+2's).

---

## 7. Exhaustive verification: the direct `n ≤ 10` census

**Method.** (The brief allowed a constructive scan of triples `(R, I_a, I_b)` with
`|R| ≤ 8` for `n = 10`; the direct census below supersedes it at lower cost, because
the level-10 representatives are already on disk and no isomorphism filtering or
triple bookkeeping is needed — it covers *every* `|Max| = 2` poset at `n = 10` exactly
once up to isomorphism, which the constructive scan only does implicitly and more
slowly.) The unlabeled poset representatives at levels `n = 9` and `n = 10` are read
from the shop bins `desk3-level9-reps.bin` (183,231 = the known count) and
`desk3-level10-reps.bin` (2,567,284 = the known count), streamed in 200k chunks. For
every poset: `Max` is computed by one OR of the down-masks (no `n²` scan); posets with
`|Max| ≠ 2` are skipped; for `|Max| = 2` the exact `p`-matrix is computed once and the
interior pairs are read off by the two integer comparisons `3·cnt > e` and
`3·cnt < 2e`; then both orientations
with `p(a,b) ≥ 2/3` are examined. No sampling, no constructive enumeration, no
isomorphism filtering beyond the census's own.

**Results (`deskM_scan_n9.json`, `deskM_scan_n10.json`).**

| face | `n = 9` | `n = 10` |
|---|---|---|
| unlabeled posets scanned | 183,231 | 2,567,284 |
| with `\|Max\| = 2` | 60,877 | **755,323** |
| orientations with `p(a,b) ≥ 2/3` | 121,754 | 1,510,646 |
| **K-2PT-A violations** | **0** | **0** |
| A-non-empty orientations (`p ≥ 2/3`) | 4,897 | 72,664 |
| **K-2PT-U2 violations** | **0** | **0** |
| U2-orientations (`A = ∅`, `\|U\| ≥ 2`, `p ≥ 2/3`) | 27,755 | 343,328 |
| interior-free cells | 6 | **9** |
| cells with `A = ∅`, `I_b = R`, `\|U\| = 1`, `U = top(R)`, `p = 2/3` | 6/6 | 9/9 |
| cells with `R` interior-free and a block chain | 6/6 | 9/9 |
| nested down-sets (`I_a ⊆ I_b` or reverse) among cells | 6/6 | 9/9 |
| M-D law checks (`A = ∅`) | 28,073 → 0 bad | 345,373 → **0 bad** |
| min # interior pairs, A-non-empty / U2 | 1 / 1 | 1 / 1 |

**Cumulative `n ≤ 10`** (`deskM_probe.json` for `n ≤ 9`, plus the `n = 10` scan):
**823,443** `|Max| = 2` posets, **78,000** A-non-empty orientations and **374,354**
U2-orientations, all interior (0 interior-free), **27** cells, and **376,805** M-D
checks with 0 bad.

**The cell count is `c(n−3)`.** Cells per level: `n = 3,4,5,6,7,8,9,10` →
**1, 1, 1, 2, 3, 4, 6, 9** = `c(0),…,c(7)` with `c(k) = c(k−1)+c(k−3)` the supergolden
recursion (`deskM_faces.C2`). That is exactly the number of block chains of size `n` whose
top block is `B3` (i.e. `c(n−3)`), which is the structural prediction of
K-2PT + J1/J3.

**The 9 cells at `n = 10`.** Every one has `A = ∅`, `I_b = R`, `U = {top of R}`,
`p(a,b) = 2/3`, `ρ ≡ 1`, `R` interior-free and a block chain, with `|I_a| = 7` and
`|U| = 1` in all nine (so `Q = I_a ⊕ B3` with a 7-element prefix); the 6 cells at
`n = 9` have `|I_a| = 6`. Representative `n = 10` cell:
`down = [1020, 1016, 1016, 96, 64, 64, 0, 376, 120, 120]`, `a = 1`, `b = 0`. The data
(all 9, with `U`, `p(a,b)`, `U_top`, `R_bc`, `R_ifree`) is in
`deskM_scan_n10.json → cells`.

---

## 8. K-CREATE-LOW on its whole hypothesis class at `n ≤ 12`

### 8.1 The face

At `n ≤ 12` **every interior-free poset is a block chain** (prior full census, cited in
deskK M1/§10 and deskL §12). So the hypothesis class of K-CREATE-LOW at `n ≤ 12` is the
block chains — **185** of them at sizes `3..12` (`c(3)+…+c(12)`). For each and each
maximal `z` we computed `λ_z = e(Q−z)/e(Q)` exactly:

- **244** maximal deletions total,
- **59** with `λ ≤ 1/3` — **all 59 have `Q−z` interior-free** (0 bad),
- the creating deletions (which do produce an interior pair) all have `λ > 1/3`;
  the six smallest examples are recorded in `deskM_extra.X2 → create_examples`.

So K-CREATE-LOW is verified on the entire class where it can be instantiated at
`n ≤ 12`, and the threshold `1/3` is attained (59 cases), i.e. the constant is sharp.
This extends deskL's L2 (the 18 cells, `λ_a = 1/3`) from the slice to the whole class.

### 8.2 M-EQV — inside the slice, creation-control *is* K-2PT

For an interior-free slice, L-LEDGER.2 gives `λ_a = 1−p(a,b) ≤ 1/3` and
`λ_b = p(a,b) ≥ 2/3`; by M-D.4, `λ_a ≤ 1/3 ⟺ p(a,b) ≥ 2/3 ⟺ D ≥ e`. So the
K-CREATE-LOW hypothesis at `z = a` is *identically true*, and its conclusion
(`Q−a` interior-free) is exactly K-2PT. **There is no weaker creation statement to be
had inside the slice**: the two bricks are its two structural halves
(`A ≠ ∅` = the "wrong" down-set orientation; `A = ∅ ∧ |U| ≥ 2` = the "wrong" room
profile). That is why this desk attacks the bricks directly and reports the creation
form only as the covering residual.

---

## 9. Sharpness: the `A ≠ ∅` regime and the `|B| = 1` face

**The `|B| = 1` numerical face (`deskM_extra.X1`).** Over the whole `n ≤ 9` census, the
orientations with `A ≠ ∅` and `|B| = 1` number **23,587**; their `p(a,b)` values take
**5,976** distinct fractions, with

  **min `2/9`, max `13/21` ≈ 0.6190, and not one value `≥ 2/3`.**

So in this regime `p(a,b) < 2/3` **strictly**, with no uniform gap visible from below
(the sup is approached but the census gives no evidence of a gap; the bound to prove is
`p(a,b) < 2/3`).

> **M-B1 (named, verified at `n ≤ 9`).** *If `|B| = 1` and `A ≠ ∅` then
> `p(a,b) < 2/3`.* Consequently, since `p(a,b)+p(b,a) = 1`, the orientations with
> `p(a,b) > 1/3` have `(a,b)` itself an interior pair — **18,377** of the **23,587**
> orientations; the remaining **5,210** have `p(a,b) ≤ 1/3` and are extreme.

**What is proved in the `|B| = 1` branch.** With `A = ∅` (so `I_a ⊆ I_b = R`),
deskL's L-U1 gives `p(a,b) = (1+q)/(2+q) ≤ 2/3` with equality iff `q = 1`, i.e. iff
`U = {y}` is the top of `R`. So **in the nested case the equality `p = 2/3` forces the
`B3` structure**, and M-B1 is the statement that leaving the nested case strictly lowers
the value below `2/3`. The 6 known `p(a,b) = 2/3` witnesses with `A ≠ ∅` (deskL F3) all
have `|B| ≥ 2` — consistent with M-B1 (`deskM_check` re-asserts this from deskL's
receipt).

**Other sharpness data carried forward.** K-2PT-A cannot be weakened to a numerical
condition on `p(a,b)` (6 witnesses with `p = 2/3` and `A ≠ ∅`, deskL F3);
K-2PT-U2 cannot be weakened either (`|U| = 2`, `p = 2/3`, one interior pair:
`n = 5, down = [0,21,1,16,0]`, deskL V6); the `(a,y)`-only route is refuted (deskL F10,
1,520 all-`(a,y)`-extreme of 5,057, 729 with `p ≥ 2/3`); and the naive 2+2 lemma is
false (deskL §4.3, 47 all-extreme 2+2's).

**Two formulas refuted here, recorded so they are not retried** (beyond deskL §13.4's
two):
- *"`p(a,u) = D/(D+2e)` for `u ∈ Max(R)`"* — **false**: `deskM_probe.law_pau` records
  **69,438** mismatches in **76,720** checks (90.5%). The correct form is the room form
  `p(a,y) = Σ_τ max(0, ρ(τ) − r_y(τ))/(D+2e)` with `r_y = ` #elements after `y`
  (**L-ONE**, deskL §3), which needs the position of `y`, not just `ρ`.
- *"`Σ_{y∈U} p(a,y) = Σ_τ C(ρ+2,2)/(D+2e)`"* — **false** (off by the `g = m` gap);
  the correct sum is (M-SUM.1) with `C(ρ+1,2)`, verified 461/461 at `|R| ≤ 5`
  (`deskM_faces.S2`).

### 9.4 Theorem coverage on the `n ≤ 9` census (`deskM_cover.json`)

How much of each brick is closed by a *direct* theorem (no induction), counted over the
census orientations:

| brick | orientations | closed by | count | share |
|---|---|---|---|---|
| **A** (`A ≠ ∅`, `p ≥ 2/3`) | 5,336 | `C = ∅` (M-XA) | **528** | 9.9% |
| | | twins in `A` (M-TWIN; all inside the `C = ∅` set) | 63 | — |
| | | **residual** | **4,808** | 90.1% |
| **U2** (`A = ∅`, `\|U\| ≥ 2`) | 31,026 | `I_a = ∅` (M-X) | 2,449 | — |
| | | twins in `U` (M-TWIN) | 10,225 | — |
| | | `U` above `I_a` (L-U2-SERIES) | 929 | — |
| | | `R` block chain (L-U2-BC) | 152 | — |
| | | **union** | **11,707** | 37.7% |
| | | **residual** | **19,319** | 62.3% |

Two structural readings:

- **`R` interior-free ⇔ `R` block chain on the census.** Exactly **152** U2-orientations
  have `R` interior-free, and all 152 have `R` a block chain (`R_ifree_nobc = 0`). So
  L-U2-BC covers *exactly* the `R`-interior-free regime, and **the whole U2 residual
  (19,319) is the regime where `R` already carries an interior pair** — i.e. where
  K-2PT's conclusion is false. That is the precise sense in which "U2 is the creation
  wall": what remains to prove is that a *non*-interior-free `R` with `|U| ≥ 2` forces an
  interior pair in `Q`.
- **The residual is not a small-n artifact**: it grows like the census
  (4,453 of the 4,808 brick-A residuals are at `n = 9`; 17,516 of the 19,319 U2
  residuals are at `n = 9`), so no bounded case analysis will close either brick.

The smallest residual witnesses (no theorem applies; `Q` still has an interior pair, so
the brick holds there) are recorded in `deskM_cover.json → rest_wit`, e.g. for U2
`n = 5, down = [0,21,17,16,0]` and for brick A `n = 7, down = [56,40,40,0,0,0,46]`.

### 9.5 Theorem M-SIB-X — the exact law for a sibling of `a`, and two closures

Call `u ∈ U` a **sibling of `a`** if `u` is maximal in `R` and `↓u∩R = I_a` (the generic
non-twin shape of the `A = ∅` residual: `a` and `u` sit above exactly the same ideal, but
`a ∥ b` while `u < b`).

> **Theorem M-SIB-X.** *In the `A = ∅` branch, for a sibling `u` of `a`, with
> `c_R(u,x) := #{τ ∈ LE(R) : u before x}` and `C_u := Σ_{x∈U∖{u}} c_R(u,x)`:*
> **(M-SIB-X.1)**  `p(a,u) = (D − C_u)/(D + 2e)`,  *the same denominator as
> `p(a,b) = (D+e)/(D+2e)`.*

*Proof.* `u` is above all of `I_a`, so `j_u(τ) ≥ k_{I_a}(τ)+1` in every `τ` and the room
form (L-ONE) has no truncation: `p(a,u) = Σ_τ (j_u − k_{I_a})/(D+2e)`. For `x ∈ I_a`:
`x < u`, so `c_R(x,u) = e`. For `x ∈ U∖{u}`: `x ∥ u` (u is maximal in `R`), so
`c_R(x,u) + c_R(u,x) = e`. Hence
`Σ_τ j_u = Σ_{x≠u} c_R(x,u) = |I_a|·e + (|U|−1)e − C_u`, while
`Σ_τ k_{I_a} = (m−1)e − D` (from `D = Σ(m−1−k_{I_a})`). Subtracting and using
`m = |I_a|+|U|` gives `Σ_τ (j_u − k_{I_a}) = D − C_u`. ∎

**Corollary M-SIB-X.1.** `p(a,u) ≤ D/(D+2e) < (D+e)/(D+2e) = p(a,b)`: **a sibling of
`a` is strictly less likely to precede `a` than `b` is** — the two maxima are ordered by
the ledger even though `u ∥ a`. In the boundary case `D = e` this sharpens to
`p(a,u) ≤ 1/3`, i.e. `u ≺ a`. For `D > e` a sibling may exceed
`1/3` (the census maximum is `4/9`), so siblings are **not** always `≺`-below `a` —
another naive guess killed by the data.

**Corollary M-SIB-X.2.** `p(a,u) = 1/3 ⟺ C_u = (2/3)(D − e)`; in particular, when
`D = e` (i.e. `p(a,b) = 2/3`) a sibling has `p(a,u) = 1/3` **iff** `C_u = 0`.

**Corollary M-SIB-X.3 (a conditional closure).** If `C_u = 0` and `e < D < 4e` then
`p(a,u) = D/(D+2e) ∈ (1/3, 2/3)`, i.e. `(a,u)` is an interior pair. (`C_u = 0` means `u`
precedes every other element of `U` in every linear extension of `R`.)
On the census this hypothesis never fires with `D > e` (all **405** `C_u = 0` instances
have `D = e`), so M-SIB-X.3 is a *conditional* closure, not a census-covered one.

> **Theorem M-SIB-ALL.** *Let `A = ∅`, `|U| = u ∈ {2,3,4}`, and suppose **every** element
> of `U` is a sibling of `a`. Then `Q` has an interior pair.*

*Proof.* Every element of `U` is above all of `I_a`, so `ρ ≡ u` and `D = u·e` (M-D). By
(M-SIB-X.1), `p(a,u') = (ue − C_{u'})/(ue + 2e)`. If some `p(a,u') ≥ 2/3` then
`3(ue − C_{u'}) ≥ 2(ue+2e)`, i.e. `C_{u'} ≤ (u−4)e/3 ≤ 0` (as `u ≤ 4`), so `C_{u'} = 0`:
`u'` would precede every other element of `U` in every `LE(R)`. But `u'` is maximal in
`R` and incomparable to every other element of `U` (`|U| ≥ 2`), so `0 < c_R(u',x) < e`
strictly for each `x ∈ U∖{u'}` — contradiction. Hence **all** `p(a,u') ≤ 1/3`, so
`Σ_{u'} p(a,u') ≤ u/3`. But (M-SUM.1) gives the exact value
`Σ_{u'} p(a,u') = C(u+1,2)e/(ue+2e) = u(u+1)/(2(u+2)) > u/3` for every `u ≥ 2`.
Contradiction; so not all pairs are extreme, i.e. some `(a,u')` is interior. ∎

**Faces (`deskM_sib.json`).**
- **Y1:** the exact law (M-SIB-X.1) on **5,753** sibling instances at `n ≤ 9` —
  **5,753/5,753**, 0 bad.
- **Y2:** the inequality of M-SIB-X.1 — **0** violations.
- **Y3:** `p(a,u) = 1/3` in **405** instances, and **all 405** have `D = e`; conversely
  all **405** `D = e` orientations that carry a sibling have `p(a,u) = 1/3` — the
  equivalence of M-SIB-X.2, both ways, 0 bad.
- **Y4:** the sibling values range over `[1/3, 4/9]` — **959** distinct fractions, min
  `1/3`, max `4/9`; **0** at `1/2` (so the naive "sibling = twin" guess is dead) and
  **0** at `≥ 2/3`.
- **Y5:** all-sibling orientations by `|U|`: **88** (`|U| = 2`), **25** (3), **9** (4),
  4 (5), 2 (6), 1 (7) — so **M-SIB-ALL closes 122** of the 31,026 U2-orientations
  (0.4%). Unlike M-X and M-XA it uses **neither Theorem X nor a twin argument**: it is a
  pure `ρ`-spectrum argument, and it is the only closure in the desk that lives entirely
  inside the sibling structure of §9.5.

## 10. Bottom line

1. **The bricks are open at `n ≥ 11`.** The direct `n = 10` census (2,567,284 posets,
   755,323 with `|Max| = 2`, 1,510,646 orientations) finds **zero** violations of either
   brick and exactly **9** interior-free cells, all `X ⊕ B3` with `p(a,b) = 2/3`. The
   cumulative `n ≤ 10` slice is 823,443 posets / 27 cells.
2. **The `A = ∅` branch now has an exact ledger:** `e(Q) = D+2e`, `p(a,b) =
   (D+e)/(D+2e)`, `λ_a = e/(D+2e)`, and `p(a,b) ≥ 2/3 ⟺ D ≥ e ⟺ λ_a ≤ 1/3`
   (M-D, 376,805 checks, 0 bad). This identifies the K-CREATE-LOW threshold with an
   insertion-gap count and makes the `|U| = 1` law a corollary.
3. **A new exact sum rule** (M-SUM) gives two non-trivial consequences: interior-free
   slices cannot have all `(a,·)` high (0 of 31,432), and a `|U| = 2` counterexample
   must have a flat `ρ`-spectrum (`f_0 ≤ f_2 ≤ 4f_0+3f_1`).
4. **Five new closure families:** `I_a = ∅` for U2 (M-X) and `C = ∅` for brick A (M-XA),
   both via Theorem X (M-X closes deskL §10's own example of the open regime);
   twins (M-TWIN, 10,225 of the 31,026 U2-cases at `n ≤ 9`); series/parallel
   decompositions (M-RED, so a minimal counterexample is connected and
   series-indecomposable); and the all-sibling configuration for `|U| ∈ {2,3,4}`
   (M-SIB-ALL, 122 cases — a closure that uses neither Theorem X nor the twin
   argument).
5. **K-CREATE-LOW verified on its whole `n ≤ 12` class** (185 block chains, 244 maximal
   deletions, 59 low-`λ`, 0 bad), and shown to be *identical* to K-2PT inside the slice
   (M-EQV) — so the two bricks are not an artifact of a weak reduction but the slice's
   exact shape of the creation wall.
6. **The sharpest named residuals** are K-2PT-A, K-2PT-U2 and K-CREATE-LOW, each with
   its residual geography: connected, series-indecomposable, width ≥ 3, `N`-containing,
   `R` not a block chain, `n ≥ 11`, `ρ`-spectrum in the M-SUM window.

**Honest scope.** Nothing here closes a brick. What changed is that the `A = ∅` branch is
now *ledgered* (exact formulas for `p(a,b)`, `p(a,u)` for siblings, the exact criterion
and the exact sum rule), five closure families are proved (Theorem X twice, twins,
series/parallel, all-siblings), the `n = 10` level is verified directly and exhaustively,
and the residuals are narrowed to the precise structural and quantitative windows a
counterexample must occupy.

---

## 11. Receipts and reproduction

```
cd data/theattempt-1204f
python deskM_probe.py     #  n<=9 mechanism scan (68,120 |Max|=2, 18 cells, D-law)
python deskM_scan.py 9    #  all 183,231 posets at n=9
python deskM_scan.py 10   #  all 2,567,284 posets at n=10   (~275 s)
python deskM_mech.py      #  interior-pair family census (A_touch/U_touch, single-int)
python deskM_faces.py     #  D1, S2, TW, C1, C2, U2, A2, B2   (~16 s)
python deskM_extra.py     #  X1..X6 (|B|=1 face, K-CREATE-LOW, ledger, all-high, twins)
python deskM_sum.py       #  S2b: rho-spectrum DP, M-SUM on all 31,441 A=empty cases
python deskM_cover.py     #  theorem coverage of both bricks (n<=9)
python deskM_sib.py       #  Y1..Y5: the sibling law and its closures
python deskM_check.py     #  re-asserts every number quoted in deskM-bricks.md
```

| file | rig | contents |
|---|---|---|
| `deskM_lib.py` | library | down-mask API on top of `deskL_lib` (which reuses deskK/deskJ/desk1/deskF/`ideal_dp`); `structure`, `pmat`, `interior_pairs`, streaming level loaders, block-chain builders |
| `deskM_probe.py` / `.json` | P | `n ≤ 9` mechanism scan: 68,120 `\|Max\|=2`, D-law 31,432/0-bad, family census, law_pau refutation (69,438/76,720) |
| `deskM_scan.py` / `deskM_scan_n9.json`, `deskM_scan_n10.json` | S9, S10 | the direct census verification of both bricks, cells, D-law, nested check at `n = 9` and `n = 10` |
| `deskM_mech.py` / `.json` | M | interior-pair families, A-touch/U-touch, single-interior-pair witnesses |
| `deskM_faces.py` / `.json` | D1, S2, TW, C1, C2, U2, A2, B2 | the lemma faces (§2–§4, §7) |
| `deskM_extra.py` / `.json` | X1–X6 | `\|B\|=1` face (max 13/21), K-CREATE-LOW on block chains `n≤12`, ledger on the `n=10` cells, all-high = 0, twins in `U` |
| `deskM_sum.py` / `.json` | S2b | `ρ`-spectrum by ideal-lattice DP; M-SUM on all 31,441 `A = ∅` orientations at `n ≤ 10`; DP-vs-brute-force 79/79; the 9 `n = 10` cells have `ρ ≡ 1` |
| `deskM_sib.py` / `.json` | Y1–Y5 | the sibling law (M-SIB-X) on 5,753 instances, the `p=1/3 ⟺ D=e` equivalence, the value range `[1/3,4/9]`, the all-sibling counts |
| `deskM_cover.py` / `.json` | COV | theorem coverage of both bricks on the `n ≤ 9` census, with the smallest residual witnesses |
| `deskM_check.py` | checker | every number in this file re-asserted from the JSON receipts |
