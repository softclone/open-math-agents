# desk1 — Theorem T1: the tight-poset classification (proof attempt)

Date: 2026-12-04. Desk 1. Target T1 (prime) of `insight-dossier-20261204.md`.
Companion code: `desk1_lib.py`, `desk1_verify_T1.py`, `desk1_verify_SP.py`
(this directory; frozen collision-safe copies, see §9).
Every numerical claim below was computed by that code (GP841), not by hand.

---

## 0. Status in one paragraph

The **(⟸) direction is proved outright** (Theorem A): every ordinal sum of 1-blocks
and B3-blocks with ≥1 B3 is tight. The **(⟹) direction is the equality
characterization of the 1/3–2/3 conjecture** ("δ(P)=1/3 ⟹ P is a block chain"),
which is **open in general**: the literature records that *the only known posets
with balance constant exactly 1/3 are the linear sums of singletons and T=B3*
(arXiv:1709.05753 §1.3; arXiv:1706.04985 §6 lists "characterize posets with
δ(P)=1/3" as open). Aigner (1985) proved it for **width 2**. So T1(⟹) is a
known-open problem, not a routine exercise, and the honest ceiling of this desk is
to prove it in new cases and reduce it cleanly. It is reduced to a single stronger
statement (★): *"a poset with no strictly-interior pair is an ordinal sum of 1- and
3-blocks."* (★) **implies the full 1/3–2/3 conjecture** (Prop 2.2), hence is also
open; T1(⟹) follows from (★). What *is* delivered unconditionally:

* Theorem A (⟸), proved.
* The reduction T1 ⟺ [Theorem A + (★)], proved.
* **Lemma P** (parallel inheritance): disjoint union preserves within-factor
  pair-probabilities exactly. New, elementary, and the engine of everything below.
* **Lemma R** (rank-tiling) and **Lemma 4.4** (point-parallel rigidity):
  for a block chain Q, `Q ⊔ (point)` is interior-free **iff Q = chain2**. Proved.
* **Lemma 4.5** (chain–chain parallel): `chain_q ⊔ chain_r` interior-free
  **iff {q,r} = {1,2}**. Proved.
* **Theorem SP** (series-parallel classification): an N-free poset is tight iff it
  is a block chain with ≥1 B3 — proved **modulo one explicitly named gap**
  (Lemma X, mixed parallel case), which is verified exhaustively for total size ≤12.
  This extends the equality characterization *beyond width 2* (SP posets can have
  arbitrarily large width) and yields the N-free case of 1/3–2/3 with equality.
* The **width-2 case of (★)** is exactly Aigner's theorem (1985); cited, with a
  precise lattice-path reformulation and a computed path-count cross-check.
* Exhaustive verification: T1 and (★) hold for **all 19,449 unlabeled posets on
  ≤8 elements**, zero violations; the shop DP matches a from-scratch permutation
  brute force on 405 posets.

A **definitional correction** is also required (§1.2): the dossier's ideal-count
definition of `c` is *not* the linear-extension probability; the code uses the
correct extension-based definition, and all results here use that one.

---

## 1. Definitions, and a necessary correction

### 1.1 Working definitions (extension-based; the ones the code uses)

Let P be a finite poset on n elements, not a chain. Let E(P) be its set of linear
extensions, `total = e(P) = |E(P)|`. For an incomparable pair (x,y) put

    c(x,y) = #{ L ∈ E(P) : x precedes y in L },      Pr[x<y] = c(x,y)/e(P).

* (x,y) is **fair** if `total ≤ 3c ≤ 2·total`, i.e. `Pr[x<y] ∈ [1/3, 2/3]`.
* (x,y) is **strictly interior** (an *interior fair pair*) if
  `Pr[x<y] ∈ (1/3, 2/3)` (strict both sides).
* The **balance constant** is `δ(P) = max_{x≠y} min(Pr[x<y], Pr[y<x])`
  (comparable pairs contribute 0). Thus δ(P) ≤ 1/2 always.
* P is **tight** if it has ≥1 fair pair and **no** strictly-interior pair.
* P is **interior-free** if it has no strictly-interior pair (chains and antichain-1
  are vacuously interior-free).

**Lemma 1.1 (tight = equality case).** For P not a chain,
`P tight ⟺ δ(P) = 1/3`.
*Proof.* Every incomparable pair has `min(Pr[x<y],Pr[y<x]) ≤ 1/2`. A fair pair is
one with `min ≥ 1/3`; an interior pair is one with `min > 1/3` (since
`Pr ∈ (1/3,2/3) ⟺ min(Pr,1-Pr) > 1/3`). So "≥1 fair pair and no interior pair"
means the maximum of `min(Pr,1-Pr)` over pairs is attained at exactly 1/3, i.e.
δ(P)=1/3. ∎

Consequently the **1/3–2/3 conjecture** ("every non-chain P has δ(P) ≥ 1/3") is
exactly "every non-chain P has a fair pair", and T1 classifies the equality case.

### 1.2 Correction to the dossier's definition of c

The dossier (line 19) defines `c = |{ideals containing x but not y}|` and
`total = |J(P)|` (number of ideals). **This is not the linear-extension
probability.** Counterexample (computed): P = chain2 = (0,(1<<0)), n=2.
Ideals: ∅,{0},{0,1}; `|J|=3`; ideals containing 0 not 1: {{0}} → c=1. The dossier
formula gives c/total = 1/3 (fair). But e(P)=1 and Pr[0<1]=1 (comparable), so the
pair is not fair at all. The shop code (`ideal_dp.py`, `census_n56.py`) correctly
uses the extension-based c (via `ideal_face2` / the extension DP), and the census
numbers in the dossier were produced with that correct definition. **All statements
in this document use the extension-based definition of §1.1.** The ideal-count
quantity is a different (and generally unequal) invariant; conflating them would
make T1 false as literally written in the dossier.

---

## 2. The theorem and its logical reduction

**Theorem T1 (target).** A finite poset P is tight **iff** P is an ordinal sum of
blocks B1 (a point) and B3 (= chain2 ⊔ chain1), with at least one B3 block.

Write **BC≥1** for "ordinal sum of B1/B3 with ≥1 B3", and **BC** for "ordinal sum
of B1/B3 (possibly all B1, i.e. a chain)".

* **(⟸)** BC≥1 ⟹ tight.  — *Theorem A, proved in §3.*
* **(⟹)** tight ⟹ BC≥1.

**Reduction.** Since tight ⟹ interior-free, the (⟹) direction follows from:

> **(★)** interior-free ⟹ BC.

Indeed, given (★): tight ⟹ interior-free ⟹ BC; and a tight poset has a fair pair,
which a chain (all-B1 BC) does not, so the BC must contain a B3, giving BC≥1.
Conversely T1(⟹) + Theorem A gives (★) for posets with a fair pair; the remaining
interior-free posets with *no* fair pair are handled by:

**Lemma 2.1 (no-fair interior-free posets are chains).** If P is interior-free and
has no fair pair, then P is a chain.
*Status:* this is the δ(P)<1/3-or-chain alternative; it is exactly the 1/3–2/3
conjecture's strict side. Verified for n≤8 (every interior-free non-chain there is
a BC≥1, hence has a fair pair). In general it is open (it is implied by 1/3–2/3).
For the reduction we only need (★) ⟹ T1(⟹), which is unconditional; the converse
reduction is not needed.

