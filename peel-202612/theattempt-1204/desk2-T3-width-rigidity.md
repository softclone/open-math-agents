# Desk 2 / T3 — Width 2 and rigidity for tight posets

**Desk:** structural support theorems (T2+T3+T5), seat `deepseek-flash`, 2026-12-04.
**Targets:** T3 (`tight => width 2`, `tight => |Aut| = 1`), with the neighbouring pieces
of T1 that T3 has to hand over.
**Status in one line:** `|Aut| = 1` is **proved** (Theorem 3.1, complete proof, no gap).
`width <= 2` is **not proved and cannot be proved from the fair-pair condition alone without
settling a known open problem** — §5 says exactly which one, and §6 gives the exhaustive
verification that stands in for the proof (`n <= 9`, *all* unlabeled posets, not just tight ones).

**GP841:** every number in this file is printed by the scripts listed in §8. Nothing is retyped
from the dossier except where explicitly marked "shop measurement".

---

## 0. What the rig actually computes (a definition repair)

The dossier §0 defines

```
c = |{I in J(P): x in I, y not in I}|,   total = |J(P)|
```

That is **not** the quantity `ideal_dp.pair_stats` produces, and it is not the quantity the
census counts. The rig computes

```
total   = e(P)                    = # linear extensions of P        (ideal_dp.ideal_face2 "total")
cnt[x*n+y] = # linear extensions in which x precedes y
```

via the cut identity `cnt[x*n+y] = sum over ideals D with x in D and y minimal in P\D of
e(D)*e(P\D-y)`, which is the standard "y is placed next, x already placed" decomposition.
`pair_stats` then declares `{x,y}` **fair** iff `3c >= total` and `3c <= 2total` for the single
orientation `x<y` in label order. Because `p(x,y) + p(y,x) = 1`, fairness is orientation-free.

So, with `p(x,y) := cnt[x*n+y]/total = Pr[x before y in a uniform random linear extension]`,

| shop word | mathematical object |
|---|---|
| fair pair | `min(p, 1-p) >= 1/3`, i.e. `p in [1/3, 2/3]` |
| interior fair pair | `1/3 < p < 2/3` |
| tight | no pair with `1/3 < p < 2/3`, and at least one pair with `p in {1/3, 2/3}` |
| `linExt(P)` | `e(P)`, the number of linear extensions |

`tight` is therefore exactly the statement

```
delta(P) := max over unordered pairs {x,y} of min(p(x,y), p(y,x))  =  1/3 ,
```

i.e. **`P` is an extremal poset of the Kislitsyn 1/3-2/3 problem, with the extremal value
attained.** (`delta` is the "balance constant" of the literature.) That identification is the
single most important thing in this memo: it tells us which theorems already exist (§1) and
which do not (§5).

**Verified, not assumed** (`exp1_boundary.py`, face A): for all 4450 labeled posets at
`n = 4, 5`, `cnt[x*n+y]/total` equals the brute-force permutation count of extensions with
`x` before `y`: **0 mismatches**.

---

## 1. What the literature already owns

Booked here so the desk does not re-derive it, and because it fixes the honest status of T3.

* **(Linial 1984)** Every poset of width 2 has a 1/3-balanced pair. Quoted as Theorem 6.1 in
  Olson–Sagan, *On the 1/3–2/3 Conjecture*, arXiv:1706.04985 (2018).
* **(Aigner 1985)** Posets of width 2 fall into exactly two classes: either `P` is a **linear
  (ordinal) sum of copies of the singleton and of `T`**, or `P` has a pair with
  `1/3 < p < 2/3`. Quoted in the same paper, §6. `T` is the 3-element poset with a single
  relation, i.e. the shop's `B3 = chain_2 ⊔ chain_1`.
* **(Olson–Sagan 2018, §2)** A poset with an automorphism containing a 2-cycle is
  1/2-balanced (has a pair with `p = 1/2`).
* The 1/3–2/3 conjecture itself is **open**; the best general bound is
  `(5-sqrt5)/10 <= p <= (5+sqrt5)/10` (Brightwell–Felsner–Trotter 1995), i.e. `~0.2764`.

Consequences for this desk:

1. **Aigner's theorem is the `=>` direction of the shop's structure theorem, restricted to
   width 2.** "Interior-pair-freeness forces the ordinal-sum-of-{B1,B3} form" is *already a
   theorem* once width 2 is known. The shop's T1 prime target is therefore: *reduce to width 2*.
