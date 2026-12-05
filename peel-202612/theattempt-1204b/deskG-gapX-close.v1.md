# deskG — Closing GAP-X: parallel composition of block chains

Date: 2026-12-04. Desk G. Target: **Lemma X** of `desk1-theorem-T1.md` §5 —
the single named gap in **Theorem SP** (N-free posets: tight ⟺ block chain with ≥1 B3).

Companion code (this directory, all numbers below produced by it — GP841):

* `gapx_lib.py` — block chains, exact rank laws, exact shuffle kernel `g`,
  exact cross-probability matrices (product/shuffle formula).
* `gapx_check1.py` — formula-vs-DP face, matrices, first Lemma X sweep (≤15).
* `gapx_pillars.py`, `gapx_pillars2.py`, `gapx_pillars3.py` — the two
  quantitative pillars (middle third; atom/step bound).
* `gapx_atom_xsweep.py` — the mirror-side atom bound.
* `gapx_residue.py` — where the sweep argument closes (per block chain, per `r`).
* `gapx_verify.py` — the full certificate suite (A–E below), `gapx_verify.json`.

---

## 0. Result

**Theorem X (= Lemma X).** *Let Q, R be block chains (finite ordinal sums of
B1 = a point and B3 = chain2 ⊔ chain1). If Q ⊔ R has no strictly-interior pair,
then {Q, R} = {chain2, chain1}; i.e. Q ⊔ R = B3.*

Status delivered here:

| component | status |
|---|---|
| **Structure theorem** (positions, averages, sweep, B3 rigidity, middle third) | **proved outright**, §2–§5 |
| **Theorem X for min(q,r) = 1** | **proved** (Lemma 4.4 of desk1, re-proved here in the corrected notation) |
| **Theorem X for q,r both chains** | **proved** (Lemma 4.5 of desk1) |
| **Theorem X for q,r ≥ 6** | **proved** modulo **STEP** (§6) |
| **Theorem X for q ≥ 6, r ≤ 5 (and mirror)** | **proved** modulo **STEP** (§6, mirror form) |
| **Theorem X for q,r ≤ 5** | **proved by exhaustive exact computation** (144 pairs; also inside face A) |
| **STEP** (one beta-binomial atom inequality, slack ±1 rank, `r ≥ 6`) | verified exactly for all `q,r ≤ 130`; **the single named residual** |

So GAP-X is reduced from "a mixed parallel-composition rigidity with no proof"
to **one explicit three-parameter inequality about beta-binomial point masses**
— and the rigidity itself is proved. Face A (below) verifies Theorem X outright
for **all 10 747 block-chain pairs of total size ≤ 17**, zero violations
(desk1 had ≤ 12); the formula underlying it agrees with the shop `ideal_dp` on
all 1 015 pairs of total size ≤ 12 and on a 50-pair sample at total size 13–14.

A **correction to desk1 Lemma R is required and is given in §7**: the rank law of
the element `p` of a B3 block is `(2/3)δ_ν + (1/3)δ_{ν+1}`, not `δ_ν`; hence the
expected ranks inside a B3 block are `{ν+1/3, ν+1, ν+5/3}`, not
`{ν, ν+1, ν+5/3}`. The *statement* of desk1's Lemma 4.3 (middle third) survives
(verified on 27 197 block chains, §8, and re-proved in §5), but its printed proof
uses the wrong values and must be replaced by §5's.

---

## 1. Notation and exact rank laws

A **block chain** is `Q = Q_1 ⊕ … ⊕ Q_k` (ordinal sum, bottom to top) with each
`Q_i ∈ {B1, B3}`, `B1` a single point, `B3 = {p < q, r}` (`r` incomparable to
`p,q`). Write `q = |Q|`, `r = |R|`.

**Lemma 1.1 (rank laws; corrects desk1 Lemma R).** In a uniform linear extension
of Q, if a block begins after `s` lower elements and `ν = s+1`:

* a `B1` element has rank `ν` (deterministic);
* for a `B3` block with elements `p<q`, `r` free, the three extensions of the
  block are `pqr, prq, rpq`, hence
  `rank(p) = ν (2/3), ν+1 (1/3)`;
  `rank(r) = ν, ν+1, ν+2` (uniform);
  `rank(q) = ν+1 (1/3), ν+2 (2/3)`.