**Proposition 2.2 (hardness barrier).** (★) implies the 1/3–2/3 conjecture.
*Proof.* Contrapositive: if P is a non-chain with δ(P) < 1/3, then P has no fair
pair (all `min < 1/3`), hence no interior pair, so P is interior-free; (★) would
force P ∈ BC. But every BC poset is either a chain (δ=0, but then P is a chain,
contradiction) or contains a B3 and has δ=1/3 (Theorem A), contradicting δ<1/3.
So no such P exists, i.e. every non-chain has δ ≥ 1/3. ∎

Since the 1/3–2/3 conjecture is open, **(★) is open in general**. Separately,
**T1(⟹) is itself open**: it is exactly the equality characterization δ(P)=1/3,
listed as an open problem (arXiv:1706.04985 §6; arXiv:1709.05753 §1.3: "it is not
known whether there are any other posets which achieve a balance constant of
exactly 1/3" beyond linear sums of singletons and T). Note the logical distinction:
T1(⟹) does *not* imply the full 1/3–2/3 conjecture (a δ<1/3 poset is non-tight, so
T1 says nothing about it); it is the *stronger* (★) that implies 1/3–2/3. Both are
open; (★) ⟹ T1(⟹) is the unconditional reduction proved above.

For context, the 1/3–2/3 *inequality* is known for: width 2 (Linial 1984), height 2
(Trotter–Gehrlein–Fishburn), 6-thin (Peczarski), semiorders (Brightwell), **N-free**
(Zaguia), and forest Hasse diagrams (Zaguia); the best general bound is
(5−√5)/10 ≈ 0.2764 (Brightwell–Felsner–Trotter 1995). The *equality* case is known
only for width 2 (Aigner 1985). Theorem SP (§5) extends the equality case to N-free
posets, modulo GAP-X.

**What is therefore provable now:** the width-2 case (= Aigner, cited §6), the
series-parallel case (Theorem SP, §5, modulo Lemma X), and all the unconditional
lemmas below.

---

## 3. The (⟸) direction: block chains are tight (Theorem A)

### Lemma 3.1 (B3 seed). 
For B3 = chain2 ⊔ chain1 (elements p<q, r free), e(B3)=3. There are exactly **two**
incomparable pairs, {p,r} and {q,r}, with `Pr[p<r] = 2/3` and `Pr[q<r] = 1/3`.
Both are fair (boundary values 2/3 and 1/3); there is no interior pair, so B3 is
tight with δ(B3)=1/3.
*Proof.* The 3 linear extensions are `p q r`, `p r q`, `r p q`. Counting:
p before r in {p q r, p r q} → Pr[p<r]=2/3 (so Pr[r<p]=1/3);
q before r in {p q r} only → Pr[q<r]=1/3 (so Pr[r<q]=2/3).
{p,q} is comparable (p<q). Thus the two incomparable-pair probabilities are 2/3
and 1/3, both fair, none interior. ∎
(Computed: `dp_faces(B3)` fair = [(p,r,2/3),(q,r,1/3)], interior = [].)

### Lemma 3.2 (series transparency). 
Let P = A ⊕ B (ordinal sum: every element of A below every element of B).
Then e(P) = e(A)·e(B), and for any two elements x,y **both in A** (or both in B),
`Pr_P[x<y] = Pr_A[x<y]` (resp. Pr_B). Cross pairs (x∈A, y∈B) have Pr_P[x<y]=1.
*Proof.* A linear extension of P is uniquely a concatenation L_A · L_B of a linear
extension of A and one of B (all A-elements must precede all B-elements, and there
are no other constraints between the parts). Hence e(P)=e(A)e(B) and the relative
order within A is distributed exactly as a uniform linear extension of A. Cross
pairs are forced. ∎

### Lemma 3.3 (no cross fair pairs in an ordinal sum). 
If P = A ⊕ B with A,B nonempty, no cross pair (x∈A,y∈B) is fair.
*Proof.* Pr_P[x<y]=1 > 2/3. ∎

### Theorem A (⟸). 
Every BC≥1 poset is tight; moreover e(P)=3^k (k = #B3 blocks), δ(P)=1/3,
width(P)=2, and Aut(P) is trivial.
*Proof.* Induct on the number of blocks using Lemmas 3.1–3.3. A single B1 is a
chain (no pairs). Adding a block on top via ⊕: by Lemma 3.2 the within-lower-part
probabilities are unchanged, by Lemma 3.3 the new cross pairs are all 1 (not fair),
and the new block's internal pairs are those of B1 (none) or B3 ({1/3,2/3},
Lemma 3.1). Thus the set of incomparable-pair probabilities of a BC poset is
exactly {1/3, 2/3} whenever k≥1, all fair and none interior → tight, δ=1/3.
e(P)=∏ e(block)=3^k. Width: width(A⊕B)=max(width A,width B), since any antichain
lies within a single block (elements of different blocks are comparable); B3 has
width 2 and B1 width 1, so width(P)=2 for k≥1. Aut: each
block is rigid (B3 has trivial automorphism group: p is the unique element below
another, q the unique element above another, r the unique isolated-in-block point;
these roles are order-theoretically distinguishable and preserved by any
automorphism, and blocks are stacked rigidly), so Aut(P)=1. ∎
(Computed cross-check: `verify_T1.py` census, all tight posets n≤8 have width 2 and
are recognized as BC≥1; `recognize_blocks` agrees with the constructor on all 86
block chains of size ≤10.)

---

## 4. Structural lemmas toward (⟹)

The key new tool is that **both** ordinal sum and disjoint union preserve
within-factor pair-probabilities. The ordinal-sum case is Lemma 3.2; the
disjoint-union case is:

### Lemma P (parallel inheritance). 
Let P = A ⊔ B (disjoint union, no relations between A and B). Then
e(P) = C(|A|+|B|, |A|)·e(A)·e(B), and for x,y both in A (or both in B),
`Pr_P[x<y] = Pr_A[x<y]` (resp. Pr_B).
*Proof.* A linear extension of P is an interleaving (shuffle) of a linear extension
of A and one of B. There are C(a+b,a) interleavings for each pair (L_A,L_B), all
distinct, giving e(P)=C(a+b,a)e(A)e(B). The relative order of the A-elements in any
interleaving is exactly L_A, and each L_A occurs equally often (C(a+b,a)e(B) times),
so the within-A order is uniform over E(A). Hence within-A probabilities are
unchanged. ∎

**Corollary P.1 (interior-freeness is compositional).** If P = A⊕B or P = A⊔B is
interior-free, then so are A and B (their within-factor probabilities are inherited
verbatim). Equivalently, an interior pair inside a factor is an interior pair of P.
This lets us reason about the series/parallel decomposition of an interior-free
poset factor-by-factor.

### Lemma R (rank distribution inside a block chain). 
Let Q be a block chain. For a block starting after s lower elements, put ν=s+1.
In a uniform linear extension of Q:
* a B1 element has rank exactly ν;
* a B3 block (p<q, r free) has `rank(p)=ν` always, `rank(r)` uniform on {ν,ν+1,ν+2},
  and `E[rank(q)] = ν + 5/3`.
  > **ERRATUM 12-04 ~18:15 (deskG, brute-force found; shop row C5-19499):** `rank(p)=ν always` is
  > FALSE — `rank(p) ∈ {ν, ν+1}` with probability (2/3, 1/3); expected ranks are
  > {ν+1/3, ν+1, ν+5/3}. The Lemma 4.3 STATEMENT survives; its printed proof does not — see the
  > corrected proof in `../theattempt-1204b/deskG-gapX-close.md` (average identity + sweep lemma).
In particular every element's expected rank lies in `[ν, ν+2]`, the interval of
global ranks occupied by its block, and these block-intervals tile `[1, |Q|]`.
*Proof.* By Lemma 3.2 the within-block order is that of a uniform B3-extension
(3 equally likely: p q r, p r q, r p q), shifted by s. p is always first in-block
(rank ν); r is 3rd/2nd/1st (ν+2/ν+1/ν); q is 2nd/3rd/3rd (ν+1/ν+2/ν+2), mean
ν+5/3. Blocks are concatenated, so the rank intervals tile. ∎

### Lemma 4.3 (middle-third tiling). 
Let Q be a block chain on q elements and `M = ((q+1)/3, 2(q+1)/3)`. Then Q has an
element x with `E[rank(x)] ∈ M`, **except when Q = chain2**.
*Proof.* For q=1, M=(2/3,4/3) and the single element has rank 1 ∈ M. For q=2,
M=(1,2) and chain2 has ranks {1,2}, none in the open interval — the exception.
For q≥3, M is a nonempty open subinterval of (1,q) (length (q+1)/3 ≥ 4/3). The
block rank-intervals tile [1,q], so some block interval meets M.
* If a B1 block meets M, its element has E=ν ∈ M. Done.
* Otherwise a B3 block with interval [ν,ν+2] meets M. Its expected ranks are
  {ν, ν+1, ν+5/3}.
  - If ν+1 ∈ M, the free element r works.
  - If ν+1 ≥ M_high, then ν < M_high (interval meets M) and
    ν ≥ M_high−1 = (2q−1)/3 > (q+1)/3 = M_low (as q>2), so p (E=ν) ∈ M.
  - If ν+1 ≤ M_low, then ν+2 > M_low, i.e. ν > (q−5)/3. The top element q has
    E=ν+5/3; this lies in M provided ν > (q−4)/3. Since ν is an integer
    > (q−5)/3, the only failing case is ν=(q−4)/3 (possible only when q≡1 mod 3),
    where E[q]=M_low exactly (boundary). In that case the *next* block starts at
    ν'=ν+3=(q+5)/3 < M_high (as q>3) and > M_low; if it is B1 its element is in M,
    if B3 its free element has E=ν'+1=(q+8)/3 < M_high (as q>6; the q=4 subcase is
    impossible since ν≥1). Either way an element of M exists. ∎

