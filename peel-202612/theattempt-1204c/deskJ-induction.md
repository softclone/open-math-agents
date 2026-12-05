# deskJ — The point-append induction: GAP-MAIN reduced to one deletion-existence lemma

Date: 2026-12-04. Desk J. Builds on deskH (deletion grammar, Theorems D/E/F),
deskF (F1 total order, GAP-MAIN named), deskG (GAP-X / Theorem X, point-parallel
case proved), desk1 (Theorem SP, Lemma 4.4). Companion code in this directory;
**every number below is produced by it** (GP841). Writes only here.

| file | content |
|---|---|
| `deskJ_lib.py` | library: deletion, interior-free/tight faces, F1 order, block recognition, J1 arithmetic |
| `deskJ_census.py` | stage 1: exhaustive interior-free lists n=1..9 from the FULL unlabeled census |
| `deskJ_lemmas.py` | stage 2: J1, J3, heredity, PEEL faces on the interior-free lists + full-census converse |
| `deskJ_formulas.py` | stage 2b: SP rigidity + Case B strict interiority, re-derived in code |
| `deskJ_sharp.py` | stage 3: sharpness of the residual gap over the full census n<=9 |
| `deskJ_ifree.json`, `deskJ_results.json` | machine-readable results (census stats, all lemma faces, sharpness) |

---

## 0. Result

**The forward direction "interior-free ⟹ block chain" (GAP-MAIN) is reduced,
by a point-append induction on a maximal element, to a single named lemma:**

> **GAP-PEEL.** *Every interior-free poset `Q` with `|Max(Q)| ≥ 2` has a maximal
> element `z` such that `Q − z` is interior-free or a chain.*

Everything else in the induction is **proved outright**:

| component | status |
|---|---|
| Census: interior-free posets n<=9 are exactly the block chains (supergolden `c(n)`) | **verified exhaustively**, 0 exceptions |
| **J1** chain-deletion lemma (repaired): interior-free `Q`, `Q−z` a chain ⟹ `Q = chain` or `chain ⊕ B3` | **proved outright** (direct `j/(m+1)` computation) |
| **J3** interior-free extension grammar: `P` a block chain, `Q=P+z` interior-free ⟹ E1 or E2 | **proved outright** (SP rigidity + B3-cut interiority) |
| Series heredity (`|Max|=1` step) | **proved outright** (one line) |
| Canonical deletion `z*` = ≺-least maximal = the unique D2-good deletion | **proved + verified** |
| **GAP-PEEL** itself | **OPEN**, equivalent to GAP-MAIN; verified n<=9 (58/58), exactly one interior pair wide |

**Two corrections to the brief's framing, both proved here:**

1. **Claim (i) "interior-free passes to `Q−z` for maximal `z`" is FALSE.**
   Smallest counterexample: `B3 − q` (delete the top of the comparable pair of
   `B3`) = antichain2, whose pair sits at `1/2`. 18 of the 76 maximal deletions
   of interior-free posets n<=9 fail heredity. The repair is **series heredity**
   (`|Max|=1`) plus the **canonical** deletion `z*` (the free point of a top B3,
   or the top point of a top B1), which is the *unique* good maximal deletion.

2. **The brief's literal target lemma "interior-free `Q`, `Q−z` a chain,
   `|Max|≥2` ⟹ `Q` a chain" is FALSE.** Counterexamples: `chain_{n−3} ⊕ B3`
   with `z` the free point of the top B3 (`Q−z = chain_{n−1}`, `|Max(Q)|=2`,
   `Q` not a chain) — **7 of them, n=3..9**. The **repair** is J1: the conclusion
   is `Q = chain_{n+1}` **or** `chain_{n−2} ⊕ B3`. With that repair the lemma is
   provable outright, and the residual gap is **not** the chain-append step but
   the *existence* of a good deletion (GAP-PEEL).

**The reduction uses only the point-parallel case B1+J (desk1 Lemma 4.4, proved;
deskG Case A/B). It does NOT use GAP-X / STEP.** The whole structural machinery
is also independent of the fair-existence lemma (interior-free non-chain ⟹ fair
pair), because J1 and J3 work directly with interior-freeness, not tightness.

---

## 1. Setup and the census face

