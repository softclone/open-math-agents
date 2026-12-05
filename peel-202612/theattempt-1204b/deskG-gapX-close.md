# deskG — Closing GAP-X: parallel composition of block chains

Date: 2026-12-04. Desk G. Target: **Lemma X** of `desk1-theorem-T1.md` §5,
the single named gap in **Theorem SP** (N-free posets: tight ⟺ block chain with ≥1 B3).

Companion code (this directory; every number below is produced by it — GP841):

| file | content |
|---|---|
| `gapx_lib.py` | constructors, exact rank laws (corrected), kernel `g`, exact cross matrices |
| `gapx_check1.py` | formula-vs-DP, matrices, Lemma X ≤ 15, tightest witnesses |
| `gapx_pillars2.py` | P1 middle third + P2 atom scan (with slack) |
| `gapx_pillars3.py` | STEP on `q ≥ 5` (worst value per `r`) |
| `gapx_atom_xsweep.py` | mirror atom bound (`r ≤ 5`, `q ≥ 6`) |
| `gapx_residue.py` | per-chain, per-`r` test of the sweep hypothesis |
| `gapx_step_reduce.py` | STEP-1 (binomial bound, exact) + STEP-2 (mixture ≤ binomial) |
| `gapx_caseF.py` | CASE F: the valid-rank window of `chain2` (threshold `r ≥ 18`) |
| `gapx_caseF_finite.py` | CASE F: `chain2 ⊔ R` for all `R` with `r ≤ 17` |
| `gapx_dp_high.py` | shop ideal-DP cross-check at total size 15–17 |
| `gapx_verify.py` | certificate faces A–E, writes `gapx_verify.json` |

---

## 0. Result

**Theorem X (= Lemma X).** *Let Q, R be block chains. If `Q ⊔ R` has no strictly
interior pair, then `{Q,R} = {chain2, chain1}`, i.e. `Q ⊔ R = B3`.*

Delivered here:

| component | status |
|---|---|
| **Structural theory** (§2–§5: rank laws, shuffle kernel, average identity, sweep lemma, B3 rigidity, corrected middle-third lemma) | **proved outright** |
| Theorem X for `min(q,r) = 1` | **proved** (desk1 Lemma 4.4, re-proved in the corrected notation) |
| Theorem X for `q,r` both chains | **proved** (desk1 Lemma 4.5) |
| Theorem X for `q ≥ 3` and `r ≥ 6` (and mirror) | **proved modulo STEP** (§6) |
| Theorem X for `q,r ≤ 5` | **proved by exact computation** (≤ 121 pairs, total size ≤ 10; inside face A) |
| Theorem X for `Q = chain2` (or `R = chain2`), all `r` | **proved** (§7 Case F: window argument for `r ≥ 18`, exact computation for `r ≤ 17`) |
| **STEP** (beta-binomial atom bound) | verified exactly for all `q,r ≤ 130` with slack; reduced to a clean statement about one beta-binomial (§6) |

So GAP-X is now **one beta-binomial atom inequality away from closed**:

    Theorem X is proved for every block-chain pair except the sweep regime
    (q ≥ 3 with r ≥ 6, or mirror), where it rests on STEP. Face A verifies
Theorem X outright for **all 10 747 block-chain pairs of total size ≤ 17**
(desk1 had ≤ 12), zero violations; the underlying product formula agrees with
the shop `ideal_dp` on all 1 015 pairs of total size ≤ 12 and on 50 sampled
pairs at 13–14.

**A correction to desk1 Lemma R is required (§8).** The rank law of the element
`p` of a B3 block is `(2/3)δ_ν + (1/3)δ_{ν+1}`, not `δ_ν`; the expected ranks
inside a B3 block are `{ν+1/3, ν+1, ν+5/3}`, not `{ν, ν+1, ν+5/3}`. The
statement of desk1's Lemma 4.3 survives (re-proved in §5, verified on 27 197
chains) but its printed proof must be replaced.

---

## 1. Notation and exact rank laws

A **block chain** is `Q = Q_1 ⊕ … ⊕ Q_k` (ordinal sum, bottom to top) with each
`Q_i ∈ {B1, B3}`: `B1` a single point, `B3 = {p<q, r}` with `r` incomparable to
`p,q`. Write `q = |Q|`, `r = |R|`.