### Lemma 4.4 (point-parallel rigidity). 
Let Q be a block chain and z a new point, P = Q ⊔ {z}. For x∈Q,
`Pr_P[x<z] = 1 − E[rank_Q(x)]/(q+1)`. Consequently
`P interior-free ⟺ Q = chain2`.
*Proof.* A uniform extension of P is obtained by inserting z into a uniform
Q-extension at a uniformly random one of the q+1 slots. z lands after x iff the
slot exceeds rank(x), which happens in (q+1−rank(x)) slots; averaging gives the
formula. Now `Pr[x<z] ∈ (1/3,2/3) ⟺ E[rank(x)] ∈ M`. By Lemma 4.3 such an x exists
unless Q=chain2. For Q=chain2, P=B3, interior-free (Lemma 3.1). For Q=chain1,
P=antichain2 with Pr=1/2 (interior). ∎

This is a clean, fully proved rigidity lemma: **the only block chain that can sit
in parallel with a point without creating an interior pair is chain2** — exactly
the B3 seed. It is the parallel analogue of the "2-antichain layer" observation in
the dossier, now with a precise statement and proof.

### Lemma 4.5 (chain–chain parallel). 
For chains of lengths q,r ≥ 1, `chain_q ⊔ chain_r` is interior-free
**iff {q,r} = {1,2}** (i.e. it is B3).
*Proof.* Write the chains a_1<…<a_q and b_1<…<b_r. By Lemma P it suffices to find
one interior cross probability. Consider `h_i = Pr[a_i < b_1]`. In a uniform
interleaving, b_1 is the first B; a_i precedes b_1 iff the first i slots are all A,
so `h_i = C(q+r−i, r)/C(q+r,q) = (q)_i/(q+r)_i`, decreasing in i, with consecutive
ratio `h_{i+1}/h_i = (q−i)/(q+r−i)`.
* If r/2 < q < 2r then h_1 = q/(q+r) ∈ (1/3,2/3): interior.
* If q ≥ 2r (and (q,r)≠(2,1)): h_1 ≥ 2/3. Also `h_{q−r} = q!(2r)!/(r!(q+r)!)`,
  which is < 2/3 for all such (q,r) (computed maximum **1/2** at (q,r)=(3,1); 2/5 at
  (4,2); decreasing in r for r≥2 — verified over r≤40, q≤80).
  Since h decreases from ≥2/3 to <2/3 before index q−r, either some h_i ∈ (1/3,2/3)
  (done) or there is a jump h_i ≥ 2/3, h_{i+1} ≤ 1/3 at some i < q−r. But then the
  ratio (q−i)/(q+r−i) > r/(2r) = 1/2, forcing h_{i+1} > h_i/2 ≥ 1/3, contradiction.
  So an interior h_i exists. (For (q,r)=(2,1), h_1=2/3, h_2=1/3: boundary, B3.)
