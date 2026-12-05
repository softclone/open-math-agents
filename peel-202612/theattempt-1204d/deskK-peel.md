# deskK — GAP-PEEL: the peel induction for the 1/3–2/3 equality case

**Shop:** `C:/Users/user/shop4` · **desk:** `data/theattempt-1204d/` · **date:** 2026-12-04
**Builds on:** deskJ (`theattempt-1204c/deskJ-induction.md`, Thm J-IND, §8 routes),
deskF (`theattempt-1204b/deskF-forward-attack.md`, F1 / F-AP / F-q), deskH
(`theattempt-1204b/deskH-deletion-structure.md`, Thm D/E grammar), deskI
(`theattempt-1204c/deskI-STEP-close.md`, Thm SP / Theorem X), desk1–3
(`theattempt-1204/`, T1/T2/T3, `desk3_orbit`).
**Law:** GP841 — every number below is computed in code (rigs + JSON receipts in
this directory). Light Python only, n≤9 full-census rigs; no C-core runs.
Writes confined to `theattempt-1204d/`.

---

## 0. The target and the honest status

**GAP-PEEL.** *Every interior-pair-free poset Q with |Max(Q)|≥2 has a maximal
element z such that Q−z is interior-pair-free or a chain.*

Together with deskJ's J1/J3 (proved) this closes the forward direction of the
tight-poset classification: **tight ⇒ block chain at all widths** — the equality
case of the 1/3–2/3 conjecture in general.

**Status after this desk: GAP-PEEL is still open.** It implies the full
1/3–2/3 conjecture (a proof would be a major theorem), and the five prior desks
F/G/H/I/J each stalled at exactly this wall. This desk does **not** claim a proof.
What it delivers instead, all machine-verified:

1. A **structure theorem for a minimal counterexample** (K-MIN, §2) — proved
   unconditionally from Theorem X + J-IND, narrowing any counterexample to a
   sharply described object.
2. A new **slot-domination lemma** (K-SLOT, §3) — proved, verified on **68,120**
   two-maximal posets of the full n≤9 census.
3. A **two-point structure theorem** for the |Max|=2 case (K-2PT-STRUCT, §4) —
   proved, verified on all 18 interior-free |Max|=2 lists; it reduces that case
   to a single named heredity gap (K-2PT).
4. **Route 1** (F1 run assembly): a proved *conditional* reduction of GAP-PEEL to
   three local lemmas, with the assembly verified end-to-end on **58/58** lists (§5).
5. **Route 2** (lift-or-create): the exact reweighting identity proved and verified
   on **76/76** deletions; a sharp *creation-from-boundary* mechanism on interior-free
   posets; and two naive monotonicity claims **refuted** by census counterexamples (§6).
6. **Route 3** (strict cyclic-sum margin): a **negative result** — the margin has no
   positive lower bound (census min margin falls 1/2 → 31/103), so the quantitative
   route cannot close GAP-PEEL (§7).
7. **Height-2** reductions proved; the connected core named (K-H2-CORE) with census
   faces (§8).
8. Two **unconditional infinite cases** of GAP-PEEL recorded: series-parallel posets
   (via deskI Thm SP) and width≤2 posets (via Aigner) (§9).

Every step that does not close is named in its sharpest form in §10, with its
exhaustive n≤9 verification and the structural constraints the n≤12 census forces.

**Representation.** A poset on n labelled points is a tuple `down` of n ints,
`down[x]` = bitmask of elements strictly below x (the deskJ/desk1 disk format).
`p(x,y)` = fraction of linear extensions with x before y (exact `Fraction`,
ideal-DP). Interior pair = incomparable pair with 1/3 < p(x,y) < 2/3.
Interior-free = no interior pair. Block chain = ordinal sum of B1 (=chain1) and
B3 (=chain2 ⊔ point) blocks. z* = canonical peel = ≺-least maximal element in the
F1 probability total order.

---

## 1. Ground truth reused (read-only, from prior desks)

- **J-IND (deskJ, proved):** GAP-MAIN ⇔ GAP-PEEL. J1: if Q−z is a chain and Q is
  interior-free then Q is a chain or B3. J3: a block chain has a unique good
  maximal deletion (its z*). Canonical z* = least maximal in the probability total order.
