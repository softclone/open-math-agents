# deskF — Forward attack on the tight-poset classification
### "If you are fair, you are a chain" — strongest partial proof, all widths
*2026-12-04 · deskF · successor to desk1 (T1) and desk2 (T3). GP841: every number below computed in code.*

---

## 0. The target sentence

> **(★) Forward direction.** Let `P` be a finite poset with balance constant
> `delta(P) = 1/3` — equivalently, `P` admits a **fair pair** (`p(x,y)=1/3`) and
> has **no interior pair** (no pair with `1/3 < p(x,y) < 2/3`). Then `P` is an
> ordinal sum of 1-blocks and 3-blocks (`B3 = 2-chain ⊔ 1-chain`), with at least
> one `B3`. In particular `width(P) ≤ 2` and `|Aut(P)| = 1`.

**Status.** The backward direction (block-chain ⇒ tight) is fully proved
(desk1, Theorem SP). Width-2 forward is classical (Aigner 1985 / Linial 1984).
The **general forward direction is the open equality case of the 1/3–2/3
conjecture.** This desk does **not** close it. It delivers:

1. **Theorem F1** — a new *unconditional* structure theorem: every interior-free
   poset carries a canonical **probability total order** `≺` extending `<_P`.
   Proof below; it repackages desk2's cyclic-sum engine into a total order.