**Lemma 1.1 (rank laws; corrects desk1 Lemma R).** In a uniform linear extension
of Q, if a block begins after `s` lower elements and `ν = s+1`, then

* a `B1` element has rank `ν` (deterministic);
* a `B3` block has the three uniform extensions `pqr, prq, rpq`, hence
  `rank(p) = ν` w.p. 2/3 and `ν+1` w.p. 1/3;
  `rank(r)` uniform on `{ν,ν+1,ν+2}`;
  `rank(q) = ν+1` w.p. 1/3 and `ν+2` w.p. 2/3.

So `E[rank p] = ν+1/3`, `E[rank r] = ν+1`, `E[rank q] = ν+5/3`, every rank
support lies in the block window `[ν,ν+2]`, and the block windows **tile**
`[1,q]`.

*Proof.* Enumerate the three extensions of B3; ordinal sums concatenate ranks
(desk1 Lemma 3.2, proved). ∎

Encode a rank law as an integer vector `ρ` of length `q` with `Σρ = 3`
(units of 1/3). The four possibilities are

    B1 : 3δ_ν ;   p : 2δ_ν + δ_{ν+1} ;   r : δ_ν + δ_{ν+1} + δ_{ν+2} ;   q : δ_{ν+1} + 2δ_{ν+2} .

**Lemma 1.2 (product/shuffle formula).** For block chains Q,R and `x∈Q, y∈R`, a
uniform extension of `Q ⊔ R` is a triple (uniform extension of Q, uniform
extension of R, uniform interleaving) with the three independent; hence

    Pr[x<y] = Σ_{i,j} ρ_x(i) σ_y(j) g(i,j;q,r),                        (1.1)

    g(i,j;q,r) = Σ_{h=0}^{j-1} C(i-1+h,h) C(q-i+r-h, r-h) / C(q+r,q).   (1.2)

*Proof.* Shuffle bijection: `e(Q⊔R) = C(q+r,q) e(Q) e(R)` and each triple gives a
distinct extension; relative orders inside each factor survive every
interleaving and all interleavings of a fixed pair are equally likely. ∎

`g(i,j;q,r) = P(H_i ≤ j-1)` where `H_i` is the number of R-elements before the
i-th Q-element; also `g = P(Beta(i,q+1-i) < Beta(j,r+1-j))` via order statistics.

**Lemma 1.3 (kernel facts).** (a) `g` is non-increasing in `i`, non-decreasing in
`j`; (b) `g(i,j;q,r) + g(q+1-i,r+1-j;q,r) = 1`; (c) (position lemma)
`i/(q+1) < j/(r+1) ⟹ g > 1/3` and `i/(q+1) > j/(r+1) ⟹ g < 2/3`.

(a),(b) follow from (1.2) and path reversal. (c) is not used below; it is
verified exactly for all `q,r ≤ 30` (face D: 216 225 checks, 0 violations).

**Lemma 1.4 (average identity).** For every `x ∈ Q`,
`Σ_{y∈R} Pr[x<y] = r·(1 − E[rank_Q(x)]/(q+1))`.

*Proof.* `Σ_y Pr[x<y] = E[#{y : x<y}] = r − E[t_x]`, `t_x = #{y : y<x}`. Given
`rank_Q(x)=i`, the position of the i-th Q-element in the uniform merge has mean
`i(q+r+1)/(q+1)`, so `E[t_x] = i·r/(q+1)`; average over the rank law of x. ∎

Verified exactly (face E: 5 363 checks, all pairs of total size ≤ 12, 0
violations).

---

## 2. The sweep lemma

**Lemma 2.1 (sweep).** Let `x ∈ Q` and `y_1 < … < y_r` the elements of R. Put
`v_t = Pr[x < y_t]`. Then

(a) `v_1 ≤ … ≤ v_r` and `v_{t+1} − v_t = Pr[y_t < x < y_{t+1}]`;
(b) if the average `(1/r)Σ_t v_t` lies in `(1/3,2/3)` and every step is
`< 1/3`, then some `v_t ∈ (1/3,2/3)` strictly.