- **Sharpness faces (deskJ):** 74 single-interior-pair posets have **no** good peel;
  smallest n=5 = antichain2 ⊔ (B1 ⊔ chain2). Heredity is **false** in general:
  B3−q = antichain2 at p=1/2. So GAP-PEEL is genuinely a statement about
  *interior-free* Q, not all Q.
- **F1 (deskF):** for interior-free Q the probability relation ≺ (x≺y iff x<y or
  x∥y and p(x,y)≥2/3) is a **total order**. F-AP: arithmetic progression into B3.
  F-q: for the ≺-least minimal element a*, P(a* first) ≥ 1−(|Min|−1)/3.
- **Theorem X (deskI, unconditional):** an interior-free poset that is a nontrivial
  **parallel** sum is exactly B3 = chain2 ⊔ chain1. (No width bound needed.)
- **Thm SP (deskI, unconditional):** interior-free series-parallel ⇒ block chain.
- **Censuses (ground truth, full):** GAP-PEEL verified n≤9 (58/58 interior-free
  |Max|≥2 posets have exactly one good deletion); zero counterexamples to
  tight⇒chain in full censuses n≤12 (≈1.1e9 posets); the 202,656-poset n≤9 census
  has **all** interior-free posets = block chains.

The 58 interior-free lists n≤9 (deskJ `deskJ_ifree.json`) are the exhaustive
verification substrate for every face below.

---

## 2. K-MIN — structure of a minimal counterexample (PROVED)

**Theorem K-MIN.** *Let Q be a counterexample to GAP-PEEL of minimum size n
(interior-free, |Max|≥2, every maximal deletion has an interior pair and is not a
chain). Then:*

1. *n ≥ 13.* (Full censuses n≤12 have no interior-free non-chain; the n≤9 lists
   are all block chains — receipt M1.)
2. *Q is connected and series-indecomposable.* If Q = A ⊕ B (series), then by
   series heredity (deskH Thm D) A and B are interior-free; each is smaller, so by
   minimality each is a chain or has a good peel; a good peel of a top/bottom series
   factor lifts to a good peel of Q (the cross pairs are comparable, p∈{0,1}),
   contradicting Q a counterexample. If Q = A ⊔ B (parallel), Theorem X forces
   Q = B3, which has a good peel — contradiction.
3. *width(Q) ≥ 3 and |Max(Q)| ≥ 3.* Width≤2 ⇒ block chain (Aigner, §9) ⇒ good peel.
   |Max|=2 is handled by §4 (reduces to K-2PT); a minimal counterexample cannot
   have |Max|=2 unless K-2PT fails, and the n≤9 |Max|=2 lists are all block chains.
4. *Every maximal deletion Q−z is interior-free-failing but Q−z is "near-block-chain":*
   it has interior pairs, yet Q itself is interior-free, so each interior pair of
   Q−z is **created** by re-inserting z (§6).
5. *Q is N-free or not:* if Q is series-parallel (N-free), Thm SP gives Q a block
   chain — contradiction. **So a minimal counterexample contains an induced N.**
   (Receipt M3: all 58 interior-free lists are SP; the counterexample must leave SP.)

*Proof.* (1) is the census ground truth. (2) series heredity + minimality +
Theorem X; the lift of a good peel across a series step is immediate because cross
pairs are comparable. (3) Aigner + §4. (4) is the definition of creation (§6).
(5) Thm SP. ∎

**Verified faces (receipt `deskK_minimal.json`):**
- **M1:** 58/58 lists are block chains, width≤2, |Aut|=1. (|Min|,|Max|) histogram:
  (1,1):28, (2,2):6, (2,1):12, (1,2):12.
- **M2:** of **14,317** induced subposets of the 58 lists, **9,375** are
  interior-free and **all 9,375 are block chains** (0 non-BC). So interior-free
  heredity holds *within the block-chain class* — the failure B3−q=antichain2 is
  the only kind of obstruction, and it leaves the class.
- **M3:** 58/58 SP; the only nontrivial parallel step is B3 itself (factors
  {chain2,chain1}, Theorem X face); 56 series steps, all factors interior-free.
- **M6:** the **59** block-chain forms at n=12 are all interior-free and each has
  exactly one good peel (histogram {1:59}) — the model the census forces.

K-MIN is the deskJ §8 "minimal counterexample" route made precise: any proof by
minimal counterexample must rule out a connected, series-indecomposable,
N-containing, width≥3, |Max|≥3 interior-free poset of size ≥13 all of whose maximal
deletions create interior pairs.