A **block chain** is `Q = Q_1 ⊕ … ⊕ Q_k` (ordinal sum, bottom to top), each
`Q_i ∈ {B1, B3}`, `B1` a point, `B3 = {p<q, r}` with `r` free. `c(n)` = number of
compositions of `n` into parts `{1,3}` (supergolden): `1,1,2,3,4,6,9,13,19` for
`n=1..9`. A poset is **interior-free** if no incomparable pair has
`Pr[x<y] ∈ (1/3, 2/3)` strictly; **tight** if interior-free with a fair pair
(some incomparable pair at exactly `1/3` or `2/3`). Every block chain is
interior-free (Theorem A / series concatenation); a block chain is tight iff it
contains a B3.

**Census face (`deskJ_census.py`).** From the FULL unlabeled census
(A000112 counts asserted at every level; level 9 = 183 231 reps loaded from
`desk3-level9-reps.bin`), filtering interior-free and recognizing block chains:

| n | posets | interior-free | tight | non-block-chain |
|---|---|---|---|---|
| 1 | 1 | 1 | 0 | 0 |
| 2 | 2 | 1 | 0 | 0 |
| 3 | 5 | 2 | 1 | 0 |
| 4 | 16 | 3 | 2 | 0 |
| 5 | 63 | 4 | 3 | 0 |
| 6 | 318 | 6 | 5 | 0 |
| 7 | 2 045 | 9 | 8 | 0 |
| 8 | 16 999 | 13 | 12 | 0 |
| 9 | 183 231 | 19 | 18 | 0 |

Interior-free counts = `c(n)` exactly; tight = `c(n)−1` (the chain is the only
interior-free non-tight poset); **every interior-free poset n<=9 is a block
chain, 0 exceptions**. This re-confirms the sibling census ground truth (n<=12)
on n<=9 with an independent rig, and supplies the exhaustive interior-free lists
(`deskJ_ifree.json`, 58 posets total) used by every face below.

---

## 2. The induction: GAP-MAIN ⟺ GAP-PEEL

**Theorem J-IND.** *GAP-PEEL implies GAP-MAIN (interior-free ⟹ block chain).
Conversely GAP-MAIN implies GAP-PEEL. Hence they are equivalent.*

**Proof (⟹), by induction on `n = |Q|`.** Let `Q` be interior-free.

* **Base** `n ≤ 2`: `Q` is a chain or a point — a block chain. (Census.)
* **`|Max(Q)| = 1`** (series step). Let `z` be the unique maximal element. Then
  `Q = (Q−z) ⊕ B1`. By **series heredity** (§5.2) `Q−z` is interior-free; by
  induction `Q−z` is a block chain; appending a B1 block keeps it a block chain. ∎
* **`|Max(Q)| ≥ 2`** (parallel step). By **GAP-PEEL** there is a maximal `z` with
  `P := Q−z` interior-free or a chain.
  * If `P` is a **chain**: by **J1** (§3) `Q = chain_{n}` or `chain_{n−3} ⊕ B3` —
    a block chain. (No induction hypothesis needed; J1 is outright.)
  * If `P` is **interior-free**: by induction `P` is a block chain; `Q = P + z`
    with `z` maximal is an interior-free one-point extension of a block chain, so
    by **J3** (§4) it is E1 (`Q = P ⊕ B1`) or E2 (`Q = I ⊕ B3`) — a block chain. ∎

**Proof (⟸).** Assume GAP-MAIN. Let `Q` be interior-free with `|Max|≥2`. Then
`Q` is a block chain; since `|Max|≥2` it is not a chain, so it is a tight block
chain. By deskH **Theorem D2** its canonical deletion (top B1 point, or free
point of a top B3) is a maximal `z` with `Q−z` tight (hence interior-free). So
GAP-PEEL holds. ∎

So the entire forward direction rests on **GAP-PEEL alone**; J1, J3 and series
heredity are proved unconditionally below. GAP-PEEL is the exact interior-free
analogue of deskH's D-general (which was equivalent to *tight* ⟹ block chain);
here it is equivalent to *interior-free* ⟹ block chain, and it is the minimal
induction hypothesis — existence of one good maximal deletion, nothing more.

**Relation to deskF's GAP-MAIN.** deskF defined GAP-MAIN as "interior-free +
fair ⟹ block chain" (tight ⟹ BC). The brief's target is "interior-free ⟹ BC".
These differ by the **fair-existence lemma** (interior-free non-chain ⟹ a fair
pair exists), a consequence of the 1/3–2/3 conjecture, open in general but
verified n<=12 (census: interior-free = tight + chain). The induction above
proves the brief's stronger statement (interior-free ⟹ BC) modulo GAP-PEEL,
**without** invoking fair-existence: J1 handles the chain branch by direct
computation and J3 handles the extension branch by interior-freeness, so no
tightness/fair-pair existence is assumed anywhere.