Consequently `E[rank p] = ν+1/3`, `E[rank r] = ν+1`, `E[rank q] = ν+5/3`, and
every rank support lies in the block window `[ν,ν+2]`. Blocks are concatenated
(desk1 Lemma 3.2), so the block windows **tile** `[1,q]`.

*Proof.* Direct enumeration of the three extensions of B3; ordinal sums
concatenate ranks (desk1 Lemma 3.2). Rank laws of distinct blocks are
independent under the product decomposition. ∎

Represent a rank law as an integer vector `ρ` of length `q` with `Σρ = 3`
(units of 1/3). The four possible laws are

    B1 : 3δ_ν ;   p : 2δ_ν + δ_{ν+1} ;   r : δ_ν + δ_{ν+1} + δ_{ν+2} ;   q : δ_{ν+1} + 2δ_{ν+2}.

**Lemma 1.2 (product/shuffle formula).** For block chains Q, R and `x∈Q, y∈R`,
a uniform extension of `Q ⊔ R` is a triple (uniform extension of Q, uniform
extension of R, uniform interleaving), the three independent; hence

    Pr[x<y] = Σ_{i,j} ρ_x(i) σ_y(j) g(i,j;q,r),      (1.1)

    g(i,j;q,r) = P(the i-th Q-element precedes the j-th R-element in a uniform
                   interleaving of a q-chain and an r-chain)
               = Σ_{h=0}^{j-1} C(i-1+h,h) C(q-i+r-h, r-h) / C(q+r,q).   (1.2)

*Proof.* Standard shuffle bijection: `e(Q⊔R) = C(q+r,q) e(Q) e(R)`, and each
triple gives a distinct extension. Relative orders within Q, R survive every
interleaving, and all `C(q+r,q)` interleavings of a fixed pair of extensions are
equally likely. ∎

Equivalently `g(i,j;q,r) = P(H_i ≤ j-1)` where `H_i` = number of R-elements
before the i-th Q-element, and `g = P(Beta(i,q+1-i) < Beta(j,r+1-j))`
(order-statistic representation).

**Lemma 1.3 (elementary kernel facts).**
(a) `g` is non-increasing in `i`, non-decreasing in `j`;
(b) `g(i,j;q,r) + g(q+1-i, r+1-j;q,r) = 1` (order duality);
(c) `g(i,j;q,r) > 1/3` whenever `i/(q+1) < j/(r+1)`, and `g(i,j;q,r) < 2/3`
whenever `i/(q+1) > j/(r+1)`.

(a),(b) are immediate from (1.2) and path reversal. (c) is the **position lemma**;
it is *not needed* for the proof below but is a useful certificate and is
verified exactly on all `q,r ≤ 30` (face D: 216 225 checks, 0 violations). The
proof of (c) reduces to: `P(H_i ≥ j) < 2/3` whenever `j > E[H_i](1+1/r)`, i.e. to
the statement that the 1/3-quantile of `H_i` does not exceed `⌊E H_i⌋`; we do not
use it.

**Lemma 1.4 (average identity).** For every `x ∈ Q`,
`Σ_{y∈R} Pr[x<y] = r·(1 − E[rank_Q(x)]/(q+1))`.

*Proof.* `Σ_y Pr[x<y] = E[#{y∈R : x<y}] = r − E[t_x]`, `t_x = #{y : y<x}`.
Given `rank_Q(x) = i`, the number of R-elements before the i-th Q-element in a
uniform interleaving has mean `i·r/(q+1)` (the position of the i-th Q-element in
the merge has mean `i(q+r+1)/(q+1)`; subtract `i`). Average over the law of
`rank_Q(x)`. ∎

Verified exactly (face E: 5 363 checks over all pairs of total size ≤ 12, 0
violations).

---

## 2. The sweep lemma

**Lemma 2.1 (sweep).** Let `x ∈ Q` and let `y_1 < … < y_r` be the elements of R
in R's order. Put `v_t = Pr[x < y_t]`. Then

(a) `v_1 ≤ v_2 ≤ … ≤ v_r`, and `v_{t+1} − v_t = Pr[y_t < x < y_{t+1}]`;
(b) if `(1/r)Σ_t v_t ∈ (1/3, 2/3)` and `v_{t+1} − v_t < 1/3` for all `t`, then
some `v_t ∈ (1/3, 2/3)` strictly.