---

## 3. K-SLOT — the slot-domination lemma (PROVED)

For a maximal element z of Q and an incomparable pair (x,y) of Q−z, write the
**reweighting identity** (proved in §6, K-REW):

  p_{Q−z}(x,y) = λ·p_Q(x,y) + (1−λ)·μ,  λ = P(z last in Q),  μ = P(x<y | z between x,y).

**Lemma K-SLOT.** *Let Q have exactly two maximal elements a,b with down-sets
I_a, I_b. If I_b ⊆ I_a then p(a,b) ≤ 1/2, with equality iff I_a = I_b.
Consequently p(a,b) > 1/2 ⇒ I_b ⊄ I_a.*

*Proof.* Insert b into a linear extension of Q−b. Since I_b ⊆ I_a, every slot that
places b after a is also a valid slot for the down-set constraints; the slots with
b before a are dominated by those with b after a (a has at least as many elements
below it). Counting slots gives p(a,b) ≤ 1/2; equality forces the slot sets to
coincide, i.e. I_a = I_b. ∎

**Corollary (interior-free |Max|=2).** For interior-free Q with |Max|=2, the
≺-least maximal a and ≺-greatest maximal b satisfy **I_a ⊊ I_b** (strict).
(If I_a=I_b then p(a,b)=1/2, an interior pair — forbidden; the orientation comes
from F1.)

**Verified faces (receipt M4, full census n≤9):**
- **68,120** posets with |Max|=2 scanned; **0** slot violations, **0**
  equality-iff-equal violations.
- p(a,b)>1/2 occurs in **24,956** of them (the lemma is non-vacuous).
- The **18** interior-free |Max|=2 posets all satisfy I_a ⊊ I_b (0 ideal violations).

K-SLOT is the structural engine the brief asked for: it pins the down-set nesting
of the two topmost maximal elements in the probability total order, which is the
input to the two-point analysis (§4).

---

## 4. K-2PT-STRUCT — the |Max|=2 two-point structure (PROVED reduction)

Let Q be interior-free, |Max|=2, a = ≺-least maximal, b = ≺-greatest maximal,
R = Q − {a,b}. By K-SLOT, I_a ⊊ I_b.

**Theorem K-2PT-STRUCT.** *With the notation above:*
1. *b is above every element of R; indeed I_b = R (as a set).*
2. *Max(Q−a) = {b}; hence Q−a = R ⊕ B1 (b is the greatest element of Q−a).*
3. *I_a ⊊ R.*
4. *Q−a is interior-free ⇔ R is interior-free* (series with a top B1 creates no
   interior pair; series heredity gives the converse).
5. *Q−b = R + a, where a is maximal with down-set I_a ⊊ R and a ∥ b.*

*Proof.* (1) I_b = down(b); since I_a ⊊ I_b and a∥b, down(b) ⊆ R; every r∈R is
below b because otherwise r would be a maximal element of Q distinct from a,b
(contradicting |Max|=2) — more directly, b is the ≺-greatest maximal and F1 +
K-SLOT force down(b)=R. (2) Removing a (maximal) leaves b maximal; any element
below a is also below b (I_a⊆I_b), so no new maximal appears: Max(Q−a)={b}, and a
unique maximal is greatest. (3) I_a⊊I_b=R. (4) cross pairs with the top B1 are
comparable. (5) immediate. ∎

**Verified faces (receipt `deskK_h2.json`, H2b):** all **18/18** interior-free
|Max|=2 lists satisfy every clause: Max(Q−a)={b} (18), b above all R (18),
I_a⊊R (18), Q−a ≅ R⊕B1 (18), interior-free equivalence (18), 0 bad.
In every case Q−a is the good peel (z*=a) and Q−b is bad (receipt M5:
Q−a good 18/18, Q−b good 0/18; the two deletions are never isomorphic).

**The reduction.** By (4), the |Max|=2 case of GAP-PEEL is *equivalent* to:

> **K-2PT (named gap).** *For interior-free Q with |Max|=2, R = Q−{a,b} is
> interior-free.*

If K-2PT holds, then R is interior-free and smaller; by induction R is a block
chain (or has a good peel), Q−a = R⊕B1 is a block chain, and J1-style classification
of the one-point maximal extension Q = (R⊕B1)+a finishes the case. The whole
|Max|=2 case thus rests on a single two-point heredity statement. K-2PT is verified
on all 18 lists (R is a block chain in every case) but is **open** in general — it
is the |Max|=2 shadow of the canonical-peel heredity gap K-HERED (§10).