2. The literature says the general classification of `delta(P) = 1/3` posets is **not known**:
   "the only known posets that have a balance constant of 1/3 are the linear sums of singletons
   and T ... they can be proven to be the only extreme cases with width two."
3. Therefore T3's width claim is exactly the missing reduction, and §5 shows it is at least as
   hard as the 1/3–2/3 conjecture *if stated without the boundary hypothesis*.

---

## 2. Lemmas

Throughout, `P` is a finite poset, `e(P) = |L(P)|`, and for distinct `x,y`

```
p(x,y) = Pr[x before y] = |{L in L(P): x <_L y}| / e(P).
```

For `x < y` (comparable) `p(x,y) = 1`; for `x || y` one has `0 < p(x,y) < 1` (Lemma 2.2).

### Lemma 2.1 (moved elements are incomparable)

If `sigma in Aut(P)` and `sigma x != x`, then `x || sigma x`.

*Proof.* If `x < sigma x` then applying `sigma` repeatedly gives
`x < sigma x < sigma^2 x < ... < sigma^k x = x` (where `k = ord(sigma)`), a cycle in a strict
partial order. If `sigma x < x`, the same chain read backwards. So neither, i.e. `x || sigma x`.
`[]`

### Lemma 2.2 (full support on an antichain)

Let `A` be an antichain of `P` and `tau` any linear order of `A`. Then `P + tau` (P with the
relations of `tau` added) is acyclic; hence it has a linear extension, and that extension is a
linear extension of `P` inducing `tau` on `A`. In particular **every** order of `A` occurs with
positive probability.

*Proof.* Suppose the transitive closure of `<_{P} ∪ tau` has a cycle. Each `tau`-relation joins
two elements of `A`; no `<_{P}`-chain can have both endpoints in `A` (that would make two
elements of `A` comparable). Hence in the cyclic sequence of `A`-elements visited by the cycle,
consecutive `A`-elements can only be joined by `tau`-steps, so the cycle consists of
`a_1 <_tau a_2 <_tau ... <_tau a_m <_tau a_1` — impossible in a linear order. `[]`

*Machine check:* `n = 5`, all 3550 triples that are antichains, all 6 orders realised
(brute-force permutation count); `n = 6`, all 1,538,280 embeddings `P + tau` acyclic
(`exp6_lemmas.py`).

### Lemma 2.3 (strict three-antichain inequality)

For every 3-element antichain `{a,b,c}` of `P`:

```
1  <  p(a,b) + p(b,c) + p(c,a)  <  2.
```

*Proof.* For a linear extension `L`, let `o(L)` be the induced order on `{a,b,c}`. Of the three
cyclic pairs `(a,b), (b,c), (c,a)`, exactly two are ascending when `o` is one of
`abc, bca, cab`, and exactly one when `o` is one of `acb, cba, bac` (check the six cases).
Therefore, with `pi = Pr[o is cyclic]`,

```
p(a,b)+p(b,c)+p(c,a) = 2*pi + 1*(1-pi) = 1 + pi.
```

By Lemma 2.2 both cyclic and anti-cyclic orders have positive probability, so `0 < pi < 1`. `[]`

*Machine check:* 256,380 antichains at `n = 6`, zero failures of `1 < s < 2`; 3550 at `n = 5`.

**Where 1/3 and 2/3 come from.** Lemma 2.3 says the cyclic sum over a 3-antichain is strictly
between 1 and 2, and its proof shows the sum equals `1 + pi` where `pi` is the probability that
the three elements appear in cyclic order. The endpoints `1` and `2` would require `pi = 0` or
`pi = 1`, i.e. one whole class of relative orders to be impossible — which is exactly what
Lemma 2.2 forbids. The extremal *pair* values `1/3` and `2/3` are attained only in the `B3`
block (§4), where the third element of the block is comparable to exactly one of the two. This
is the structural reason the whole programme has a "3" in it, and it is also why the argument of
§3 works.

### Lemma 2.4 (dominant order)

Let `{a,b,c}` be a 3-antichain all of whose three pair-probabilities avoid `(1/3, 2/3)`
(i.e. each is `<= 1/3` or `>= 2/3`). Then, after relabelling,