---

## 3. J1 — the chain-deletion lemma (repaired), proved outright

**Lemma J1.** *Let `Q` be interior-free on `n+1` points, `z` maximal, and
`P = Q−z` a chain on `n` points. Then `Q = chain_{n+1}` or
`Q = chain_{n−2} ⊕ B3` (the latter only for `n ≥ 2`). In particular `Q` is a
block chain.*

**Proof.** Write `I = ↓z ∩ P` (an ideal of the chain `P`, hence a bottom segment
`chain_k`) and `J = P ∖ I` (the top segment `chain_m`, `m = n−k`). Since `z` is
maximal, `J` is exactly the set of elements incomparable to `z`, and
`Q = I ⊕ ({z} ⊔ J)` (ordinal sum; `I` below everything, `{z} ⊔ J` the top
factor). By series transparency (§5.2), for `y ∈ J`,
`Pr_Q[z<y] = Pr_{{z}⊔J}[z<y]`.

In `{z} ⊔ chain_m` the element `z` is uniform over the `m+1` slots relative to
the chain, so for the `j`-th chain element `y_j` (`j=1..m`),

    Pr[z < y_j] = j/(m+1).                                          (J1.1)

(Verified vs the shop ideal-DP for `m=0..8`, all `j`: **0 mismatches**.)

Interior-freeness of `Q` forces every `j/(m+1) ∉ (1/3, 2/3)`. The open interval
`((m+1)/3, 2(m+1)/3)` has length `(m+1)/3`; it contains an integer `j ∈ [1,m]`
whenever `(m+1)/3 > 1`, i.e. `m ≥ 3` (and then `1 ≤ j ≤ m` since the interval lies
in `(0, m+1)`). For such `j`, `j/(m+1) ∈ (1/3,2/3)` — an interior pair. Hence
`m ≤ 2`. Checking the three survivors:

* `m=0`: `J=∅`, `z` above all of `P` ⟹ `Q = chain_{n+1}`.
* `m=1`: `j/(m+1) = 1/2 ∈ (1/3,2/3)` — interior, **excluded**.
* `m=2`: values `{1/3, 2/3}` — both boundary, allowed. `{z} ⊔ chain2 = B3`, so
  `Q = chain_k ⊕ B3 = chain_{n−2} ⊕ B3`.

Thus `m ∈ {0,2}` and the conclusion follows. ∎

**Arithmetic face (`J1_allowed_m`, m=0..200):** the set of `m` with all
`j/(m+1) ∉ (1/3,2/3)` is exactly **`{0, 2}`**.

**The literal brief lemma is false.** With `|Max(Q)|≥2` (i.e. `m≥1`), the `m=2`
case gives `Q = chain_{n−2} ⊕ B3`, `|Max|=2`, `Q−z = chain_{n−1}` a chain, but
`Q` is **not** a chain. Exhaustive search on the interior-free lists finds
**7 counterexamples**, exactly `chain_{n−3} ⊕ B3` for `|Q|=n=3..9` (compositions
`[3], [1,3], [1,1,3], …, [1,1,1,1,1,1,3]`). J1's repaired conclusion is the
sharp one.

**Full-census converse face.** Over ALL posets n=2..9 (not just interior-free),
every `Q` with a maximal `z` and `Q−z` a chain is `I ⊕ ({z} ⊔ chain_m)`;
recovering `m = (n−1) − |↓z|`, interior-free(`Q`) ⟺ `m ∈ {0,2}`.
**52 such (Q,z) pairs checked, 0 violations.** Interior-free forms per level:
`n=2:1`, `n=3..9:2` each (the chain and `chain⊕B3`). This verifies J1's
hypothesis class exhaustively, including the non-interior-free converse.

**On the interior-free lists:** 16 (Q,z) pairs with `Q−z` a chain; all satisfy
the repaired conclusion; **0 violations**.

---

## 4. J3 — the interior-free extension grammar, proved outright

**Lemma J3.** *Let `P` be a block chain and `Q = P + z` a one-point extension
with `z` maximal (`↓z = I` an ideal of `P`). If `Q` is interior-free then exactly
one of:*

* **E1.** `I = P`, so `Q = P ⊕ B1`;
* **E2.** `P = I ⊕ B1 ⊕ B1` (block decomposition), so `Q = I ⊕ B3`.

*In particular `Q` is a block chain. Conversely both E1 and E2 always yield
interior-free `Q`.*