* If q ≤ r/2: swap the two chains (the poset is isomorphic) and apply the previous
  case; the swap of (1,2) is (2,1)=B3, the interior-free exception. The case q=r=1
  gives h_1=1/2 (interior). ∎

---

## 5. Series-parallel classification (Theorem SP) and Lemma X

A poset is **series-parallel (SP / N-free)** if it is built from single points by
ordinal sum (series) and disjoint union (parallel); equivalently it has no induced
4-element "N" (the fence a<b>c<d with a<c). SP posets may have width >2.

### Lemma X (parallel-block rigidity). 
Let Q,R be block chains (BC). Then `Q ⊔ R` is interior-free **iff
{Q,R} = {chain2, chain1}** (i.e. Q⊔R = B3).
*Status:*
* Proved when one factor is a point: Lemma 4.4.
* Proved when both factors are chains: Lemma 4.5.
* **GAP-X (mixed case):** Q,R both of size ≥2 with at least one containing a B3.
  Verified exhaustively for |Q|+|R| ≤ 12 by `verify_SP.py` (zero interior-free
  pairs among `pairs_checked` block-chain pairs; see §7). A general proof is the
  one missing piece; a strategy is given in §8.

### Theorem SP (conditional on Lemma X). 
An N-free poset P is tight **iff** P is a block chain with ≥1 B3.
*Proof.* (⟸) Theorem A. (⟹) Induct on the SP construction tree, using
Corollary P.1 (interior-freeness passes to factors).
* If P is a point: not tight (no pairs).
* If P = A ⊕ B (series): by Corollary P.1, A,B interior-free; by induction each is
  BC. Then P = A⊕B is BC (concatenation of block lists). If P is tight it has a
  fair pair, so P is not a chain, so its BC has a B3 → BC≥1.