```
p(a,b) >= 2/3,   p(b,c) >= 2/3,   p(a,c) >= 2/3.
```

*Proof.* For each pair exactly one orientation has probability `>= 2/3` (the two sum to 1 and
neither lies in the open band). This orients the triangle. If the orientation is cyclic, say
`a->b->c->a`, then `p(a,b)+p(b,c)+p(c,a) >= 2`, contradicting Lemma 2.3. A non-cyclic
orientation of a triangle is transitive, i.e. a linear order `a < b < c` with all three arrows
forward. `[]`

*Machine check (non-vacuous form, `exp7_summary.py`):* all 3-antichains whose three pair
probabilities are extreme — 120 at `n = 5`, 10,800 at `n = 6` — have a dominant order;
0 exceptions.

> **What Lemma 2.4 does and does not give.** It rules out the "cyclic" way of being extreme,
> which is the only way three elements could be mutually "usually later" than each other. It
> does **not** contradict the existence of a 3-antichain: the transitive pattern
> `p(a,b), p(b,c), p(a,c) >= 2/3` has cyclic sum `p(a,b)+p(b,c)+p(c,a) = p(a,b)+p(b,c)+1-p(a,c)`,
> which can sit strictly between 1 and 2 (e.g. `2/3 + 2/3 + 1/3 = 5/3`). That gap is exactly
> the gap in §5.

---

## 3. Rigidity: `tight => |Aut| = 1` (proved)

### Theorem 3.1

If `P` has no pair with `1/3 < p < 2/3`, then `Aut(P) = {id}`. In particular every tight poset
is rigid.

*Proof.* Suppose `sigma != id`, `k = ord(sigma) >= 2`.

**Case k = 2.** Every moved element lies in a 2-cycle `{x, sigma x}`, and by Lemma 2.1
`x || sigma x`. Since `sigma` is a bijection of `L(P)` that exchanges the events "`x` before
`sigma x`" and "`sigma x` before `x`", we get `p(x, sigma x) = 1/2`, which is interior.
Contradiction.

**Case k even, k >= 4.** Then `sigma^{k/2}` is a nontrivial involution, so it has a 2-cycle and
the previous case applies.

**Case k = 3.** `sigma` has an orbit `{x, sigma x, sigma^2 x}` of size 3. Its elements are
pairwise incomparable: if `sigma^i x < sigma^j x` with `j-i = d`, then iterating `sigma` gives
`sigma^m x < sigma^{m+d} x` for all `m`, and since `d` generates a nontrivial subgroup of
`Z/k`, some iterate returns to `x`, producing a cycle. By `sigma`-invariance of `p`,
`p(x,sigma x) = p(sigma x, sigma^2 x) = p(sigma^2 x, x) =: q`, so Lemma 2.3 gives
`1 < 3q < 2`, i.e. `q in (1/3, 2/3)`, interior. Contradiction.

**Case k odd, k >= 5.** Let `O = {x, sigma x, ..., sigma^{k-1} x}`, an antichain of size `k`
(same argument as above). Put `q_j = p(x, sigma^j x)` for `j = 1..k-1`. Then

* (pairing) `q_j + q_{k-j} = 1`, so under the hypothesis exactly one of `q_j, q_{k-j}` is
  `>= 2/3`; call `j` **big** if `q_j >= 2/3`, and let `S` be the set of big indices. Then
  `|S| = (k-1)/2` and `S` contains exactly one element of each pair `{j, k-j}`.
* (triples) for every decomposition `k = a+b+c` with `a,b,c >= 1`, the triple
  `{x, sigma^a x, sigma^{a+b} x}` is a 3-antichain whose three pair-probabilities are
  `q_a, q_b, q_c`; Lemma 2.3 gives `1 < q_a + q_b + q_c < 2`. Hence
  **(i)** every triple summing to `k` meets `S`, and **(ii)** no three elements of `S` sum
  to `k`.

*Upward closure.* For a split `(j, k-1-j)` of `k-1`, "both parts big" is equivalent to
`j in S` and `k-(j+1) in S`, which (by pairing) is equivalent to `j in S` and `j+1 notin S`.
If both parts are big then `(j, k-1-j, 1)` is a triple of `S`-elements summing to `k`, violating
(ii). Hence there is no `j` with `j in S` and `j+1 notin S`: **S is upward closed.**