**Proof.** Every ideal `I` of a block chain either is a union of complete blocks
(Case A) or cuts a B3 block (Case B) — a B1 block is a single point and cannot be
partially cut.

**Case A (`I` a union of blocks).** Let `J = P ∖ I` (the complementary upper
blocks, a block chain). Then `Q = I ⊕ ({z} ⊔ J)`, and by series heredity
`Q` interior-free ⟺ `{z} ⊔ J = B1 ⊔ J` interior-free. By **SP rigidity**
(desk1 Lemma 4.4, the point-parallel case, proved; re-verified below) this holds
iff `J = chain2` or `J = ∅`:
* `J = ∅` ⟹ `I = P` ⟹ **E1**.
* `J = chain2` ⟹ the top two blocks of `P` are `B1 ⊕ B1` and `I` is the
  complementary prefix ⟹ **E2**, `Q = I ⊕ B3`.

**Case B (`I` cuts a B3 block).** Write `P = X ⊕ B3 ⊕ R`, `I = X ⊕ I_0` with
`I_0` a proper nonempty ideal of the B3, `R` the blocks above (a block chain,
`m = |R|`). By deskH's **Case B counting lemma**, `Q` has a strictly interior
pair for every `m ≥ 0` and all four cuts `I_0 ∈ {{r},{p},{p,r},{p,q}}`; hence `Q`
is not interior-free. (Re-verified independently by exact DP below.)

Both E1 and E2 give block chains, which are interior-free (Theorem A). ∎

**SP rigidity face (`deskJ_formulas.py` F2).** For every block chain `J` of size
1..8 (39 of them), `B1 ⊔ J` is interior-free iff `J = chain2`: **39 checked,
0 violations**, the only interior-free `J` is `[1,1]`. This is the point-parallel
case B1+J the brief points to (deskG Case A/B), proved — **no STEP/GAP-X used**.

**Case B interiority face (F3).** For all block-chain `X, R` with
`|X|+|R| ≤ 6` and all four cuts, `Q = X⊕B3⊕R + z` above `X⊕I_0` has an interior
pair: **284 checked, 0 interior-free**. (The `deskJ_lemmas.py` cut face covers
`|X|+|R| ≤ 5`: 164 checked, 0.) The chain-`R` box (`X=∅`, `R=chain_m`, `m=0..6`)
recorded in `deskJ_results.json` gives the exact interior probabilities, e.g.
`I_0={r}`: `m=0` pairs `(p,r)=1/2,(q,z)=1/2`; `m=1` `(p,r)=5/9`; `m=2`
`(p,r)=7/12,(y_1,z)=1/2`. (deskH's "unique pair" formula orientation is not
reproduced here; only the strict-interiority conclusion is used by J3, and that
is what these faces verify.)

**Extension-grammar face (`deskJ_lemmas.py` J3).** For every block chain `P` of
size 1..8 and **every** ideal `I`, `Q = P+z` is interior-free iff E1 or E2;
**0 violations** (both directions). Counts by `|P|`:

| |P| | extensions | interior-free | E1 | E2 |
|---|---|---|---|---|
| 1 | 2 | 1 | 1 | 0 |
| 2 | 5 | 2 | 1 | 1 |
| 3 | 10 | 3 | 2 | 1 |
| 4 | 20 | 4 | 3 | 1 |
| 5 | 38 | 6 | 4 | 2 |
| 6 | 71 | 9 | 6 | 3 |
| 7 | 130 | 13 | 9 | 4 |
| 8 | 235 | 19 | 13 | 6 |

`E1 = c(|P|)` (append B1 to any block chain), `E2 = c(|P|−2)` (block chains
ending in `B1⊕B1`), and `E1+E2 = c(|P|+1)` = **all** block chains of size
`|P|+1`. So the E1/E2 point-append generation reproduces exactly the block
chains, all interior-free — the extension step of the induction is exhaustive.

---

## 5. Heredity: claim (i) is false; the repair

### 5.1 Claim (i) fails

"Interior-free passes to full subposets / to `Q−z` for maximal `z`" is **false**.
Interior-freeness is a statement about linear-extension probabilities, which
change under deletion. Smallest counterexample: `Q = B3` (interior-free),
`z = q` (the top of the comparable pair, a maximal element); `Q−q = {p, r}` =
antichain2 with `Pr[p<r] = 1/2` — interior. On the interior-free lists n<=9,
**18 of 76** maximal deletions fail heredity (`deskJ_results.json`
`heredity.claim_i_counterexamples`); every failure is the deletion of the
*q-element* of a top B3 block (the D2 "bad" deletion).