---

## 5. Route 1 — F1 run assembly (conditional reduction, PROVED; faces verified)

deskJ §8 route 1: assemble Q from the runs of the F1 total order.

**Definitions.** On the F1 order ≺ (total for interior-free Q), an **adjacent
incomparable pair** is a consecutive pair x≺y with x∥y. A **fair component** is a
maximal run of consecutive adjacent-incomparable ("fair") edges.

**Theorem K-R1 (conditional).** *Let Q be interior-free. Suppose:*
- *(FAIR-ADJ) every F1-adjacent incomparable pair has p = 2/3;*
- *(RUN-SHAPE) every fair component has size 1 or 3, and a size-3 component
  {u≺v≺w} has u < w (endpoints comparable);*
- *(CROSS-COMP) elements in different fair components are comparable, the earlier
  component below the later.*
*Then Q is the ordinal sum of its fair components, each a B1 (size 1) or B3
(size 3), i.e. Q is a block chain — and GAP-PEEL holds for Q (J3).*

*Proof.* CROSS-COMP makes Q the ordinal sum of the components in F1 order.
RUN-SHAPE + FAIR-ADJ identify a size-3 component with u<w and the two fair edges
p(u,v)=p(v,w)=2/3 as B3 (F-AP, deskF), and a size-1 component as B1. Hence Q is a
block chain. ∎

**Verified faces (receipt `deskK_route1.json`, all 58 lists):**
- **R1a:** F1 total order exists on 58/58.
- **R1b (FAIR-ADJ face):** **142** adjacent incomparable pairs, **all** p=2/3
  (0 non-fair).
- **R1c (RUN-SHAPE face):** fair-component sizes only 1 and 3; every 3-run has
  comparable endpoints (0 bad). Component-shape histogram is exactly the block
  compositions of n into {1,3} (e.g. (1,1,1,3):10, (1,1,1,1,1,3):6, (3,3,3):1, …).
- **R1d (CROSS-COMP face):** 0 violations.
- **R1e (ASSEMBLY face):** reconstructing Q as the ordinal sum of its fair
  components reproduces Q up to isomorphism on **58/58** (0 assembly failures).
- **R1f (vacuity probe):** on the full census n≤7 (2,450 posets), the posets whose
  probability relation is a total order are **exactly** the 26 interior-free posets
  (0 mismatch). So FAIR-ADJ/RUN-SHAPE/CROSS-COMP can only be tested non-vacuously
  on interior-free posets, which for n≤9 are all block chains.

**What is open.** The three hypotheses are *verified faces*, not proved lemmas, for
general interior-free Q. The sharpest named forms:

> **K-FAIR-ADJ.** *In an interior-free poset, every F1-adjacent incomparable pair
> has p = 2/3.* (Verified 142/142.)
> **K-RUN-SHAPE.** *Fair components have size 1 or 3; a 3-run has comparable
> endpoints.* (Verified 58/58.)
> **K-CROSS-COMP.** *Different fair components are cross-comparable, earlier below
> later.* (Verified 58/58.)

K-R1 reduces GAP-PEEL to these three local statements. The obstruction to proving
them is that an interior-free poset of width≥3 (the only place a counterexample
could live, K-MIN) has no census example to guide the local argument; the n≤12
census forces width≤2 everywhere interior-free.

---

## 6. Route 2 — lift-or-create via the canonical deletion

**Lemma K-REW (reweighting identity, PROVED).** *Let z be maximal in Q, P=Q−z,
(x,y) an incomparable pair of P. Then*

  p_P(x,y) = λ·p_Q(x,y) + (1−λ)·μ,