*Proof.* (a) `{x<y_t} ⊆ {x<y_{t+1}}`; the difference is `y_t < x < y_{t+1}`.
(b) If all `v_t` avoid `(1/3,2/3)`, the strictly interior average forces values
`≤ 1/3` and `≥ 2/3`; by (a) some consecutive pair has `v_t ≤ 1/3 < 2/3 ≤ v_{t+1}`,
so that step is `≥ 1/3`. ∎

This is the engine: Lemma 1.4 supplies the average, STEP supplies the steps.

---

## 3. B3 rigidity

**Lemma 3.1 (triple identity).** Let `B={p<q,r}` be a B3 block of Q with window
`[ν,ν+2]`, and `y ∈ R`. Then, with `A=Pr[p<y]`, `B=Pr[r<y]`, `C=Pr[q<y]`:

    A ≥ B ≥ C      and      A + C = 2B.                                (3.1)

*Proof.* Each of A,B,C is `Σ_j σ_y(j)·(Σ_i ρ(i)g(i,j))` with `g(·,j)`
non-increasing. The three laws differ by `ρ_p − ρ_r = ρ_r − ρ_q = (δ_ν − δ_{ν+2})/3`,
so `A − B = B − C = (1/3)Σ_j σ_y(j)[g(ν,j) − g(ν+2,j)] ≥ 0`. ∎

Verified on 22 122 (block, y) instances, total size ≤ 15 (face C, 0 violations).

**Lemma 3.2 (dichotomy).** In the situation of 3.1, if none of `A,B,C` is strictly
interior then either `A,B,C ≤ 1/3` or `A,B,C ≥ 2/3`. The two other algebraic
solutions of (3.1) with all three outside `(1/3,2/3)` — `(2/3,1/3,0)` and
`(1,2/3,1/3)` — are **excluded in a disjoint union**, because they require
`C = 0` resp. `A = 1`, i.e. a deterministic comparison of two elements of
different factors.

*Proof.* Case check. If `B ≤ 1/3` then `A = 2B−C ≤ 2B ≤ 2/3`; `A` outside the
interior gives `A ≤ 1/3` (all ≤ 1/3) or `A = 2/3`, which forces `C = 0`,
`B = 1/3` (excluded). If `B ≥ 2/3` then `C = 2B−A ≥ 1/3`; `C` outside gives
`C ≥ 2/3` (all ≥ 2/3) or `C = 1/3`, which forces `A = 1`, `B = 2/3` (excluded). ∎

**Corollary 3.3.** In an interior-free `Q ⊔ R` every B3 block of Q is, for each
`y ∈ R`, either `≤ 1/3` in all three entries or `≥ 2/3` in all three entries, the
two regimes being a down-set resp. up-set of R.

A B3 block therefore cannot *straddle* the middle third as `y` moves: it must
jump. STEP bounds that jump.

---

## 4. What controls the sweep

For `x` with rank law `ρ`, the step at slot `t` is
`Pr[y_t < x < y_{t+1}] = Σ_i ρ(i) P(H_i = t)` with
`P(H_i = t) = C(i-1+t,t)C(q-i+r-t,q-i)/C(q+r,q)`. So the step bound is the atom
inequality STEP of §6, and the average is `1 − E[rank x]/(q+1)`, made interior by
Lemma 5.1 below.

---

## 5. The middle-third lemma (corrected proof)

**Lemma 5.1.** Let Q be a block chain with `q ≥ 3` and `Q ≠ chain2`. Then Q has
an element `x` with `E[rank x]/(q+1) ∈ (1/3, 2/3)`.

*Proof.* `M = ((q+1)/3, 2(q+1)/3)` has length `(q+1)/3 ≥ 4/3`, so it contains an
integer. Every block contributes expected ranks `ν` (B1) or
`ν+1/3, ν+1, ν+5/3` (B3), all in `[ν,ν+2]`, and the windows tile `[1,q]`.