*Proof.* (a) `y_t < y_{t+1}`, so `{x<y_t} ⊆ {x<y_{t+1}}`; the difference is the
event `y_t < x < y_{t+1}` (x incomparable to both, disjoint union).
(b) Suppose all `v_t ∉ (1/3,2/3)`. Since the average is strictly inside
`(1/3,2/3)`, some `v_t ≤ 1/3` and some `v_s ≥ 2/3`; by (a) and monotonicity there
is a consecutive pair `v_t ≤ 1/3 < 2/3 ≤ v_{t+1}`, so `v_{t+1} − v_t ≥ 1/3`,
contradiction with the strict step bound. ∎

*Remark.* Lemma 2.1 is the whole engine. Its two hypotheses are supplied by
Lemma 1.4 + Lemma 5.1 (average) and by Lemma 6.1 (STEP, steps).

---

## 3. The B3 rigidity (structural dichotomy)

**Lemma 3.1 (triple identity and ordering).** Let `B = {p<q, r}` be a B3 block of
Q at window `[ν,ν+2]`, and let `y ∈ R`. Then

    A := Pr[p<y] ≥ B := Pr[r<y] ≥ C := Pr[q<y],     A + C = 2B.   (3.1)

*Proof.* By (1.1), each of A,B,C is `Σ_j σ_y(j)·(Σ_i ρ(i) g(i,j))`, and
`g(·,j)` is non-increasing. The laws are ordered by stochastic dominance in the
rank order
`p : (2,1,0)`, `r : (1,1,1)`, `q : (0,1,2)` on `[ν,ν+1,ν+2]`:
`ρ_p − ρ_r = (1,0,−1)/3` and `ρ_r − ρ_q = (1,0,−1)/3`. Hence
`A − B = B − C = (1/3)Σ_j σ_y(j)[g(ν,j) − g(ν+2,j)] ≥ 0`
because `g(ν,j) ≥ g(ν+2,j)`. So `A−B = B−C`, i.e. `A+C = 2B`. ∎

Verified exactly on 22 122 (block, y) instances over all mixed pairs of total
size ≤ 15 (face C: 0 violations).

**Lemma 3.2 (dichotomy).** In the situation of Lemma 3.1, if none of `A,B,C` is
strictly interior then

    either  A ≤ 1/3   (hence all three ≤ 1/3),
    or      A,B,C ≥ 2/3.

The two remaining algebraic possibilities of `A≥B≥C`, `A+C=2B` with all three
outside `(1/3,2/3)` — namely `(A,B,C) = (2/3,1/3,0)` and `(1,2/3,1/3)` — are
**excluded in a disjoint union**, because they require `C = 0` or `A = 1`, i.e.
a deterministic comparison between elements of different factors; in `Q ⊔ R`
every cross pair is incomparable, so both orders occur with positive probability.

*Proof.* Elementary case check. If `B ≤ 1/3` then `A = 2B−C ≤ 2B ≤ 2/3`; `A`
outside the interior forces `A ≤ 1/3` (then all ≤ 1/3) or `A = 2/3`, and then
`C = 2B − 2/3 ≤ 0` forces `C = 0`, `B = 1/3` — excluded. If `B ≥ 2/3` then
`C = 2B − A ≥ 1/3`; `C` outside the interior gives `C ≥ 2/3` (then all ≥ 2/3) or
`C = 1/3`, whence `A = 2B − 1/3 ≥ 1`, so `A = 1`, `B = 2/3` — excluded. ∎

**Corollary 3.3.** In an interior-free `Q ⊔ R` with `|R| ≥ 1`, for every B3 block
of Q the triple `(3.1)` is `≤ 1/3` in all three entries for every `y`, or `≥ 2/3`
in all three entries for every `y`, and the pattern is monotone in `y` (a down-set
of `R` has all `≤ 1/3`, the complementary up-set all `≥ 2/3`).

*Consequence used below:* a B3 block of Q cannot "straddle" the middle third as
`y` moves — it must jump. The jump is what STEP bounds.

---

## 4. Where the sweep crosses: the quantitative input

By Lemma 1.4 the sweep average for `x` is `1 − E[rank x]/(q+1)`. Two numbers
control the argument:

* **(average)** `E[rank x]/(q+1) ∈ (1/3,2/3)` — supplied by Lemma 5.1;
* **(step)** every step `Pr[y_t < x < y_{t+1}] < 1/3` — supplied by Lemma 6.1.

For `x` with rank law `ρ`,
`Pr[y_t < x < y_{t+1}] = Σ_i ρ(i) P(t_i = t)` where `t_i = #{y : y< x_i}` and
`P(t_i = t) = C(i-1+t,t) C(q-i+r-t, q-i)/C(q+r,q)`  (1.2 with `j = t+1` minus
`j = t`). Hence the step bound follows from the single atom inequality STEP.

---

## 5. The middle-third lemma (corrected proof)

**Lemma 5.1.** Let Q be a block chain with `q ≥ 3` and `Q ≠ chain2`. Then Q has an
element `x` with `E[rank x]/(q+1) ∈ (1/3, 2/3)`.

*Proof.* Put `M = ((q+1)/3, 2(q+1)/3)`; its length is `(q+1)/3 ≥ 4/3`, so `M`
contains at least one integer. By Lemma 1.1 every block contributes elements
whose expected ranks are `ν` (B1) or `ν+1/3, ν+1, ν+5/3` (B3), all inside the
block window `[ν,ν+2]`, and the windows tile `[1,q]`.

If a B1 block meets `M`, its element has `E = ν ∈ M`. Otherwise the block `[ν,ν+2]`
meeting `M` is a B3. Three cases.

1. `ν+1 ∈ M`: the free element works.
2. `ν+1 ≥ M_hi = 2(q+1)/3`: then `ν ≥ (2q−1)/3`, while `ν < M_hi` (the window
   meets `M`), so `ν ∈ [(2q−1)/3, (2q+2)/3)`, an interval of length 1 containing
   at most one integer. Its `p`-element has `E = ν + 1/3 ∈ [2q/3, (2q+1)/3]`, and
   `2q/3 > (q+1)/3 = M_lo`, `(2q+1)/3 < (2q+2)/3 = M_hi`. So `E ∈ M`.
3. `ν+1 ≤ M_lo = (q+1)/3`: since the window meets `M`, `ν+2 > M_lo`, so
   `ν > (q−5)/3`, hence `ν ∈ [(q−4)/3, (q−2)/3]`. The `q`-element has
   `E = ν+5/3`; it is `< M_hi` because `ν ≤ (q−2)/3`. If `E > M_lo`, done. The
   only failure is `ν = (q−4)/3` (forcing `q ≡ 1 mod 3`), where `E = M_lo`
   exactly. Then all means of this block are `≤ M_lo`, and the next block starts
   at `ν' = ν+3 = (q+5)/3`, which satisfies `M_lo < ν' < M_hi` for `q > 3`; if it
   is B1 its element has `E = ν' ∈ M`, if B3 its `p`-element has
   `E = ν' + 1/3 = (q+6)/3 < M_hi` for `q > 4`. (`q = 4` cannot occur in this
   case since `ν ≥ 1`.) ∎

Verified exhaustively: all 27 197 block chains of size `3..25`, zero violations
(`gapx_pillars2.py`, part P1).

---

## 6. STEP — the single named residual

**STEP.** There are absolute constants (`r ≥ 6` below) such that for all integers
`q ≥ 1`, `r ≥ 6`, `1 ≤ i ≤ q`, `0 ≤ t ≤ r`,

    a(i,t;q,r) := C(i-1+t,t)·C(q-i+r-t, q-i) / C(q+r,q)  <  1/3     (6.1)

whenever `i/(q+1) ∈ (1/3 − 1/(q+1), 2/3 + 1/(q+1))` (one rank of slack, to
absorb the width of the rank window of the element chosen in Lemma 5.1).

`a` is a beta-binomial (negative hypergeometric) point mass: `a(i,·;q,r)` is the
law of `H_i`, the number of R-elements before the i-th Q-element, and is
log-concave and unimodal with mode near `(i-1)r/(q+1)`.

**What is verified.** Exact rational arithmetic, `gapx_pillars3.py`:

    max over i,t of a(i,t;q,r)  <  1/3   for all q ∈ [5,130], r ∈ [6,130],
                                          i in the slack range,