2. **Corollary F1.2** — `|Aut(P)|=1` for interior-free `P`, in two lines
   (a cleaner proof than desk2's cyclic-sum argument).
3. **Lemma F-AP** — a new *unconditional* arithmetic-progression identity for the
   three cross-probabilities into a `B3` block, with a **straddle corollary**
   that witnesses an interior pair in **275 of 717** mixed block-chain pairs
   (total ≤ 12) — the first *structural* (non-DP) progress on desk1's GAP-X.
4. The forward reduction **forward ⟺ GAP-X** (desk1), now sharpened: GAP-X is
   closed unconditionally on the F-AP-straddle / AP-middle cases; the residue is
   named **GAP-X′**. The all-widths forward direction remains **GAP-MAIN**.

Every lemma is stated with a proof or a named gap, and every claim carries an
exhaustive verification face (scripts `deskF_lib.py`, `deskF_verify.py`,
`deskF_gapx.py`; results `deskF_verify_results.json`, `deskF_gapx_results.json`).

---

## 1. Notation and standing facts

- `p(x,y) = Pr[x below y in a uniform random linear extension]`, `p(x,y)+p(y,x)=1`
  for `x∥y`; `p(x,y)=1` iff `x<_P y`, `0` iff `y<_P x`.
- **interior pair**: `1/3 < p(x,y) < 2/3`. **interior-free**: none. **fair pair**:
  `p(x,y)=1/3` (equivalently `2/3` in the other orientation).
- `delta(P)=1/3` ⟺ interior-free **and** a fair pair exists (an interior-free
  poset with no fair pair has all probabilities in `{0,1}`, i.e. is a chain,
  `delta=1`; the tight block-chains are exactly the interior-free non-chains).
- **Monotonicity** (used throughout): `x <_P x'` ⟹ `p(z,x) ≤ p(z,x')` and
  `p(x,z) ≥ p(x',z)`; dually for `y`. Because `{z below x} ⊆ {z below x'}`.
- `B3 = {p<q, r}` (`p,q` a 2-chain, `r` incomparable to both). A **block-chain**
  (BC) is an ordinal sum of blocks `B1={pt}` and `B3`. `c(n)=c(n-1)+c(n-3)`
  (supergolden, A000930) counts BCs of size `n`; tight count `= c(n)-1`.

**Ground truth (machine-verified, rows C5-19493/19494):** `tight(n)=n!(c(n)-1)`;
full censuses `n=3..12`; at `n=12` all 1,104,891,746 unlabeled posets tested,
exactly 59 tight, all block-chains, all from the lexicographically-last level-11
parents (tail slice). Zero counterexamples to (★) at `n≤12`, all widths.

---

## 2. Theorem F1 — the probability total order (NEW, unconditional)

**Definition.** For interior-free `P`, define a relation `≺` on `P`:
```
x ≺ y   iff   x <_P y   OR   ( x ∥ y  and  p(x,y) ≥ 2/3 ).
```

**Theorem F1.** *If `P` is interior-free, `≺` is a total order extending `<_P`
(a canonical linear extension of `P`).*

**Proof.**
- *Totality + antisymmetry.* For `x≠y`: if comparable, exactly one of `x<_P y`,
  `y<_P x` holds. If `x∥y`, then `p(x,y)+p(y,x)=1` and interior-freeness forces
  `{p(x,y),p(y,x)} = {a, 1-a}` with `a≤1/3`, so exactly one is `≥2/3`. Hence
  exactly one of `x≺y`, `y≺x`. ∎(total)
- *Extends `<_P`.* Immediate from the definition. ∎
- *Transitivity.* Suppose `x≺y` and `y≺z`; we show `x≺z`. By totality it suffices
  to rule out `z≺x`. Assume `z≺x`, giving a `≺`-cycle `z≺x≺y≺z`. Each of the
  three pairs is either `<_P`-comparable or an incomparable pair with `p≥2/3`
  in the `≺` direction.
  - **All three incomparable.** Then `p(x,y),p(y,z),p(z,x) ≥ 2/3`, so their sum
    `≥ 2`. But desk2's **cyclic-sum lemma** (proved, verified) gives, for any
    antichain triple, `1 < p(x,y)+p(y,z)+p(z,x) < 2` **strictly**. Contradiction.
  - **Exactly one comparable.** WLOG `x<_P y` (the other two positions are
    symmetric). Then `p(y,z)≥2/3` and `p(z,x)≥2/3`. Monotonicity (`x<_P y`) gives
    `p(z,x) ≤ p(z,y)`, so `p(z,y)≥2/3`, i.e. `p(y,z)≤1/3` — contradicting
    `p(y,z)≥2/3`. The cases `y<_P z` and `z<_P x` are identical by rotation.
  - **Two or three comparable.** Then `<_P`-transitivity forces the third
    comparison in the `≺` direction (e.g. `x<_P y` and `y<_P z` ⟹ `x<_P z`,
    contradicting `z≺x`), or a `<_P`-cycle. Contradiction.
  Hence `z≺x` is impossible, so `x≺z`. ∎

**Verification face F1-a/F1-b.** Triangle-freeness of the `≥2/3`-tournament and
the total-order property checked on **all** unlabeled posets `n≤9`
(202,677 posets; **98,531,892** incomparable triples tested), including posets
*with* interior pairs (non-vacuous). **0 violations.** For interior-free posets,
`≺` is a linear extension and the poset is a chain or block-chain (face F1-b).

**Remark.** F1 is the structural heart of the desk: interior-freeness makes the
`2/3`-tournament transitive, so probability itself sorts the poset. The
transitivity step *is* desk2's cyclic-sum engine, now exposed as a total order.

---

## 3. Corollary F1.2 — rigidity of automorphisms (NEW proof)

**Corollary F1.2.** *If `P` is interior-free then `|Aut(P)| = 1`.*

**Proof.** Any automorphism preserves all `p(x,y)` (it permutes linear
extensions), hence preserves `≺`. But `≺` is a **total order** (F1), whose only
order-automorphism is the identity. So every automorphism fixes every element. ∎

This replaces desk2's cyclic-sum-based `|Aut|=1` argument with a two-line
consequence of F1. **Face F1-c:** brute-force `|Aut|=1` on all interior-free
posets `n≤8` — **0 violations.**

---

## 4. Lemma F-q — minimal-element sandwich (NEW, unconditional)

Let `m, m'` be distinct minimal elements of `P`, and `q_x = Pr[x is first in a
uniform random linear extension]`.

**Lemma F-q.** `q_m ≤ p(m,m') ≤ 1 − q_{m'}`. If `P` is interior-free and `m'` is
not the `≺`-first minimal element, then `q_{m'} ≤ 1/3`.

**Proof.** `p(m,m') = Pr[m before m']`. The event "`m'` first" forces `m'` before
`m`, so `p(m,m') ≤ 1 − q_{m'}`. Symmetrically `p(m',m) ≥ q_{m'}` gives
`p(m,m') = 1 − p(m',m) ≤ 1 − q_{m'}`; and `p(m,m') ≥ Pr[m first] = q_m`.
Interior-free + `m'` not `≺`-first means some minimal `m` has `m≺m'`, i.e.
`p(m,m')≥2/3`, so `q_{m'} ≤ p(m',m) = 1−p(m,m') ≤ 1/3`. ∎

**Face F-q:** sandwich on **all** posets `n≤8` + interior-free sharpening —
**0 violations.**

---

## 5. Lemma F-AP — arithmetic progression into a B3 block (NEW, unconditional)

Let `Q ⊔ R` be a disjoint union, and let `{p,q,r}` (`p<q`, `r` incomparable) be a
`B3` block of `R`. For `x ∈ Q` write `M[x,y] = p(x,y)` (cross-probability).

**Lemma F-AP.** *For every `x ∈ Q`, the triple `(M[x,p], M[x,r], M[x,q])` is an
**increasing arithmetic progression**: `M[x,p] + M[x,q] = 2·M[x,r]` and
`M[x,p] < M[x,r] < M[x,q]`.*

**Proof.** In the ordinal sum `R`, the `B3` block occupies three consecutive
rank-slots `s+1,s+2,s+3` (all lower blocks below, all upper blocks above). Its
three linear extensions `(p,q,r),(p,r,q),(r,p,q)` (each prob `1/3`) give the
rank-triples for `(p,q,r)`:
`(s+1,s+2,s+3)`, `(s+1,s+3,s+2)`, `(s+2,s+3,s+1)`.
For fixed `x` with `rank_Q(x)=i`, write `g(i,j)=Pr[x below y | rank_R(y)=j]`
(the disjoint-union shuffle probability, increasing in `j`). Then
```
M[x,p]+M[x,q]−2M[x,r]
  = (1/3)·Σ_{3 LEs} [ g(i,rank p)+g(i,rank q)−2g(i,rank r) ]
  = (1/3)[ g(i,s+1)(1+1−2) + g(i,s+2)(1−2+1) + g(i,s+3)(−2+1+1) ] = 0.
```
Each slot-value cancels across the three extensions — the identity holds for
**any** `g(i,·)`, purely from the `B3` rank structure, independent of `Q`.
Strict increase: `g(i,j)` is strictly increasing in `j`, and `rank(p)` is
stochastically below `rank(r)` below `rank(q)` (p biased to slot s+1, r uniform,
q biased to s+3), so `M[x,p] < M[x,r] < M[x,q]`. ∎

**Corollary F-AP-straddle.** *If some `x∈Q` has `M[x,p] ≤ 1/3` and `M[x,q] ≥ 2/3`,
then `M[x,r] = (M[x,p]+M[x,q])/2 ∈ (1/3, 2/3)` — an **interior pair** `(x,r)`.*
More generally, whenever the AP-middle `M[x,r]` lands in `(1/3,2/3)`, `(x,r)` is
an interior pair, unconditionally.

**Verification faces.**
- **F-AP:** the AP identity on **3,115** `(x, block)` triples across all 1/3-block
  compositions (total ≤ 12, chain factors included) — **0 violations.**
- **F-AP-straddle (GAP-X witness):** on all **717** mixed BC pairs `Q⊔R` with a
  `B3` (total ≤ 12): **275** pairs have an AP-middle interior pair; **89** have
  the clean straddle witness `M[x,p]≤1/3, M[x,q]≥2/3`. These are *unconditional*
  interior witnesses — the first structural progress on GAP-X (desk1 had only DP
  evidence).

---

## 6. Lemmas F-adj and F-sand (verified structure of tight posets)

**Lemma F-adj.** *In a tight block-chain, every `≺`-adjacent incomparable pair is
fair: `p = 2/3` (equivalently `1/3` reversed).*
**Face F-adj:** 175 tight BCs (n≤12), **664** adjacent incomparable pairs —
**0 violations.**

**Lemma F-sand.** *For a fair pair `(u,v)` (`p(u,v)=1/3`) in a tight poset and any
`w`, the sandwich implications `p(w,u)≤1/3 ⟹ p(w,v)≤2/3` and
`p(w,v)≥2/3 ⟹ p(w,u)≥1/3` hold (no interior leakage across a fair pair).*
**Face F-sand:** **5,680** implications on tight posets n≤12 — **0 violations.**

---

## 7. The forward reduction and the named gaps

**desk1's reduction (Theorem SP + GAP-X).** Using the block-peeling induction
(lemmas P, R, 4.4, 4.5) and desk2's width-rigidity (T3), the forward direction
reduces to:

> **GAP-X.** *If `Q,R` are block-chains with `|Q|,|R|≥2` and at least one `B3`,
> then `Q ⊔ R` has an interior pair.*

desk1 proved the **chain+chain** case (Lemma 4.5, the `h_i=(q)_i/(q+r)_i`
probe) and verified the mixed case by DP (4,278 pairs, total ≤ 15, 0 exceptions).

**What deskF adds.** Lemma F-AP gives a *structural* interior witness:
- **AP-middle interior** in **275/717** mixed pairs (total ≤ 12).
- **Clean straddle** (`M[x,p]≤1/3, M[x,q]≥2/3`) in **89/717**.
So GAP-X is now **closed unconditionally on the F-AP cases**. The residue:

> **GAP-X′ (named, open).** *GAP-X for the no-AP-middle-interior mixed pairs —
> 442/717 at total ≤ 12. These are the pairs where the interior pair is NOT the
> AP-middle of any B3 block; it arises from chain⊔chain `h_i` probes, B1-element
> cross pairs, or boundary-between-blocks configurations.*

**What would close GAP-X′:** a monotone-matrix straddle lemma for the cross
matrix `M[x,y]` restricted to a maximal chain of the BC factor, handling the
rank-jumps at block boundaries (the `h_i` ratio argument of Lemma 4.5 does not
survive the jumps). Equivalently: extend Lemma 4.5's clean rank-1 probe to a
*block-aware* probe. The chain⊔BC case with the chain factor `q ≤ r/2` is the
sharpest remaining subcase (the single clean rank-1 probe only covers `q > r/2`;
see `rank1_probe_coverage` in `deskF_gapx_results.json`).

> **GAP-MAIN (named, open).** *The all-widths forward direction: interior-free +
> fair ⟹ block-chain, without assuming width ≤ 2.* This is the equality case of
> the 1/3–2/3 conjecture. desk1's reduction shows **GAP-MAIN ⟸ GAP-X** (given T3
> width-rigidity + the peeling lemmas). deskF sharpens GAP-X to GAP-X′ but does
> not bypass it: F1's total order gives canonical structure and `|Aut|=1`, yet
> forcing the `≺`-runs to be 1/3-blocks still requires excluding the mixed
> disjoint-union configurations of GAP-X′.