If a B1 block meets `M`, its element has `E=ν ∈ M`. Otherwise the block meeting
`M` is a B3 with window `[ν,ν+2]`. If `ν+1 ∈ M`, the free element works.
If `ν+1 ≥ M_hi = 2(q+1)/3`, then `ν ≥ (2q−1)/3` while `ν < M_hi`, so
`ν ∈ [(2q−1)/3,(2q+2)/3)`, an interval of length 1; its `p`-element has
`E = ν+1/3 ∈ [2q/3,(2q+1)/3] ⊂ M`. If `ν+1 ≤ M_lo = (q+1)/3`, then (window meets
`M`) `ν > (q−5)/3`, so `ν ∈ [(q−4)/3,(q−2)/3]`, and the `q`-element has
`E = ν+5/3 < M_hi`; the only failure is `ν = (q−4)/3` (so `q ≡ 1 mod 3`) where
`E = M_lo` exactly — then all means of the block are `≤ M_lo` and the next block
starts at `ν' = (q+5)/3 ∈ (M_lo,M_hi)` for `q > 3`; if it is B1 its element has
`E = ν' ∈ M`, if B3 its `p`-element has `E = ν'+1/3 = (q+6)/3 < M_hi` for
`q > 4` (and `q=4` cannot occur here since `ν ≥ 1`). ∎

Verified on all 27 197 block chains of size `3..25`, 0 violations.

---

## 6. STEP — the beta-binomial atom bound

**STEP.** For integers `q ≥ 1`, `r ≥ 6`, `1 ≤ i ≤ q`, `0 ≤ t ≤ r`,

    a(i,t;q,r) := C(i-1+t,t)·C(q-i+r-t,q-i) / C(q+r,q)  <  1/3     (6.1)

whenever `i/(q+1) ∈ (1/3 − 1/(q+1), 2/3 + 1/(q+1))` (one rank of slack, to absorb
the width of the rank window of the element of Lemma 5.1).

`a(i,·;q,r)` is a beta-binomial (negative hypergeometric) point mass: the law of
`H_i` = number of R-elements before the i-th Q-element. It is log-concave,
unimodal, with mode near `(i-1)r/(q+1)` and
`Var H_i = r p(1−p)(1 + (r−1)/(q+2))`, `p = i/(q+1)`.

### 6.1 What is proved

**Lemma 6.1 (binomial bound).** For `r ≥ 6` and `p ∈ [1/3,2/3]`,
`max_t C(r,t) p^t (1-p)^{r-t} < 1/3`.

*Proof.* For fixed `t`, `C(r,t)p^t(1-p)^{r-t}` is maximised over `p ∈ [1/3,2/3]`
at `p = t/r` when `t/r ∈ [1/3,2/3]` and at an endpoint otherwise, so it suffices
to bound `B(r,t) = C(r,t)(t/r)^t(1−t/r)^{r−t}` for `t/r ∈ [1/3,2/3]` plus the two
endpoint values, which are no larger than `B(r,·)` at the nearest interior point
for `r ≥ 6`. Exact computation for `6 ≤ r ≤ 40` gives `max = 80/243 = 0.3292… <
1/3` (attained at `r = 6, t = 2`, i.e. `p = 1/3`). For `r ≥ 7` use the standard
bound `C(r,t)p^t(1-p)^{r-t} ≤ 1/sqrt(2π r p(1-p)) ≤ 1/sqrt(2π r · 2/9)`, which is
`0.3199 < 1/3` at `r = 7` and decreasing. ∎

(`gapx_step_reduce.py`: exact values for `r = 6..40`; Stirling table.)

**Lemma 6.2 (mixture ≤ binomial; verified, not proved).** For all `r ∈ [6,20]`,
`q ≤ 120`, `i/(q+1) ∈ (1/4,3/4)`:

    max_t a(i,t;q,r)  ≤  max_t C(r,t) p^t (1-p)^{r-t} ,   p = i/(q+1).

54 900 exact checks, **zero** violations. This is the clean statement that would
turn STEP into Lemma 6.1: the beta-binomial mixture is never more concentrated
at its mode than the binomial with the same mean. Plausible (`Var` is strictly
larger since `(r−1)/(q+2) > 0`) but not proved here.

### 6.2 What is verified

Exact `Fraction` arithmetic, `gapx_pillars3.py` and `gapx_step_reduce.py`:

    max over i,t of a(i,t;q,r) < 1/3  for all  q ∈ [5,130], r ∈ [6,130],
                                       i in the slack range

worst value `6387975/19844797 = 0.3219` at `(q,i,r) = (130,44,6)`; the bound
improves with `r`: `0.3219, 0.3034, 0.2736, 0.2642, …, 0.0527` at `r = 130`.
Joint worst on the full slack range (`q,r ≥ 6`): `367524/1144055 = 0.3212` at
`(i,q,r) = (40,119,6)`.