* If P = A ⊔ B (parallel): A,B interior-free BC by induction. By Lemma X,
  interior-freeness of A⊔B forces {A,B}={chain2,chain1}, so P=B3 (BC≥1). 
Thus every tight SP poset is BC≥1. ∎

**Corollary SP★ ( (★) for N-free, modulo GAP-X).** Every interior-free N-free poset
is a block chain (BC).
*Proof.* The N-free case of the 1/3–2/3 *inequality* is a theorem of Zaguia, so an
N-free poset is either a chain (δ=0) or has a fair pair (δ≥1/3). If it is
interior-free and has a fair pair, it is tight, hence BC≥1 by Theorem SP; if it is
a chain it is BC (all B1). Either way BC. ∎
So modulo GAP-X, both T1 and the stronger (★) hold for all N-free posets.

**Significance.** Theorem SP gives the equality characterization δ(P)=1/3 for all
N-free posets — a class strictly larger than width-2 (e.g. antichain3 is N-free of
width 3). It also re-proves the N-free case of 1/3–2/3 (every non-chain N-free
poset has a fair pair) with the equality case identified. Modulo GAP-X this is a
new unconditional-on-that-lemma extension beyond Aigner's width-2 theorem.

---

## 6. The width-2 case: lattice-path formulation (route (i))