*Sub-case 1 in S.* Then `S` is upward closed (just shown), so `1 in S` forces `S = {1,...,k-1}`,
contradicting `|S| = (k-1)/2 < k-1` for `k >= 3`.

*Sub-case 1 notin S.* Then for every split `(j, k-1-j)` at least one part is big (else
`(j, k-1-j, 1)` violates (i)), which again says `S` is upward closed; with
`|S| = (k-1)/2` this forces `S = {(k+1)/2, ..., k-1}`. But then the triple
`((k-1)/2, (k-1)/2, 1)` sums to `k` (as `k = 2m+1`, `m = (k-1)/2`) and has all parts
`<= (k-1)/2 < (k+1)/2`, so it misses `S`, violating (i).

All cases contradict the hypothesis, so no nontrivial automorphism exists. `[]`

**Numerical faces** (`exp6_lemmas.py`, `exp1_boundary.py`, `exp8_final.py`):
* `n = 5`: 6840 automorphism 2-cycles, **all** with `p = 1/2`; 1320 3-cycles, **all** with
  `p` strictly interior.
* `n = 6, 7, 8` over all unlabeled classes: classes with `|Aut| > 1` = 216 / 1315 / 10142;
  **every one** of them has an interior pair; tight posets with `|Aut| > 1`: **0**.
* The odd-order combinatorial lemma (`S` with one of each pair `{j,k-j}`, conditions (i)+(ii)) is
  checked exhaustively for `k = 5, 7, ..., 31`: **0** valid `S` at every `k` (`exp8_final.py` (e)).
* Shop-side: tight posets have `|Aut| = 1` at every `n = 3..11` (`peel_structure.py`), and the
  block model is rigid by construction (Corollary 4.3 below).

Note what was used: only "no pair is interior". The existence of a boundary pair is *not*
needed, so Theorem 3.1 is a statement about all posets with `delta(P) <= 1/3`.

---

## 4. The easy half of the classification, and what it buys

Write `B1 = (0)` (one point) and `B3 = (4,0,0)`, i.e. `chain_2 ⊔ chain_1` (`2 < 0`, `1` isolated).

### Lemma 4.1 (ordinal sums preserve and localise `p`)

If `P = Q ⊕ R` (every element of `Q` below every element of `R`), then
`L(P) = L(Q) x L(R)` (concatenation), `e(P) = e(Q)e(R)`, every cross pair is comparable
(`p = 1` or `0`), and for `x,y` inside one summand `p_P(x,y) = p_Q(x,y)`.

If `P = Q ⊔ R` (disjoint union) then `p_P(x,y) = p_Q(x,y)` for `x,y` in `Q`: the restriction of
a uniform extension of `P` to `Q` is a uniform extension of `Q`.

### Proposition 4.2 (block model => tight, rigid, width 2, `e = 3^{#B3}`)

Let `P = B_{a_1} ⊕ ... ⊕ B_{a_m}` with each `a_i in {1,3}` and at least one `a_i = 3`. Then

1. `width(P) = 2`;
2. `|Aut(P)| = 1`;
3. `e(P) = 3^{# {i : a_i = 3}}`;
4. every pair of `P` has `p in {0, 1/3, 2/3, 1}`; in particular no pair is interior and
   boundary pairs exist.

*Proof.* (1) width is additive over ordinal sums and `width(B3) = 2`.
(2) an automorphism preserves the block decomposition (the maximal proper ordinal summands are
canonical), `Aut(B1)` and `Aut(B3)` are trivial.
(3) Lemma 4.1 gives multiplicativity and `e(B3) = 3`, `e(B1) = 1`.
(4) by Lemma 4.1 it suffices to check `B3`: its three linear extensions are `2 0 1`, `2 1 0`,
`1 2 0`; hence `p(2,0) = 1`, `p(1,0) = 2/3`, `p(1,2) = 1/3`. `[]`

*Machine check* (`exp5_t2t5.py`): all block compositions at `n = 3..10` (1,2,3,5,8,12,18,27
classes) satisfy all four clauses; `|Aut| = 1`, `width = 2`, `e = 3^{#B3}` for every one.

### Corollary 4.3 (the reduction)

```
width(P) <= 2  and  no interior pair   ==>   P is an ordinal sum of B1 and B3
                                              (Aigner 1985)
```

Hence, for tight `P`:

```
tight + width 2  =>  block model  =>  |Aut| = 1, e(P) = 3^{#B3}, tight(n) = n! (c(n)-1).
```

So **the entire counting law of the programme is Aigner's theorem plus `width <= 2`.** Nothing
else is missing. That is why §5 matters.

---

## 5. The width step: exact status

### Proposition 5.1 (the width step is a known open problem in its natural form)

Consider the statement

```
(W2)   every finite poset with no pair p in (1/3, 2/3) has width <= 2.
```

`(W2)` implies the Kislitsyn 1/3-2/3 conjecture.

*Proof.* Let `P` be a non-chain. If some pair has `p in (1/3,2/3)` it is 1/3-balanced. Otherwise
`P` has no interior pair, so by `(W2)` `width(P) <= 2`, and by Linial's theorem every poset of
width 2 has a 1/3-balanced pair. `[]`

Since the conjecture is open (best bound `(5-sqrt5)/10`), `(W2)` is out of reach by local
arguments. This is not a defect of the proof attempt: the lemmas of §2 are sharp, and Lemma 2.3
*is* the strongest statement that 3-antichains alone can give.

### Proposition 5.2 (what T3 actually needs is weaker, and is still not available)

T3 needs only

```
(W1)   every *tight* poset (no interior pair AND a pair exactly at 1/3 or 2/3) has width <= 2.
```

`(W2) => (W1)`, and `(W1)` is not implied by the conjecture, so `(W1)` is genuinely weaker than
`(W2)`. I do **not** have a proof of `(W1)`. What I can state precisely:

* `(W1)` says precisely: *no poset of width `>= 3` has balance constant exactly `1/3`*. That is
  the extremal-classification statement the literature records as open beyond width 2 (width 2 is
  Aigner's theorem).
* Any proof of `(W1)` must use the **boundary** hypothesis essentially. The hypothesis "no
  interior pair" alone is not enough to run a local argument (Lemma 2.4 permits the transitive
  pattern `2/3, 2/3, 1/3` on a 3-antichain), and strengthening it to `(W2)` would prove the
  conjecture.
* Empirically the boundary hypothesis is doing work: at `n = 6`, 26,130 labeled posets have a
  boundary pair and width `>= 3`, but only 3,600 have (boundary pair AND no interior pair), and
  all 3,600 are width 2 (`exp1_boundary.py`).

### Where a proof of (W1) would have to bite

The one place where a boundary pair constrains a 3-antichain is the "common incomparable"
configuration. Measured (`exp4_local.py`): among tight posets at `n = 5, 6`, there are
**0** boundary pairs `(x,y)` and elements `z` with `z || x` and `z || y` (720 and 8,640 boundary
pairs examined). In non-tight posets the same configuration is common (1,320 and 51,720
occurrences). So the missing lemma is of the shape

```
(L6?)  p(x,y) = 2/3 with x || y  =>  no z with z || x and z || y      [in a tight poset]
```

which would already forbid 3-antichains through every boundary pair. I can prove the
*quantitative* shadow of `(L6?)` — `p(x,y) = 2/3` and `z || x, z || y` force
`p(y,z) + p(z,x) in (1/3, 4/3)` and a transitive winner pattern — but not the contradiction,
and no local identity I tested excludes the transitive pattern. `(L6?)` is therefore offered as
the sharpest open sub-lemma this desk can isolate.