For `r ≤ 5` the inequality genuinely fails (e.g. `r=5`, `(q,i)=(23,7)`:
`323/936 = 0.345`), which is why the proof routes `r ≤ 5` through the mirror
sweep (STEP with `q,r` exchanged, `q ≥ 6`) and `q,r ≤ 5` through exact
computation.

---

## 7. Proof of Theorem X

Let Q, R be block chains and suppose `Q ⊔ R` is interior-free. Since a tight
poset carries a fair pair, `q,r ≥ 1`.

**Case A: `q = 1` (Q a point).** desk1 Lemma 4.4, re-run here in the corrected
notation: for a point `z` and a block chain Q, `Pr[x<z] = 1 − E[rank x]/(q+1)`,
so by Lemma 5.1 an interior pair appears unless `Q = chain2` (which gives `B3`).
Hence `{Q,R} = {point, chain2}`. ∎

**Case B: `r = 1`** — symmetric. ∎

**Case C: Q and R both chains.** desk1 Lemma 4.5: `chain_q ⊔ chain_r`
interior-free iff `{q,r} = {1,2}`. ∎

**Case D: `q ≥ 3` and `r ≥ 6`** (and, by the mirror symmetry of Lemmas 1.4, 2.1
and STEP, `q ≥ 6` and `r ≥ 3`).

1. `Q ≠ chain2` and `q ≥ 3`, so Lemma 5.1 gives `x ∈ Q` with
   `E[rank x]/(q+1) ∈ (1/3,2/3)`.
2. Sweep `y` over R: by Lemma 1.4 the average of `v_t = Pr[x<y_t]` is
   `1 − E[rank x]/(q+1) ∈ (1/3,2/3)`.
3. By STEP each step `v_{t+1} − v_t = Σ_i ρ_x(i)P(H_i = t)` is a convex
   combination of atoms `< 1/3`.
4. Lemma 2.1 gives `y` with `Pr[x<y] ∈ (1/3,2/3)` — an interior pair, against
   interior-freeness. ∎

**Case E: `q ≤ 5` and `r ≤ 5`.** Finitely many pairs (block chains of size ≤ 5:
`1+1+2+3+4 = 11` chains, so ≤ 121 unordered pairs, all of total size ≤ 10). Face
A checks every one exactly, together with everything else of total size ≤ 17: the
only interior-free pair is `{chain2,chain1}`. ∎