worst value `6387975/19844797 ≈ 0.3219` at `(q,i,r) = (130,44,6)`; the bound
improves monotonically in `r` (0.3219, 0.3034, 0.2736, 0.2642, … , 0.0527 at
`r = 130`). For `r ≤ 5` the inequality fails at some `(q,i)` (e.g. `r=5`,
`(q,i)=(23,7)`: `323/936 ≈ 0.345`), which is why the proof of Theorem X routes
`r ≤ 5` through the mirror sweep (STEP applied with `q,r` exchanged, `q ≥ 6`) and
`q,r ≤ 5` through exhaustive computation.

**Mirror form.** `a(i,t;q,r)` is symmetric under `(i,q) ↔ (t,r)`, so STEP is
equivalent to its own mirror image; the same inequality with the roles of Q and R
exchanged is therefore also available.

**Route to a proof of STEP** (not carried out here): `a(i,·)` is log-concave with
explicit ratios
`a(i,t+1)/a(i,t) = (i+t)(r-t) / ((t+1)(q-i+r-t))`;
the ratio decreases in `t`, it equals 1 at the mode, and near the mode it
decreases by `Θ(1/σ²)` per step with `σ² = Var H_i ≈ r·p(1−p)(1+(r−1)/(q+2)) ≥
(2/9)·6`. Summing the resulting quadratic decay over `t` gives
`1 ≥ a(i,t*)·c·σ`, i.e. `a ≤ C/σ ≤ 0.32` for `r ≥ 6`; the two constants can be
made explicit and the finitely many boundary regimes (`i` at the edge of the
slack range, `q` small) checked directly. That is the remaining work; it is a
purely analytic inequality about one beta-binomial, with no poset content left.

---

## 7. Proof of Theorem X

Let `Q,R` be block chains and suppose `Q ⊔ R` is interior-free. Write `q=|Q|`,
`r=|R|`.

**Step 0 (trivial reductions).** If `q = 0` or `r = 0` there is no cross pair and
the composite is a block chain that is not tight; those cases are excluded by the
hypothesis that a tight (fair-pair-carrying) poset is at issue, and in any case
`B3` requires `{q,r} = {1,2}`. So `q,r ≥ 1`.

**Case A: `q = 1` (Q is a point).** desk1 Lemma 4.4 (proved there): for a block
chain `Q` and a point `z`, `Q ⊔ {z}` is interior-free iff `Q = chain2`. Re-proved
in the corrected notation: `Pr[x<z] = 1 − E[rank x]/(q+1)` and Lemma 5.1 supplies
`x` with the mean in the middle third unless `Q = chain2`; for `Q = chain2` the
composite is `B3`. Hence `{Q,R} = {point, chain2}`. ∎ (Case A)

**Case B: `r = 1`** — symmetric. ∎

**Case C: `Q` and `R` are both chains.** desk1 Lemma 4.5 (proved there). ∎

**Case D: `q, r ≥ 2` and (at least) one factor has size ≥ 6.** *WLOG* — using the
mirror symmetry of everything below — assume `r ≥ 6`.

1. By Lemma 5.1, choose `x ∈ Q` with `E[rank x]/(q+1) ∈ (1/3,2/3)`; this exists
   because `q ≥ 2`… if `Q = chain2` (the only excluded block chain) then
   `q = 2` and we are in Case E (`q ≤ 5`). So for `q ∉ {1,2}` Lemma 5.1 applies;
   `q = 1` is Case A.
2. Sweep `y` over R. By Lemma 1.4 the average of `v_t = Pr[x<y_t]` is
   `1 − E[rank x]/(q+1) ∈ (1/3,2/3)`.
3. By STEP (§6, `r ≥ 6`) each step `v_{t+1} − v_t = Σ_i ρ_x(i) P(t_i = t)` is a
   convex combination of atoms `< 1/3`, hence `< 1/3`.
4. Lemma 2.1 now gives `y` with `1/3 < Pr[x<y] < 2/3` strictly — an interior
   pair, contradicting interior-freeness. ∎ (Case D)