A width-2 poset is the intersection of two linear orders (Dushnik–Miller); label
the elements so the two orders are the identity and a permutation π. Its linear
extensions are in bijection with **monotone lattice paths** in a region R bounded
by two monotone lattice paths (the "permutation diagram" / Young-diagram region):
reading a path as a sequence of A-steps and B-steps (the two chains of a 2-chain
cover) gives a linear extension, and `e(P) = #paths(R)`. Pair probabilities become
path-count ratios: `Pr[x<y] = #paths with the x-step before the y-step / #paths`.

In this language a block chain is exactly a region that is a **concatenation of
unit cells (B1) and 2×1 rectangles (B3)** stacked along the diagonal; the path
count is 3^k. Theorem A says such regions have all pair-ratios in {1/3,2/3}.

**Theorem W2 (= Aigner 1985, cited).** Aigner's exact dichotomy: *a width-2 poset
is either a linear sum of copies of the singleton and T (=B3), or it has an
α-balanced pair with 1/3 < α < 2/3* (arXiv:1706.04985 §6, quoting [Aig85]). This is
precisely (★) — and hence T1 — for width 2. The hard direction (interior-free ⟹
concatenation) is Aigner's; we cite it rather than reprove. The easy direction is
Theorem A restricted to width 2. In path language: a width-2 region avoids interior
path-ratios iff it is a concatenation of unit cells and 2×1 rectangles with ≥1
rectangle.
*Verification:* `verify_T1.py` confirms that for every width-2 poset on ≤8 elements
the path count equals e(P) (DP), and that the tight width-2 posets are exactly the
block chains (census tight widths ⊆ {2}). A self-contained path-model proof of the
hard direction is GAP-W2 (§8); the path model above is the precise setting for it.

**Corollary (series transparency of δ, cited).** `δ(P ⊕ Q) = max(δ(P), δ(Q))`
(arXiv:1811.01500 §1). This is the balance-constant shadow of Lemmas 3.2–3.3 and
shows the equality problem reduces to series-indecomposable posets.

---

## 7. Computed verification faces (all numbers from code)

### 7.1 DP vs brute force (`verify_T1.py`)
For all 405 unlabeled posets on ≤6 elements, the shop ideal-DP pair counts
(`ideal_dp.pair_stats`) equal a from-scratch enumeration of all n! permutations
(`brute_pair_counts`): **checked=405, mismatch=0**. This grounds the DP used in the
census.

### 7.2 Recognizer vs constructor (`t1lib.recognize_blocks`)
For all 86 block chains of size ≤10, the canonical-form recognizer returns the
correct composition for both my constructor and the shop's: **checked=86, bad=0**.

### 7.3 Full census n≤8 (`desk1_verify_T1.py`, `desk1_census.json`)
Unlabeled counts match OEIS A000112 exactly (1,2,5,16,63,318,2045,16999).