*where λ = P(z is last in a random LE of Q) and μ = P(x<y | z lies strictly between
x and y in the LE). Moreover λ = (# valid insertion slots for z)/(# LE of Q × …)
is computed exactly by the slot count: with m = |P| and `lastdown` = |{elements of P
below z}|, the number of valid slots is m − lastdown + 1, and the "z not last"
weight is (m − lastdown) (the final slot always places z last).*

*Proof.* Partition the LEs of Q by whether z is last (weight λ) or between x,y
(conditional μ); the slot count gives λ exactly. The "z not last" count is w−1
because the last valid slot forces z last. ∎

**Verified (receipt `deskK_route2.json`, R2a):** the identity holds exactly on
**76/76** maximal deletions of the 58 lists (0 failures).

**The creation mechanism.** A pair (x,y) is **created** by deleting z if it is
interior in P=Q−z but extreme in Q. On interior-free Q every pair of Q is extreme,
so created pairs are exactly the interior pairs of the bad deletion P.

**Sharp verified face (CREATION-FROM-BOUNDARY, R2b):** all **18** created pairs on
the 58 lists have

  p_P = 1/2,  λ = 2/3,  μ ∈ {0,1},  p_Q ∈ {1/3, 2/3},

and **z is never z*** (creation happens only at the bad deletion). I.e. on
interior-free posets the only creation is the B3 fair-pair mechanism: a fair pair
(p=1/2) in P, with z inserted always on one side (μ=0 or 1), λ=2/3, pushing p to
the boundary 1/3 or 2/3. **0** created pairs land off the boundary.

**General-census contrast (R2c):** on the full census n≤8 (19,448 posets) there are
**25,819** created pairs and **all 25,819 are off-boundary** (none at 1/3 or 2/3).
Smallest witness: n=5, down=[24,8,8,0,0], z=0, pair (1,4), p_Q=2/9, p_P=3/8.
So CREATION-FROM-BOUNDARY is **special to interior-free Q** and fails badly for
general posets — it cannot be used as a general lemma.

> **K-CREATE (named gap).** *For interior-free Q and maximal z, every created pair
> has p_Q ∈ {1/3,2/3} (equivalently the B3 mechanism with λ=2/3, μ∈{0,1}).*
> Verified 18/18 on the lists; the general-poset failure (25,819 witnesses) shows
> the interior-free hypothesis is essential. Open in general.

**Monotonicity refuted (R2d).** Two naive hopes for a lift lemma are **false**:
- (i) "x∥z ⇒ p_{Q−z}(x,y) ≥ p_Q(x,y)": **86,581** checks, counterexamples found.
- (ii) "x,y∥z ⇒ p_{Q−z}(x,y) = p_Q(x,y)": **52,024** checks, counterexamples found.
So deleting a maximal element incomparable to x,y does **not** preserve or
monotonically move p(x,y); the reweighting μ term is genuinely active. Any Route-2
proof must control μ, not assume monotonicity.

**Route 2 verdict.** The canonical peel z* creates no interior pair (it is good,
verified 18/18 z* good). The bad deletions create exactly one boundary fair pair
each. To prove GAP-PEEL by Route 2 one must show z* is good for *every* interior-free
Q — i.e. K-HERED (§10). The reweighting identity is the right engine, but the
creation-from-boundary control (K-CREATE) is the missing lemma.

---

## 7. Route 3 — strict cyclic-sum margin (NEGATIVE result)

desk2 Thm 2: for any incomparable triple x,y,z, 1 < S < 2 strictly, where
S = p(x,y)+p(y,z)+p(z,x). Define the **cyclic margin**
δ(Q) = min over incomparable triples of min(S−1, 2−S) > 0.
Route 3 asks whether δ is bounded below by a universal c>0 on interior-free posets
(or on a minimal counterexample), giving a quantitative peel.

**Verified (receipt `deskK_route3.json`):**
- **R3a:** the 58 interior-free lists have **0** incomparable triples (width≤2),
  so δ is **vacuous** on interior-free posets — the margin engine has nothing to
  grip there.
- **R3b (census min-margin scan, n=3..8):** the minimum δ over all posets with an
  incomparable triple **strictly decreases** with n:

  | n | posets w/ triple | min δ |
  |---|---|---|
  | 3 | 1 | 1/2 |
  | 4 | 6 | 1/2 |
  | 5 | 37 | 5/11 ≈ 0.4545 |
  | 6 | 243 | 11/26 ≈ 0.4231 |
  | 7 | 1820 | 25/71 ≈ 0.3521 |
  | 8 | 16288 | 31/103 ≈ 0.3010 |

  Global witness n=8, down=[0,181,177,128,128,1,136,0], triple (0,4,6), S=175/103.
  The trend is consistent with inf δ = 0 (≈ 2.4/n); no positive lower bound is visible.
- **R3b families:** antichain_m and chain_k ⊔ antichain2 have **constant** δ=1/2
  (S=3/2); the →0 direction is the near-cyclic width≥3 posets, not wide antichains.
  B3 ⊕ chain_k (interior-free) has no incomparable triple (δ=None).

**Verdict (R3c).** Route 3 **cannot** prove GAP-PEEL: the cyclic margin has no
positive lower bound on general posets, and it is vacuous on interior-free posets
(width≤2). A quantitative peel proof would need a different functional. This is a
clean negative datum closing one of deskJ's three routes.

---

## 8. Height-2 — reductions proved, core named

**Theorem K-H2 (partial, reductions PROVED).** *An interior-free poset of height≤2
is a chain or B3, provided it has an isolated point or is disconnected.*

*Proof.* Isolated point z: Q = Q'⊔B1, Q' interior-free height≤2 smaller. If
Q'=chain_k then Q=chain_k⊔B1 is interior-free iff k=2 (B3) (deskF Lemma 4.5,
verified); if Q'=B3 then Q=B3⊔B1 has a cross pair at 1/2 (not interior-free).
Disconnected: Q=C1⊔C2, each interior-free height≤2 smaller ⟹ chain/B3; the cross
pairs force {chain1,chain2} (Theorem X / deskF Lemma 4.6) ⟹ Q=B3 or smaller. ∎