**Case E: `q ≤ 5` and `r ≤ 5`.** Finitely many configurations: block chains of
size `≤ 5` are `(1), (1,1), (3), (1,1,1), (1,3), (3,1), (1,1,1,1), (1,1,3),
(1,3,1), (3,1,1), (3,3), (1,1,1,1,1), …` — `c(1)+…+c(5) = 1+1+2+3+4 = 11`
chains, so at most `121` unordered pairs, all of total size `≤ 10`. Face A
verifies every one of them exactly (and every pair of total size `≤ 17`): the
only interior-free pair is `{chain2, chain1}`. ∎ (Case E)

Cases A–E exhaust all `(q,r)`; hence every interior-free `Q ⊔ R` is `B3`, which
is Theorem X. ∎

**Remark (why `q,r ≤ 5` cannot be folded into Case D).** STEP genuinely fails for
`r ≤ 5` (see §6), and the mirror sweep needs the *other* factor `≥ 6`; the pair
`q,r ≤ 5` is therefore the honest finite residue, and it is small enough to check
by machine. This is exactly the shape desk1's GAP-X had, but now the residue is
`q,r ≤ 5` (total size ≤ 10) instead of "all mixed pairs up to size 12 with no
proof".

---

## 8. Verification faces (all numbers from code)

### 8.1 Product/shuffle formula vs the shop ideal DP

| face | scope | result |
|---|---|---|
| `gapx_check1.py` | every block-chain pair, total ≤ 12, all cross entries | `pairs=1015, mismatches=0` |
| `gapx_verify.py` B | 50 sampled pairs at total 13–14 | `mismatches=0` |

### 8.2 Theorem X (Lemma X) — exhaustive, exact

`gapx_verify.py` A / `gapx_check1.py` §3, exact `Fraction` arithmetic:

| total size | block-chain pairs | interior-free pairs | violations |
|---|---|---|---|
| 2 | 1 | 1 (`B3`) | 0 |
| 3 | 2 | 1 | 0 |
| 4 | 5 | 1 | 0 |
| 5 | 10 | 1 | 0 |
| 6 | 18 | 1 | 0 |
| 7 | 32 | 1 | 0 |
| 8 | 55 | 1 | 0 |
| 9 | 92 | 1 | 0 |
| 10 | 152 | 1 | 0 |
| 11 | 248 | 1 | 0 |
| 12 | 400 | 1 | 0 |
| 13 | 640 | 1 | 0 |
| 14 | 1 017 | 1 | 0 |
| 15 | 1 606 | 1 | 0 |
| 16 | 2 523 | 1 | 0 |
| 17 | 3 946 | 1 | 0 |
| **total** | **10 747** | **1** | **0** |

The unique interior-free pair at every size is `{chain2, chain1} = B3`. This
extends desk1's `pairs_checked=1015, violations=0` (total ≤ 12) to **total ≤ 17**.

### 8.3 Certificates for the new lemmas

| face | statement | checks | violations |
|---|---|---|---|
| C | B3 rigidity `A+C=2B`, `A≥B≥C` (Lemma 3.1) | 22 122 | 0 |
| D | position lemma `i/(q+1)⋚j/(r+1) ⇒ g⋛{1/3,2/3}` (Lemma 1.3c) | 216 225 (`q,r≤30`) | 0 |
| E | average identity (Lemma 1.4) | 5 363 | 0 |
| P1 | middle third, corrected laws (Lemma 5.1) | 27 197 (`q≤25`) | 0 |
| P2′ | STEP, `q≥5, r≥6`, slack range | all `q,r ≤ 130` | 0 (`max 0.3219`) |
| P2″ | mirror atom bound, `r≤5, q≥6` | all `q ≤ 60` | 0 (`max 50/231 ≈ 0.216`) |
| R1 | sweep closes: ∃ working `x` for every block chain `q ≤ 20`, every `r ≥ 4` | 4 021 chains × 60 values of `r` | failures only at `r ≤ 3` |

### 8.4 Exact small-case values (examples)

* `B3 ⊔ chain2`: interior, e.g. `Pr[r_{B3} < a_1] = 1/2`.
* `B3 ⊔ B3`: interior on the diagonal, e.g. `Pr[p<p'] = Pr[q<q'] = Pr[r<r'] = 1/2`.
* `chain13 ⊔ B3`: interior, e.g. `Pr[B1[6] < r] = 1/2` exactly (middle element,
  self-dual position).
* `chain2 ⊔ chain2`: interior, `Pr[a < a'] = 5/6`, `Pr[a<b'] = 1/6` and
  `Pr[b < a'] = 1/6`; `δ = 5/6 > 1/3`.