**Honest bottom line.** The sentence *"if you are fair, you are a chain"* is
**not yet proved in general**. deskF proves it for width ≤ 2 (classical) and
supplies (i) a new canonical total-order structure (F1) valid for *all*
interior-free posets at *all* widths, (ii) a two-line rigidity proof (F1.2), and
(iii) the first unconditional structural interior-witness (F-AP) closing 38% of
the mixed GAP-X cases. The general case is reduced to the sharply-named GAP-X′.

---

## 8. Verification ledger (all computed in-code, GP841)

| Face | Statement | Scope | Count | Violations |
|---|---|---|---|---|
| F1-a | `≥2/3`-tournament triangle-free | all posets n≤9 | 98,531,892 triples | 0 |
| F1-b | interior-free ⟹ `≺` total order + LE; chain/BC | all posets n≤9 | 202,677 posets | 0 |
| F1-c | interior-free ⟹ `\|Aut\|=1` | brute force n≤8 | 37 interior-free | 0 |
| F-q | minimal sandwich + sharpening | all posets n≤8 | 19,446 posets | 0 |
| F-AP | AP identity into B3 | compositions total≤12 | 3,115 triples | 0 |
| F-adj | adjacent incomparable fair | tight BC n≤12 | 664 pairs / 175 BCs | 0 |
| F-sand | fair-pair sandwich | tight n≤12 | 5,680 implications | 0 |
| F-AP-straddle | interior witness | mixed BC total≤12 | 275/717 AP-mid, 89 straddle | — |
| Lemma 4.5 ref | chain⊔chain interior (both directions) | total≤18 | 136 pairs | 0 |
| chain⊔BC-B1 DP | interior exists | q≤5,r≤6,total≤9 | 44 pairs | 0 |