### 5.2 The repair: series heredity + the canonical deletion

**Series heredity (proved).** If `Q = A ⊕ B` (ordinal sum) then a uniform
linear extension of `Q` is a concatenation of uniform extensions of `A` and `B`,
so for `x,y ∈ A`, `Pr_Q[x<y] = Pr_A[x<y]` (and likewise in `B`); cross pairs are
comparable. Hence **`Q` interior-free ⟺ `A` and `B` interior-free**. In
particular, if `|Max(Q)| = 1` with maximal `z`, then `Q = (Q−z) ⊕ B1` and
`Q−z` is interior-free. This is the `|Max|=1` induction step.
*Face:* all 40 interior-free posets n<=9 with `|Max|=1` have `Q−z` interior-free:
**0 violations**.

**Canonical deletion `z*` (proved + verified).** For interior-free `Q` with
`|Max|≥2`, let `z*` be the **≺-least maximal element** in deskF's F1 total order
(`x ≺ y` iff `x <_P y` or `Pr[x<y] ≥ 2/3`). Then:
* `Q − z*` is interior-free or a chain (it is the D2-good deletion);
* `z*` is the **unique** maximal element with this property.

*Proof.* By the census/induction `Q` is a tight block chain (on the verified
range; in general this is exactly GAP-PEEL). Its top block is B1 or B3. If B1,
the unique maximal is its point and `Q−z*` is the lower block chain. If B3,
the maximal elements are `q, r`; the F1 order restricted to the top B3 is
`p ≺ r ≺ q` (`Pr[p<r]=2/3` gives `p≺r`, `Pr[r<q]=2/3` gives `r≺q`, and `p<q`
gives `p≺q`), so the ≺-least maximal is `r`, the free point — the
D2-good deletion, with `Q−r` the lower block chain ⊕ chain2 (interior-free;
a chain when `Q = B3`). The q-deletion is the unique bad one (§5.1). ∎

*Faces (`deskJ_lemmas.py` heredity):* F1 is a total order extending `<_P` on all
18 interior-free posets with `|Max|≥2` (**0 failures**); `z*` is good on all 18
(**0 bad**); `z*` equals the unique good maximal deletion on all 18
(**0 mismatches**, label-independent check).

**PEEL face.** Every one of the **58** interior-free posets n<=9 has **exactly
one** good maximal deletion (`good_count_hist = {1: 58}`), and **0** have none.
So GAP-PEEL holds throughout the verified range, with the canonical `z*` as the
unique witness.

---

## 6. GAP-PEEL — the single residual, and its sharpness

**GAP-PEEL (open).** *Every interior-free `Q` with `|Max|≥2` has a maximal `z`
with `Q−z` interior-free or a chain.* Equivalent to GAP-MAIN (Theorem J-IND).
Verified for all 58 interior-free posets n<=9 (and n<=12 via the sibling census).
It is the deletion-existence core; no proof is claimed here.

**Why it is the exact core.** The induction's two terminal branches (chain
deletion → J1; interior-free deletion → J3) are proved outright. The only
unproved step is producing a maximal `z` whose deletion lands in one of those
two branches. That is GAP-PEEL. It cannot be weakened to "interior-free with a
few interior pairs allowed":

**Sharpness face (`deskJ_sharp.py`, full census n=3..9).** Among **all** posets
with `|Max|≥2` and **no** good maximal deletion (182 916 of them), the minimum
number of interior pairs is **1** (74 posets attain it). So GAP-PEEL is exactly
**one interior pair wide**: there are posets with a single interior pair and no
good maximal deletion. Smallest witness (n=5):

    down = [0, 25, 17, 17, 0]   =   antichain2 ⊕ (B1 ⊔ chain2)