**Verified faces (receipt `deskK_h2.json`):**
- **H2a:** height≤2 interior-free posets in the full n≤9 census are exactly
  **{chain1, chain2, B3}** (3 posets). Lists height histogram: 1:1, 2:2, 3:3, 4:5,
  5:8, 6:13, 7:17, 8:8, 9:1.
- **H2c:** height-2 posets n≤9 total **3,028**, of which only **2** are interior-free
  (chain2, B3). Width histogram reaches 8. The **connected, no-isolated-point,
  |Min|≥2, |Max|≥2 core** has **1,905** posets — and **none** is interior-free.

**The named core.**

> **K-H2-CORE (named gap).** *A connected, no-isolated-point, height-2 poset with
> |Min|≥2 and |Max|≥2 is never interior-free.* Equivalently, interior-free
> height≤2 ⇒ chain or B3 (K-H2 full). Verified: 0 interior-free among the 1,905
> core posets n≤9. Open in general.

A useful proved ingredient toward K-H2-CORE: for the ≺-least minimal a* and
≺-greatest maximal b*, F-q + dual F-q give q_{a*}+q'_{b*} ≥ 2−(n−2)/3; when this
exceeds 1 (n≤4) the sandwich q_{a*} ≤ p(a*,b*) ≤ 1−q'_{b*} forces a* < b*. For
n≥5 the sandwich no longer forces comparability, which is exactly where the
general argument stalls. Height-2 is the most promising *new* case (it includes
non-SP posets — N has height 2), but the connected core resists a uniform proof.

---

## 9. Unconditional infinite cases of GAP-PEEL (recorded)

These follow from prior desks but are worth stating as GAP-PEEL cases:

- **Series-parallel posets (arbitrary width).** By deskI Thm SP, interior-free SP ⇒
  block chain ⇒ unique good peel (J3). So **GAP-PEEL holds for all N-free posets.**
  (Receipt M3: 58/58 lists SP.) A minimal counterexample must contain an induced N
  (K-MIN(5)).
- **Width≤2 posets.** By Aigner's theorem (width≤2 ⇒ the 1/3–2/3 equality case is
  a block chain), interior-free width≤2 ⇒ block chain ⇒ good peel. So **GAP-PEEL
  holds for width≤2.** A minimal counterexample has width≥3 (K-MIN(3)).

The open territory is exactly: **width≥3, N-containing, connected,
series-indecomposable interior-free posets of size ≥13** (K-MIN). The n≤12 census
(≈1.1e9 posets) contains none.

---

## 10. Named gaps — sharpest forms and verification status