| n | posets | tight | block(BC≥1) | interior-free | T1 violations | (★) violations | tight widths | min δ over non-BC |
|---|--------|-------|-------------|---------------|---------------|----------------|--------------|-------------------|
| 1 | 1      | 0     | 0           | 1             | 0             | 0              | —            | —                 |
| 2 | 2      | 0     | 0           | 1             | 0             | 0              | —            | 1/2               |
| 3 | 5      | 1     | 1           | 2             | 0             | 0              | {2}          | 1/2               |
| 4 | 16     | 2     | 2           | 3             | 0             | 0              | {2}          | 2/5               |
| 5 | 63     | 3     | 3           | 4             | 0             | 0              | {2}          | 4/11              |
| 6 | 318    | 5     | 5           | 6             | 0             | 0              | {2}          | 5/14              |
| 7 | 2045   | 8     | 8           | 9             | 0             | 0              | {2}          | 5/14              |
| 8 | 16999  | 12    | 12          | 13            | 0             | 0              | {2}          | 16/45             |

* **T1 and (★) hold for all 19,449 posets, zero violations.**
* Tight counts = t(n) = c(n)−1 where c(n)=c(n−1)+c(n−3) (compositions into {1,3}):
  0,0,1,2,3,5,8,12. (Note: the dossier's "13,21 for n=8,9" is a minor error; the
  correct values are 12,18, since the all-1 composition is a chain, not tight.)
* Every tight poset has width 2.
* Every non-block-chain poset has δ > 1/3 (min values above, all > 1/3), confirming
  the contrapositive of (★) and that there are no "near-misses" at or below 1/3
  outside the block chains. (The dossier's "min 3/8" is slightly high; the true
  minima decrease toward 1/3 with n, e.g. 16/45 ≈ 0.3556 at n=8.)
* **Independent rediscovery / cross-validation:** the n=8 minimum 16/45 is exactly
  Brightwell's famous extremal width-2 poset (arXiv:1706.04985 §6, arXiv:1709.05753
  §1.3: "the poset with the smallest known balance constant greater than 1/3",
  16/45 ≈ 0.3556). The census reproduces it from scratch. Smaller literature values
  (37/106 ≈ 0.349, and families → ≈0.3488) occur only at n>8, consistent with the
  n≤8 minimum being 16/45.

### 7.4 Series-parallel faces (`desk1_verify_SP.py`, `desk1_sp.json`, `desk1_sp_run.log`)
SP (N-free) census by series/parallel closure, canonical dedup:

| n | SP posets | tight | block(BC≥1) | interior-free | T1 violations | (★) violations |
|---|-----------|-------|-------------|---------------|---------------|----------------|
| 2 | 2         | 0     | 0           | 1             | 0             | 0              |
| 3 | 5         | 1     | 1           | 2             | 0             | 0              |
| 4 | 15        | 2     | 2           | 3             | 0             | 0              |
| 5 | 48        | 3     | 3           | 4             | 0             | 0              |
| 6 | 167       | 5     | 5           | 6             | 0             | 0              |
| 7 | 602       | 8     | 8           | 9             | 0             | 0              |
| 8 | 2256      | 12    | 12          | 13            | 0             | 0              |
| 9 | 8660      | 18    | 18          | 19            | 0             | 0              |

* **Theorem SP verified for all SP posets on ≤9 elements, zero violations.**
  (SP(4)=15=16−1: the unique non-SP poset on 4 elements is the N fence, which has
  δ=2/5, interior.) Tight(9)=18=t(9), confirming the dossier's "21" is an error.
* **Lemma X exhaustive:** all unordered block-chain pairs (Q,R) with |Q|+|R|≤12:
  **pairs_checked=1015, violations=0** (the only interior-free parallel pair is
  {chain2,chain1}=B3). This covers GAP-X's mixed case up to total size 12.
* **Composition-inheritance (Lemmas 3.2, P):** for series and parallel composites
  of size ≤9, every within-factor pair-probability equals the factor's own:
  **checked=2654, bad=0**.
* Exact-fraction examples (all computed): B3 δ=1/3 tight; B3⊕B3 e=9 δ=1/3 tight;
  B3⊔C1 has interior pair at 1/2 (Lemma 4.4: B3≠chain2); C3⊔C1 interior 1/2;
  N fence δ=2/5; antichain3 width 3 δ=1/2; S3 δ=1/2; 2+2 δ=1/2.