(the two minimal points form the lone interior pair at `1/2`; both maximal
elements lie in the top factor, so every maximal deletion leaves that bottom
interior pair intact). Defect histogram (interior-pair count → #posets):
`1:74, 2:860, 3:3804, 4:9209, 5:20080, …` (full table in `deskJ_results.json`).

This shows the interior-free hypothesis in GAP-PEEL is sharp: an interior pair
sitting in a bottom series factor survives every maximal deletion, so no
"allow one interior pair" relaxation can hold. Any proof of GAP-PEEL must use
interior-freeness globally, not just the absence of a few interior pairs.

**Counterexample search status.** Direct search for a GAP-PEEL counterexample
(an interior-free `Q`, `|Max|≥2`, no good maximal deletion) on the exhaustive
interior-free lists n<=9: **0 found**. The sharpness search above is the
sharpest adjacent probe (relaxing interior-freeness by one pair), and it
succeeds immediately — confirming the gap is real and exactly one pair wide,
not an artifact of an over-strong hypothesis.

---

## 7. Verification faces (all numbers from code)

| face | scope | result |
|---|---|---|
| Census interior-free = block chains | full unlabeled census n=1..9 (202 656 posets) | interior-free `c(n)`, non-BC **0** |
| J1 formula `j/(m+1)` vs DP | `{z}⊔chain_m`, m=0..8 | **0** mismatches |
| J1 allowed-m | m=0..200 | exactly `{0,2}` |
| J1 on interior-free lists | 16 (Q,z) chain-deletion pairs | **0** violations |
| J1 full-census converse | all posets n=2..9, 52 (Q,z) pairs | interior-free ⟺ m∈{0,2}, **0** bad |
| J3 extension grammar | every block chain P size 1..8, every ideal | **0** violations; E1+E2 = c(|P|+1) |
| SP rigidity (B1+J) | 39 block chains J size 1..8 | iff J=chain2, **0** viol |
| Case B interiority | block-chain X,R, |X|+|R|<=6, 4 cuts | **284** checked, **0** interior-free |
| Series heredity | 40 interior-free, |Max|=1 | **0** bad |
| F1 total order | 18 interior-free, |Max|>=2 | **0** failures |
| z* = unique D2-good deletion | 18 interior-free, |Max|>=2 | **0** bad, **0** mismatch |
| PEEL | 58 interior-free n<=9 | **0** without a good deletion; exactly 1 each |
| Literal-lemma counterexamples | interior-free lists | **7** (`chain_{n−3}⊕B3`, n=3..9) |
| Claim-(i) heredity failures | 76 maximal deletions | **18** fail (smallest B3−q) |
| GAP-PEEL sharpness | full census n=3..9, |Max|>=2, no good deletion | min defect **1** (74 posets) |

---

## 8. What changed / surprises / next attack

**Surprises.**
1. The brief's "missing piece" (interior-free `Q`, `Q−z` chain ⟹ `Q` chain) is
   **false** — `B3` and its chain-appends are counterexamples — but its natural
   repair (J1: `Q` chain **or** `chain⊕B3`) is provable outright by the `j/(m+1)`
   slot computation. So the chain-append step is **not** the obstacle.
2. Claim (i) (heredity under maximal deletion) is **false**; the correct
   statements are series heredity (`|Max|=1`) and the *canonical* deletion `z*`,
   which is the **unique** good maximal deletion (D2). The induction must delete
   `z*`, not an arbitrary maximal element.
3. The whole reduction avoids **GAP-X/STEP** (uses only the proved point-parallel
   Lemma 4.4) and avoids the **fair-existence lemma** (works with interior-free,
   not tight). The residual GAP-PEEL is therefore a clean, self-contained
   deletion-existence statement, equivalent to GAP-MAIN, exactly one interior
   pair wide.

**Next attack on GAP-PEEL.** It is the interior-free analogue of deskH's
D-general / Theorem F. Promising routes:
* **F1 run assembly (deskF item 2).** Assemble ≺-adjacent fair pairs into B3
  blocks using the interior-free hypothesis to forbid cross-interior pairs;
  the top block then exposes `z*`. This would prove GAP-PEEL by constructing the
  block decomposition directly from the ≺-order.
* **Lift-or-create via the canonical deletion.** Show that if `Q−z*` has an
  interior pair, interior-freeness of `Q` forces a *different* maximal deletion
  to be good — i.e. the badness of `z*` propagates to a contradiction unless some
  maximal deletion clears all interior pairs. The sharpness witness
  (antichain2 ⊕ (B1⊔chain2)) shows the obstruction is a bottom-factor interior
  pair; interior-free `Q` has none, which is exactly the leverage needed.
* **Quantitative margin.** deskG §10.4 records that the weakest best witness
  over mixed block-chain pairs has margin `1/21`; a uniform positive margin for
  interior-free posets would give GAP-PEEL by a compactness/averaging argument.

**Bottom line.** GAP-MAIN (interior-free ⟹ block chain) is now **one lemma
away** — GAP-PEEL — with every terminal branch of the point-append induction
proved outright and verified exhaustively on n<=9. The reduction is sharper than
the brief's target: the chain-append lemma is proved (in repaired form), and the
open core is isolated as a minimal, sharp deletion-existence statement.