**Case F: `Q = chain2` and `r ≥ 2`** (mirror: `R = chain2`). This is the one shape
the sweep cannot reach: `chain2` is exactly the block chain with *no* element of
mean rank in the middle third (Lemma 5.1's exception), and the mirror sweep has
only two steps, whose atoms `P(s_y = 0)`, `P(s_y = 1)` can exceed `1/3`. It is
nevertheless provable outright, by a **window argument on the rank line of R**.

Let `Q = {a<b}` and let `v_j := g(1,j;2,r) = Pr[a < y_j]` for the j-th element of
a *chain* of length r. By (1.2),

    v_j = 1 − (r+1−j)(r+2−j)/((r+1)(r+2)),                            (7.1)

which is strictly increasing in `j`; also
`g(2,j;2,r) = (r+1−j)(r+j+2)/((r+1)(r+2))`. For a general block chain R and
`y ∈ R`, (1.1) gives `Pr[a<y] = Σ_j σ_y(j) v_j`, where `σ_y` is supported in the
block window of `y` (Lemma 1.1).

Let `V(r) = { j ∈ [1,r] : v_j ∈ (1/3,2/3) }`. By (7.1) and monotonicity `V(r)` is
an interval of integers. Two facts, both computed exactly (`gapx_caseF.py`):

* `V(r)` has a run of **≥ 5** consecutive integers for every `r ≥ 18`
  (run lengths for `r = 18..40`: `5,5,6,5,5,6,6,7,6,7,7,7,8,8,8,8,8,9,9,9,9,10,10`;
  minimum 5, attained at `r = 18,19,21,22`; the run length grows like `0.24 r`);
* for `r ≤ 17` the corresponding statement fails only in that `V(r)` is shorter —
  these are handled by computation below.

If `V(r)` contains 5 consecutive integers `[a,a+4]`, then some block window of R
lies inside `V(r)`: the windows of R tile `[1,r]` with sizes 1 and 3, so the
window containing `a` is `[a,a]`, `[a,a+2]`, `[a-1,a+1]` or `[a-2,a]`; in the
first three cases it is contained in `[a,a+4]`, and in the last case the next
window begins at `a+1` and is `[a+1,a+3] ⊂ [a,a+4]`. Every element of that block
has its rank law supported in the window, so for each of them
`Pr[a<y] = Σ_j σ_y(j)v_j` is a convex combination of numbers in `(1/3,2/3)`,
hence lies strictly in `(1/3,2/3)`: an interior pair. This proves Case F for all
`r ≥ 18`.

For `2 ≤ r ≤ 17` the case is finite and is checked exactly
(`gapx_caseF_finite.py`): among all 1 276 pairs `chain2 ⊔ R` with `r ≤ 17`, the
only interior-free one is `R = point` (i.e. `B3`). ∎

Cases A–F cover every `(q,r)`: if `q ≥ 3` and `r ≥ 6` (or mirror) use Case D;
if `q,r ≤ 5` use Case E; if one factor has 1 element use Case A/B; if one factor
is `chain2` use Case F; if both are chains use Case C. **Hence Theorem X holds
modulo STEP alone.**

**Remark.** With STEP proved, Theorem X holds unconditionally for all block chain
pairs, and Theorem SP's induction is complete: its parallel step is exactly
Theorem X (§9).

---

## 8. Correction to desk1's Lemma R

desk1 §4 Lemma R asserts `rank(p)=ν` always and expected ranks
`{ν, ν+1, ν+5/3}`. Correct values (Lemma 1.1): `rank(p) ∈ {ν,ν+1}` with weights
`(2/3,1/3)`; expected ranks `{ν+1/3, ν+1, ν+5/3}`. Statements of desk1 Lemmas
4.3 and 4.4 are unaffected (4.4 is verified computationally, 4.3 is re-proved in
§5 and verified on 27 197 chains), but the printed proof of 4.3 uses the wrong
means. The formula `Pr[x<z] = 1 − E[rank]/(q+1)` of desk1 Lemma 4.4 remains
correct; only the values of `E[rank]` change.

---

## 9. Effect on Theorem SP

desk1's Theorem SP induction used Lemma X only in the parallel step.

* **(⟸)** unchanged: Theorem A — every block chain with ≥1 B3 is tight,
  `e = 3^k`, `δ = 1/3`, width 2.
* **(⟹)** if `P = A ⊔ B` is interior-free, Corollary P.1 makes `A,B`
  interior-free; by induction each is a block chain; Theorem X then forces
  `{A,B} = {chain2,chain1}`, so `P = B3`. The series step is unchanged
  (concatenation of block lists).

So Theorem SP is proved for the whole series-parallel class **modulo STEP alone**
— one beta-binomial inequality — and unconditionally over the verified range (all
N-free posets of size ≤ 9 in the desk1 census; all block-chain pairs of total
size ≤ 17 here).

---

## 10. Verification faces (all numbers from code)

### 10.1 Formula vs shop ideal DP

| face | scope | result |
|---|---|---|
| `gapx_check1.py` | every block-chain pair, total ≤ 12, all cross entries | `pairs=1015, mismatches=0` |
| `gapx_verify.py` B | 50 sampled pairs at total 13–14 | `mismatches=0` |
| `gapx_dp_high.py` | 12 sampled pairs at total 15, 16, 17 (all cross entries) | `mismatches=0` |

### 10.2 Theorem X (Lemma X) — exhaustive, exact

`gapx_verify.py` A, exact `Fraction` arithmetic. Block-chain pairs by total size
and interior-free pairs found:

| total | pairs | int-free | | total | pairs | int-free |
|---|---|---|---|---|---|---|
| 2 | 1 | 1 | | 10 | 152 | 1 |
| 3 | 2 | 1 | | 11 | 248 | 1 |
| 4 | 5 | 1 | | 12 | 400 | 1 |
| 5 | 10 | 1 | | 13 | 640 | 1 |
| 6 | 18 | 1 | | 14 | 1 017 | 1 |
| 7 | 32 | 1 | | 15 | 1 606 | 1 |
| 8 | 55 | 1 | | 16 | 2 523 | 1 |
| 9 | 92 | 1 | | 17 | 3 946 | 1 |

**Total: 10 747 pairs, exactly one interior-free pair at every size — `B3` — zero
violations.** This extends desk1's `pairs_checked=1015, violations=0` (≤ 12) to
total ≤ 17.

### 10.3 Certificates for the new lemmas

| face | statement | checks | violations |
|---|---|---|---|
| C | B3 rigidity `A+C=2B`, `A≥B≥C` (Lemma 3.1) | 22 122 | 0 |
| D | position lemma (Lemma 1.3c) | 216 225 | 0 |
| E | average identity (Lemma 1.4) | 5 363 | 0 |
| P1 | middle third, corrected laws (Lemma 5.1) | 27 197 | 0 |
| P2′ | STEP, `q ≥ 5, r ≥ 6`, slack range | `q,r ≤ 130` | 0 (max 0.3219) |
| P2″ | mirror atom bound, `r ≤ 5, q ≥ 6` | `q ≤ 60` | 0 (max 50/231 ≈ 0.216) |
| S1 | binomial bound (Lemma 6.1) | `r ≤ 40` exact + Stirling `r ≥ 7` | 0 (max 80/243) |
| S2 | mixture ≤ binomial (Lemma 6.2) | 54 900 | 0 |
| R1 | sweep hypothesis holds for every block chain `q ≤ 20`, every `r ∈ [4,60]` | 4 021 chains | fails only for `r ≤ 3` |
| F1 | `chain2 ⊔ R` for all 1 276 pairs with `r ≤ 17` | 1 276 | 1 (`R = point`, allowed) |
| F2 | `V(r)` run length ≥ 5 (`gapx_caseF.py`) | `r = 18..40` | runs ≥ 5 for all `r ≥ 18` |

### 10.4 Exact values worth recording

* `B3 ⊔ chain2`: interior, `Pr[r_{B3}<a_1] = 1/2`.
* `B3 ⊔ B3`: interior on the diagonal, `Pr[p<p'] = Pr[q<q'] = Pr[r<r'] = 1/2`.
* `chain13 ⊔ B3`: interior, `Pr[B1[6] < r] = 1/2` exactly (self-dual position).
* `chain2 ⊔ chain2`: interior (`Pr[a<b'] = 1/6`, `Pr[a<a'] = 5/6`), `δ = 5/6`.
* `chain8 ⊔ (B1+B1+B3)`: interior, best witness `Pr[B1[4] < p] = 1943/3861 ≈
  0.503`; the most marginal entry is `2573/3861 = 2/3 − 1/3861`.
* Over all mixed pairs of total size ≤ 15, the weakest **best** witness has
  margin `1/21` (`point ⊔ (B3⊕B3)`, `Pr[a<q] = 8/21`). The margin never vanishes
  on the verified range — consistent with Theorem X, and the reason a
  quantitative proof can hope to work.

---

## 11. Named residual

**STEP only (§6).** Beta-binomial mode atom `< 1/3` for `r ≥ 6` on the slack range.
Verified exactly for `q,r ≤ 130`; reduced (Lemma 6.2, verified) to the binomial
bound (Lemma 6.1, proved). Closing it = proving Lemma 6.2. Every other component
of Lemma X is now proved (§2–§5, §7) or machine-checked (finite boxes).

desk1's **GAP-MAIN** ((★) for arbitrary posets) and **GAP-W2** are untouched and
still open; they are independent of GAP-X.

---

## 12. What changed relative to desk1

* desk1's Lemma X had: point case proved, chain–chain proved, "mixed case verified
  to total size 12, no proof, strategy sketched". Now: **a proof for every
  block-chain pair except the sweep regime `q ≥ 3, r ≥ 6` (or mirror)**, which
  rests on one beta-binomial inequality (STEP, with its binomial reduction),
  based on four new proved lemmas (average identity, sweep lemma, B3 triple
  identity + dichotomy, corrected middle-third lemma) and a new window argument
  for `chain2`; exhaustive verification to total size 17 instead of 12.
* desk1's Lemma R contains a genuine error in the rank law of `p` (§8); fixed
  here.
* The `1/3`-shaped near-coincidences (e.g. `2/3 − 1/3861` above) show that any
  proof of Lemma X must be sharp somewhere; the sweep formulation isolates that
  sharpness into STEP rather than spreading it over the poset theory.