### 7.5 Direct verification of the new rigidity lemmas
* **Lemma 4.5** (chain_q⊔chain_r interior-free ⟺ {q,r}={1,2}): checked all
  1≤q≤r≤6 by DP faces — all 21 cases match (only (1,2) interior-free).
* **Lemma 4.4** (block-chain Q⊔point interior-free ⟺ Q=chain2): checked all block
  chains Q of size ≤8 (every composition into {1,3}) — **0 mismatches**.

### 7.6 Definitional counterexample
chain2: ideal-count c/total = 1/3 (would be "fair" under the dossier's definition),
extension-based e=1, fair pairs=0, tight=False. Confirms §1.2.

---

## 8. Gaps (named), and what would close them

* **GAP-MAIN (= (★) in general).** Interior-free ⟹ block chain for arbitrary
  posets. *Implies 1/3–2/3 (Prop 2.2), hence open.* Closing it would resolve a
  long-standing conjecture; not achievable here. This is the honest ceiling of T1.

* **GAP-X (Lemma X, mixed parallel case).** For block chains Q,R both of size ≥2
  with ≥1 B3 between them, Q⊔R has an interior pair. Verified for |Q|+|R|≤12.
  *Strategy to close:* combine Lemma R (expected ranks tile the middle third) with
  the chain–chain monotonicity of Lemma 4.5. For a cross pair (x∈Q,y∈R),
  `Pr[x<y]` is a bilinear form in the rank distributions of x and y; the row/column
  averages are `E[rank_R(y)]/(r+1)` and `1−E[rank_Q(x)]/(q+1)`. Lemma 4.3 forces
  some expected rank into the middle third on each side; one must show this forces
  some *individual* cross probability strictly inside (1/3,2/3), using that the
  g(i,j;q,r) surface is monotone in each index and cannot jump over the middle
  third without a small consecutive ratio (the mechanism of Lemma 4.5). The
  obstruction to a quick proof is that Q,R rank distributions are mixtures (B3
  blocks), so the clean single-chain monotonicity must be replaced by a
  mixture-aware argument.

* **GAP-W2 (self-contained width-2 proof).** The hard direction of Theorem W2 is
  cited from Aigner. A self-contained proof in the path model (§6) would amount to
  showing that a region avoiding interior path-ratios decomposes into unit cells
  and 2×1 rectangles — a transfer-matrix / local-rigidity argument on monotone
  paths. This is route (iii) of the task and is plausible but not carried out here.

* **Note on the dossier's route (ii) (peeling monotonicity).** The suggested
  "fair counts monotone under peeling" is not needed for the present approach and
  is in fact delicate (fair counts are not monotone under arbitrary peels). The
  composition-inheritance lemmas (3.2, P) replace it cleanly for series/parallel
  posets. For general posets the peeling recursion does not obviously preserve
  interior-freeness, which is another reason GAP-MAIN is hard.

---

## 9. Code appendix (frozen desk1 copies; collision-safe names)

The shared `theattempt-1204/` directory is written by several desks, so the
authoritative desk1 artifacts use `desk1_`-prefixed names (the generic
`verify_*.py`/`verify_*.json` names are collision-prone):

* `desk1_lib.py` — poset constructors (chain, ordinal_sum, disjoint_union, B1, B3,
  block_chain), canonical-lookup recognizer `recognize_blocks`, DP-face wrapper
  `dp_faces`, brute-face wrapper `faces_from_cnt`, width. Extends the shop
  `ideal_dp.BITS_CACHE` to n≤12 in-process (shop files untouched).
* `desk1_verify_T1.py` — recognizer-vs-constructor (86, bad=0); DP-vs-brute
  cross-check (405, mismatch=0); full census n≤8 (T1, (★), widths, min-δ);
  writes `desk1_census.json`, log `desk1_census_run.log`.
* `desk1_verify_SP.py` — SP census n≤9; Lemma X exhaustive pairs (size ≤12,
  1015/0); composition-inheritance (2654/0); exact-fraction examples;
  definitional counterexample; writes `desk1_sp.json`, log `desk1_sp_run.log`.

Run with `C:/Python313/python.exe desk1_verify_T1.py` (and `desk1_verify_SP.py`)
from this directory. All arithmetic is exact (`fractions.Fraction`); no floats are
used for any fairness comparison. Every number in §7 was produced by these runs.