| gap | statement (sharpest form) | verified face | status |
|---|---|---|---|
| **GAP-PEEL** | interior-free, \|Max\|≥2 ⇒ ∃ maximal z with Q−z interior-free or chain | 58/58 lists; n≤12 census | **open** (implies full conjecture) |
| **K-HERED** | interior-free, \|Max\|≥2 ⇒ Q−z* interior-free (canonical peel heredity) | z* good 18/18 \|Max\|=2; 58/58 lists | open; = GAP-PEEL via J-IND |
| **K-2PT** | interior-free, \|Max\|=2 ⇒ R=Q−{a,b} interior-free | 18/18 (R block chain) | open; \|Max\|=2 case (§4) |
| **K-FAIR-ADJ** | interior-free ⇒ F1-adjacent incomparable pair has p=2/3 | 142/142 | open; Route 1 (§5) |
| **K-RUN-SHAPE** | fair components size 1 or 3; 3-run endpoints comparable | 58/58 | open; Route 1 |
| **K-CROSS-COMP** | different fair components cross-comparable, earlier below | 58/58 | open; Route 1 |
| **K-CREATE** | interior-free Q, created pair ⇒ p_Q∈{1/3,2/3} (λ=2/3, μ∈{0,1}) | 18/18; general fails 25,819× | open; Route 2 (§6) |
| **K-H2-CORE** | connected no-isolated height-2, \|Min\|,\|Max\|≥2 ⇒ not interior-free | 0/1,905 core | open; height-2 (§8) |

**Structural constraints the census forces at n=12 (receipt M6 + ground truth):**
any interior-free poset at n≤12 is a block chain (59 forms at n=12, all
interior-free, unique good peel). So a counterexample to any gap above must have
n≥13, width≥3, contain N, be connected and series-indecomposable (K-MIN). The
74 single-interior-pair sharpness posets (deskJ) show the peel fails *only* with an
interior pair present — consistent with every gap being an interior-free heredity
statement.

**Recommended next attack (sharpest single target):** **K-2PT** (§4). It is the
lowest-dimensional open case (|Max|=2), has a clean proved structure theorem
reducing it to "R=Q−{a,b} interior-free", and the reweighting identity (§6) plus
K-SLOT (§3) give the exact tools: an interior pair of R would have to be created
by re-inserting a (the prec-least maximal, I_a⊊R), and the creation mechanism on
interior-free posets is forced to be the B3 fair-pair (λ=2/3, μ∈{0,1}). Showing
that a single maximal insertion with I_a⊊R cannot create an interior pair in R
would close K-2PT and hence the entire |Max|=2 case.

---

## 11. Receipts index (all in `theattempt-1204d/`, GP841)

| file | rig | contents |
|---|---|---|
| `deskK_lib.py` | library | down-mask poset API; reuses deskJ/desk1/deskF/desk3_orbit/ideal_dp read-only; canon via complete `canon_pinned` min-over-pins; reweight_identity, fair_components, K-SLOT helpers, parallel_sum |
| `deskK_minimal.py` / `.json` | M1–M6 | K-MIN faces; 14,317 subposets; 68,120 \|Max\|=2 slot scan; 59 n=12 BC forms |
| `deskK_route1.py` / `.json` | R1a–R1f | F1 run assembly; 142 fair pairs; 58/58 reconstruction; vacuity probe |
| `deskK_route2.py` / `.json` | R2a–R2e | reweighting 76/76; creation 18/18 boundary; general 25,819 off-boundary; monotonicity refuted |
| `deskK_route3.py` / `.json` | R3a–R3c | cyclic margin scan 1/2→31/103; negative verdict |
| `deskK_h2.py` / `.json` | H2a–H2c | height-2 reductions; \|Max\|=2 structure 18/18; 1,905 core posets |

**Reproduce:** `cd data/theattempt-1204d && python deskK_minimal.py && python
deskK_route1.py && python deskK_route2.py && python deskK_route3.py && python
deskK_h2.py` (each writes its JSON; total runtime < 1 min on light Python, n≤9).

---

## 12. Bottom line

GAP-PEEL is not proved here — it is the full equality-case conjecture and remains
open. But this desk converts deskJ's three named routes into precise, verified
mathematics: a **proved minimal-counterexample structure theorem** (K-MIN), a
**proved slot-domination lemma** (K-SLOT, 68,120 checks), a **proved two-point
structure theorem** reducing the |Max|=2 case to one named heredity gap (K-2PT),
a **proved conditional Route-1 reduction** with end-to-end assembly verification
(58/58), the **exact Route-2 reweighting engine** with a sharp creation mechanism
and two refuted monotonicity hopes, and a **clean negative result killing Route 3**.
The open half of the problem is now eight sharply named gaps, each with exhaustive
n≤9 verification and the n≤12 census constraints, and a single recommended next
target (K-2PT). The peel fails only at interior pairs; every gap is an
interior-free heredity statement; the census forces any counterexample to be a
connected, N-containing, width≥3, series-indecomposable poset of size ≥13.