*Attempted counterexample, for the record* (`exp2_cyclic.py`): the natural width-3 candidate is
the cyclic poset — three pairwise incomparable `x,y,z`, each made "late" by a private predecessor
(`w1 < y`, `w2 < z`, `w3 < x`). Computed: `e = 90`, `width 3`, and **all three** antichain pairs
sit at exactly `p = 1/2` (interior), so the candidate fails. The reason is instructive: the poset
has a reflection automorphism swapping two of the three antichain elements, which forces that pair
to `p = 1/2` (Theorem 3.1's mechanism), and 3-fold rotation spreads the value to all three. So a
width-3 tight poset would have to be completely asymmetric; none exists at `n <= 11`.

---

## 6. Exhaustive verification (my own, over *all* posets, unlabeled)

`exp3_unlabeled.py` runs canonical augmentation (`peel_memo.gen_unlabeled`) over **all**
isomorphism classes and evaluates every pair:

| n | classes (A000112) | tight | tight = block model | chain | all-extreme | non-tight with interior | widths of all-extreme |
|---|---|---|---|---|---|---|---|
| 7 | 2,045 | 8 | 8 / 8 | 1 | 9 | 2,036 | {1:1, 2:8} |
| 8 | 16,999 | 12 | 12 / 12 | 1 | 13 | 16,986 | {1:1, 2:12} |
| 9 | 183,231 | 18 | 18 / 18 | 1 | 19 | 183,212 | {1:1, 2:18} |

* `tight = c(n)-1` for `n = 7, 8, 9` (8, 12, 18), i.e. the law holds at the class level, and
  every tight class *is* a block model — no DROP, no EXTRA.
* **all-extreme = tight ∪ {chain}** at `n = 7, 8, 9` (9 = 8+1, 13 = 12+1, 19 = 18+1) and every
  all-extreme class has width `<= 2`. This is the strongest empirical form of `(W2)` at these
  levels: not "no tight of width `>=3`" but "no poset without interior pairs of width `>= 3`".
* Earlier levels agree: `n = 4, 5, 6` exhaustive labeled (`exp1_boundary.py`):
  all-extreme = 72, 480, 4320 = tight (48, 360, 3600) + `n!` (24, 120, 720).
* Shop measurements used as ground truth for `n = 10, 11` (27, 40 classes, blind-confirmed)
  and for `|Aut| = 1` / `width = 2` on the tight set at every `n <= 11`
  (`data/peel-block-reps.json`, `data/census-n8.json`, `data/n9-width2-summary.md`).

Reproduce: `python exp3_unlabeled.py 7|8|9 exp3-nN.json`, `python exp1_boundary.py`,
`python exp6_lemmas.py`, `python exp7_summary.py`.

---

## 7. Honest gap list

1. **`(W1)`/`(W2)` unproved.** The width step is the whole difficulty; §5 pins it to the open
   extremal classification. I did not find the proof, and I argue no local 3-antichain identity
   can give it.
2. **Aigner's theorem is quoted, not reproved.** The width-2 classification is taken from the
   literature (Aigner 1985, as quoted in Olson–Sagan arXiv:1706.04985 §6). If the desk wants a
   self-contained proof of T1, that proof has to be reconstructed — it is not in this memo.
3. **`(L6?)` is empirical.** The "no common incomparable for a boundary pair" statement is
   measured at `n <= 6` only (9,360 boundary pairs in tight posets: 720 at `n = 5`, 8,640 at
   `n = 6`), not proved.
4. **`delta(P) = 1/3` identification is definitional**, but relies on the §0 repair of the
   dossier's `total = |J(P)|` line, which is wrong as written; the rig's `total` is `e(P)`
   (verified by brute force).
5. Nothing here says anything about `n >= 12`; the `n = 12` prediction `59` rests on the
   classification, which rests on `(W1)`.

---

## 8. Files

| file | what it does |
|---|---|
| `desk2_lib.py` | profile / width / layered / block-model helpers; widens `ideal_dp.BITS_CACHE` so `ideal_face2` runs at `n >= 9` (it is 256-entry by default — this is a real bug for `n >= 9`) |
| `exp1_boundary.py` | pair-face vs brute force (4450 posets); labeled census `n = 4,5,6` with boundary/width cross-tabs |
| `exp2_cyclic.py` | the natural width-3 counterexample candidate: `e = 90`, width 3, all three antichain pairs at `p = 1/2` (reflection automorphism `(0 1)(3 5)`) |
| `exp3_unlabeled.py` | exhaustive unlabeled census `n = 7,8,9`: tight, block model, all-extreme, widths, interior histogram |
| `exp4_local.py` | local predicates around boundary pairs (P1..P5) in tight vs non-tight posets |
| `exp5_t2t5.py` | T2/T5 faces (see the other two memos) |
| `exp6_lemmas.py` | Lemma 2.2, 2.3, 2.4 checks; automorphism 2-/3-cycle checks; `|Aut|>1 => interior` at `n <= 8` |
| `exp7_summary.py` | widths of the 19 all-extreme `n = 9` classes; non-vacuous Lemma 2.4 check; tight ledger |
| `exp8_final.py` | level-dictionary equality (§T5), escape class vs JSON, `|Aut|` per escape level, `n = 6` all-extreme widths, odd-order `S`-lemma for `k = 5..31` |