Interior-free census counts = supergolden `c(n)`: n=3..9 → **2,3,4,6,9,13,19**;
tight = `c(n)−1`. Matches ground truth (full censuses n=3..12).

---

## 9. Files (all under `data/theattempt-1204b/`, no production scripts touched)

- `deskF_lib.py` — F1 total order, F-q, F-AP, faces; exact `Fraction` DP via
  `ideal_dp` / `desk1_lib`.
- `deskF_verify.py` — stages `census8 | census9 | bcfaces | all`; appends to
  `deskF_verify_results.json`.
- `deskF_gapx.py` — Lemma 4.5 reference, rank-1 probe coverage, F-AP straddle
  witness, chain⊔BC DP; writes `deskF_gapx_results.json`.
- `deskF_verify_results.json`, `deskF_gapx_results.json` — computed ledgers.

**Reproduce:** `cd data/theattempt-1204b && python deskF_verify.py all && python deskF_gapx.py`.
Host-load law respected: all local runs n≤9 census / n≤12 block faces (light),
no heavy job launched while the seed-verification job runs.

---

## 10. Next attack (for the successor)

1. **Close GAP-X′** via a block-aware monotone-matrix straddle lemma (the
   rank-jump problem). Target the chain⊔BC, `q≤r/2` subcase first — it is the
   sharpest and the clean rank-1 probe provably misses it.
2. **Use F1's total order for a direct induction**: show the `≺`-adjacent
   incomparable pairs (fair by F-adj) assemble into B3 blocks and the comparable
   runs into B1 chains, *without* passing through disjoint-union GAP-X. This
   would bypass GAP-X′ entirely and is the most promising route to GAP-MAIN.
3. The tail-slice datum (chains only from chain-parents) suggests a **parent
   rigidity** lemma: any parent construction yielding tight at n+1 has a
   tight-or-chain parent. Prove the reverse direction; it may force the block
   structure inductively at all widths.