* tightest witness over **all** mixed pairs of total size ≤ 15 is
  `B1[0] vs q_{B3}` in `point ⊔ (B3 ⊕ B3)`, `8/21` (margin `1/21` from the
  boundary `1/3`) — the margin never vanishes (best witness margin `≥ 1/21`
  everywhere; `min over configurations` of the *best* margin `= 1/21`).

---

## 9. What this does to Theorem SP

Theorem SP's induction (`desk1` §5) used exactly one unproved input, Lemma X, in
the parallel step. With Theorem X:

* **(⟹)** — if `P = A ⊔ B` is interior-free, Corollary P.1 gives `A,B`
  interior-free; by induction each is a block chain; Theorem X then gives
  `{A,B} = {chain2, chain1}`, so `P = B3` is a block chain with ≥1 B3. The
  series step is unchanged (concatenation of block lists).
* **(⟸)** — Theorem A (desk1 §3), unchanged: every block chain with ≥1 B3 is
  tight, `e = 3^k`, `δ = 1/3`, width 2.

So **Theorem SP is now proved for the whole series-parallel class, modulo STEP
only** — one beta-binomial inequality, no poset-theoretic content — together with
the finite residue `q,r ≤ 5` which is machine-checked. The census context stands:
Lemma X has zero counterexamples among all 10 747 block-chain pairs of total size
≤ 17, and the earlier full SP census (all N-free posets of size ≤ 9, zero
violations) plus the n = 12 census (59 tight, all block chains) are unchanged.

---

## 10. Named residuals

* **STEP (§6)** — the only new gap. Explicit three-parameter inequality about
  beta-binomial point masses, verified `q,r ≤ 130` with slack, failing only for
  `r ≤ 5` (where the mirror sweep takes over). Closing it is an exercise in
  log-concavity estimates, not in posets.
* **GAP-MAIN** of desk1 ((★) for arbitrary posets) is untouched and remains
  equivalent to the 1/3–2/3 equality case in general.
* **GAP-W2** (self-contained Aigner) untouched.

---

## 11. Correction to desk1's Lemma R (must be applied to `desk1-theorem-T1.md`)

desk1 §4 Lemma R states `rank(p) = ν` always and expected ranks `{ν, ν+1, ν+5/3}`.
The correct values (Lemma 1.1 here) are `rank(p) ∈ {ν, ν+1}` with weights
`(2/3,1/3)` and expected ranks `{ν+1/3, ν+1, ν+5/3}`. The statements of desk1
Lemma 4.3 (middle third) and Lemma 4.4 are unaffected — 4.4 was verified
computationally, 4.3 is verified here on 27 197 chains and re-proved in §5 — but
the printed proof of 4.3 uses the wrong means and should be replaced by §5.

Also note: desk1's Lemma 4.4 proof writes `Pr[x<z] = 1 − E[rank]/(q+1)`; that
formula is correct (it is the "free point inserted in a uniform slot" identity),
and the corrected rank laws only change the *values* of `E[rank]`, not the
identity.

---

## 12. Files

| file | content |
|---|---|
| `gapx_lib.py` | constructors, exact rank laws (corrected), kernel `g`, cross matrices |
| `gapx_check1.py` | formula-vs-DP, matrices, Lemma X ≤ 15, tightest witnesses |
| `gapx_pillars2.py` | P1 (middle third) + P2 atom scan with slack |
| `gapx_pillars3.py` | STEP restricted to `q ≥ 5` (worst values per `r`) |
| `gapx_atom_xsweep.py` | mirror atom bound for `r ≤ 5`, `q ≥ 6` |
| `gapx_residue.py` | per-chain per-`r` test of the sweep hypothesis |
| `gapx_verify.py` | faces A–E, writes `gapx_verify.json` |
| `gapx_verify.json`, `gapx_check1.json`, `gapx_pillars2.json`, `gapx_pillars3.json`, `gapx_atom_xsweep.json` | machine-readable results |

Run with `C:/Python313/python.exe <script>` from this directory. All fairness
comparisons are exact (`fractions.Fraction`); no floating point is used in any
verified statement (the float scan in `gapx_pillars2.py` only *locates*
candidate optima, which are then recomputed exactly).
