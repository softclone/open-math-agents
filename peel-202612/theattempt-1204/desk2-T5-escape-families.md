# Desk 2 / T5 — The escape-family law

**Desk:** structural support theorems (T2+T3+T5), seat `deepseek-flash`, 2026-12-04.
**Target:** `d(n) = Fib(n-1) - (c(n)-1) = 1, 3, 7, 15, 30` counts the "adjacent-2-level" width-2
posets that the Fibonacci 2-peel overcounts; state the exact class, prove the count, explain
`|Aut| = 8`.
**Result:** the class is stated exactly (§2), counted (§3: generating function, plus an
independent index identity), and its structure is proved (§4): a layered poset with level vector
`(a_1,...,a_k)` has interior pairs *exactly* the pairs inside a level, all at `p = 1/2`, and
`e(P) = |Aut(P)| = prod a_i!`. `|Aut| = 8` at `n = 8, 9` because every member has exactly three
2-levels (§5). At `n = 10, 11` the class splits into `|Aut| = 8` (20 members) and `|Aut| = 16`
(6 members), so "all escapes have `|Aut| = 8`" is an `n <= 9` phenomenon — stated honestly.

**GP841:** every number is printed by `exp5_t2t5.py` (section `== T5 ==`) and `exp7_summary.py`.

---

## 0. One correction before we start: "layers" are height levels, not summands

The shop's `data/peel-escape-families.json` records `layers_bottom_to_top` for each escape poset.
Those numbers are **level sizes of the height function** `h(x) = length of the longest chain
ending at x`, i.e. `a_j = #{x : h(x) = j}`. They are *not* the sizes of an ordinal-sum
decomposition. The distinction matters:

* `B3 = chain_2 ⊔ chain_1` has height levels `(2,1)` (bottom: the chain's bottom element together
  with the isolated element; top: the chain's top element) — but `B3` is **not** an ordinal sum of
  antichains, and `L.layers_of_layered(B3)` correctly returns `None`.
* The escape posets *are* ordinal sums of antichains (every element of level `j` is below every
  element of level `j+1`), so for them the height levels are the antichain summands. Verified:
  `height_levels(P) == layers_bottom_to_top` for all four measured escapes (`exp5`).

Everything below uses height levels for block posets and antichain levels for layered posets; for
layered posets the two coincide.

---

## 1. The level dictionary for tight posets (a bonus proof of `tight(n) = c(n)-1`)

Write a block composition `w in {1,3}^m` (bottom-to-top) and read off its height-level vector:
`1 |-> [1]` (a singleton block) and `3 |-> [2,1]` (the `B3` block). Concatenation of ordinal sums
concatenates level vectors, so

```
level vector of block_poset(w)  =  phi(w),    phi: 1 |-> 1,  3 |-> 2,1.
```

**Lemma 1.1.** `phi` is a bijection between

```
{ block compositions of n into {1,3} with at least one 3 }
and
{ words over {1,2} of weight n, ending in 1, with no two adjacent 2s,  except the all-1s word }.
```

*Proof.* `phi(w)` ends in `1` (both `phi(1)` and `phi(3)` end in 1) and has no `22` (a `2` is
always immediately followed by the `1` of the same block, and the next block starts with `1` or
`2`; a `2` from one block cannot be adjacent to a `2` of the next, because the interleaved `1`
separates them). Conversely, given a `{1,2}`-word of weight `n` ending in `1` with no `22`, read
it left to right and greedily replace each `2` together with its immediate successor by `3`, and
each remaining `1` by `1`; no `2` is left unpaired because no `22` occurs, and the result is a
composition of `n` into `{1,3}`. The two maps are mutually inverse; the all-1s word corresponds to
the all-`1` block composition (the chain), which is the one composition without a `3`. `[]`

**Corollary 1.2.** The number of words of weight `n` over `{1,2}` ending in `1` with no `22` is
`c(n)`; hence `tight(n) = c(n) - 1` for the block model.

*Proof.* Such a word is `v·1` with `v` a `{1,2}`-word of weight `n-1` avoiding `22`, and words
avoiding `22` have generating function `A(x) = (1+x^2)/(1-x-x^3)` (a word avoiding `22` is a
sequence of tokens `1` and `21`, optionally followed by a final `2`:
`A = (1+x^2) · 1/(1 - x - x^3)`). Hence the count is
`[x^{n-1}] (1+x^2) C(x) = c(n-1) + c(n-3) = c(n)` by the recurrence. Subtract the chain. `[]`

Verified in code: block level vectors = `phi(compositions)` for `n = 3..11` (counts
1, 2, 3, 5, 8, 12, 18, 27, 40) and `[x^{n-1}]A(x) - 1 = c(n) - 1` at every `n`.

This is where the Fibonacci *mirage* lives: drop the "no `22`" restriction and you count
`Fib(n) = #` all `{1,2}`-words of weight `n-1`; keep it and you count `c(n)`. The gap between the
two counts is *not* `d(n)` — it is much bigger, because the restricted and unrestricted counts
differ by words with many `22`s, most of which have nothing to do with posets. `d(n)` counts only
the fragment of that gap that the shop's peel recursion actually produces, which is §2.

---

## 2. The escape class, stated exactly

A poset is **layered** if its elements split into levels `L_1,...,L_k` (bottom to top) such that
`x < y` iff `level(x) < level(y)`. Equivalently: an ordinal sum of antichains of sizes
`a_j = |L_j|`. Define

```
E(n)  :=  { layered posets with level vector   [1] + w + [2,1] + [1]^j ,
            where j >= 0,  w in Comp_{1,2}(n-4-j),  and w contains "22" }        (2.1)
```

i.e. the level vector starts with a 1, is followed by a `{1,2}`-word `w` that contains two
*adjacent* 2s, then by the two-level tail `2,1`, then by `j` further 1s. `E(n) = empty` for
`n <= 7` (no word of weight `n-4 >= 0` can contain `22` before `n = 8`).

**Why this is the Fibonacci excess.** The tight dictionary (§1) is "every `2` must be immediately
followed by a `1`" — a `2` is only legal as the bottom level of a `B3` block. The 2-peel recursion
forgets that pairing and peels a `2` whenever it sees one; the first word it accepts that the
dictionary rejects is one containing `22`. `E(n)` is the family obtained by taking such a word,
anchoring it at the bottom with the mandatory `1` and at the top with the mandatory `[2,1]` tail,
and padding with singletons. *(This anchoring is the shop's construction in
`scripts/peel_escapes.py`; it is verified against the measured lists at `n = 8, 9` in §6 and
against the deviation `d(n)` in §3, but it is not derived here from first principles. See §7.)*

**Immediate facts** (all proved in §4, all machine-checked):

| property | value |
|---|---|
| width | 2 (all level sizes `<= 2`) |
| interior fair pairs | exactly `t := #{j : a_j = 2}` — one per 2-level — all with `p = 1/2` |
| boundary fair pairs | 0 (every other pair is comparable, `p in {0,1}`) |
| tight? | no (for `n >= 8`, `t >= 3`) |
| `e(P) = |Aut(P)|` | `prod_j a_j! = 2^t` |

---

## 3. The count: `|E(n)| = d(n) = Fib(n-1) - (c(n)-1)`

Let `beta(m) := #{w in Comp_{1,2}(m) : w contains "22"}` and `beta(m) = 0` for `m <= 3`. Splitting
(2.1) by `j` (equivalently by the weight `m = n-4-j` of `w`):

```
|E(n)| = sum_{j>=0} beta(n-4-j) = sum_{m=0}^{n-4} beta(m).                        (3.1)
```

**Lemma 3.1 (closed form of `beta`).**

```
beta(m) = Fib(m+1) - c(m) - c(m-2).
```

*Proof.* `#Comp_{1,2}(m) = Fib(m+1)`, and the words avoiding `22` are counted by
`A(x) = (1+x^2)/(1-x-x^3) = (1+x^2) C(x)`, whose `m`-th coefficient is `c(m) + c(m-2)`. `[]`

Computed: `beta(m) = 0,0,0,0,1,2,4,8,15,27,48,84` for `m = 0..11`, matching direct enumeration.

**Theorem 3.2 (the escape-family law).** For `n >= 8`,

```
|E(n)| = d(n) = Fib(n-1) - (c(n) - 1) = 1, 3, 7, 15, 30, 57, ...      (n = 8, 9, 10, 11, 12, 13)
```

*Proof (generating function).* From (3.1), with `B(x) = sum_m beta(m) x^m`,

```
D(x) := sum_n |E(n)| x^n = x^4 B(x)/(1-x),
B(x) = 1/(1-x-x^2) - (1+x^2)/(1-x-x^3).
```

Cross-multiplying (checked symbolically as exact rational power series over `Q`, `exp5`):

```
D(x) = x^2/(1-x-x^2) - 1/(1-x-x^3) + 1/(1-x) - x^2 .                              (3.2)
```

The coefficient of `x^n` for `n >= 3` is `Fib(n-1) - c(n) + 1` — because
`sum_n Fib(n-1) x^n = x^2/(1-x-x^2)` (with `Fib(1) = Fib(2) = 1`), `sum_n c(n)x^n =
1/(1-x-x^3)` and `sum_n x^n = 1/(1-x)`; the `-x^2` in (3.2) is the polynomial correction caused by
the Fibonacci series starting at `x^2`, and it only affects the `x^2` coefficient. Hence
`|E(n)| = Fib(n-1) - (c(n)-1)`. `[]`

*Independent check (index form).* `sum_{m=0}^{M} beta(m) = Fib(M+3) - 1 - S_M - S_{M-2}` with
`S_M = sum_{m<=M} c(m)`; at `M = n-4` this is `Fib(n-1) - 1 - S_{n-4} - S_{n-6}`, and the identity
`S_{n-4} + S_{n-6} = c(n) - 2` (which follows from the recurrence) gives the same answer. Both
routes are computed for `n <= 13` in `exp5`.

**Distinctness.** The `j`-decomposition is a bijection: a level vector in `E(n)` ends in at least
one `1` and its last non-1 entries are `2,1`; the number of trailing 1s is `j`, recoverable. So
`|E(n)| = sum_j beta(n-4-j)` has no collisions. (`exp5` asserts `len(set(vectors)) == len(vectors)`.)

---

## 4. Structure theorem for layered posets (why the escapes look the way they do)

**Proposition 4.1.** Let `P` be the layered poset with level sizes `(a_1,...,a_k)` (all
cross-level relations present, no intra-level relations). Then

1. `e(P) = prod_j a_j!`;
2. `Aut(P) = prod_j S_{a_j}`, so `|Aut(P)| = prod_j a_j!`; in particular `e(P) = |Aut(P)|`;
3. every pair inside one level is incomparable with `p = 1/2`; every cross-level pair is
   comparable (`p in {0,1}`); hence the interior fair pairs are *exactly* the intra-level pairs,
   `sum_j C(a_j,2)` of them, all at `p = 1/2`;
4. `width(P) = max_j a_j`.

*Proof.* (1) A linear extension is determined by choosing, independently, a linear order of each
level (all elements of level `j` precede all of level `j+1`), so `e = prod a_j!`.
(2) An automorphism preserves the height function, hence each level; conversely any level-wise
permutation is an automorphism because the relation is exactly "level `i` below level `j` for
`i < j`. So `Aut = prod S_{a_j}`.
(3) Two elements of the same level are exchanged by an automorphism, so their `p` is `1/2`
(Lemma: an automorphism swapping `x,y` forces `p(x,y) = 1/2`); distinct levels are comparable.
(4) an antichain is contained in a single level. `[]`

**Corollary 4.2.** Every `P in E(n)` has width 2, no boundary pair, exactly `t` interior pairs
(all `p = 1/2`), `e(P) = |Aut(P)| = 2^t`, and is not tight.

*Proof.* Level sizes are in `{1,2}`, so `t = #{j : a_j = 2}` and `prod a_j! = 2^t`. In (2.1) the
word `w` contains two adjacent 2s and the tail `[2,1]` contributes a third, so `t >= 3`; hence
there are at least three interior pairs and the poset is not tight. (Width 2, `t >= 3` and the
`p = 1/2` values are also asserted per class in `exp5`.) `[]`

---

## 5. Why `|Aut| = 8`, and where it stops being 8

By Corollary 4.2, `|Aut(P)| = 2^t` where `t` is the number of 2-levels. At `n = 8, 9` the class
forces `t = 3`:

* `n = 8`: only `w = 22` (weight 4) is available, so the level vector is `[1,2,2,2,1]`, `t = 3`,
  `|Aut| = 8`.
* `n = 9`: `w` has weight `5` and contains `22`: `w in {221, 122}`, plus the carried vector with
  `j = 1` (`w = 22`). Level vectors `[1,2,2,1,2,1]`, `[1,1,2,2,2,1]`, `[1,2,2,2,1,1]`; each has
  exactly three 2s, so `t = 3` and `|Aut| = 8`.
* `n = 10`: `w in {222, 2211, 1221, 1122}` and carried variants. `w = 222` gives
  `[1,2,2,2,2,1]` with `t = 4` and `|Aut| = 16`. Computed histogram over `E(8)..E(11)`:
  **`|Aut| = 8`: 20 members, `|Aut| = 16`: 6 members**; restricted to `n = 8, 9`:
  **`{8: 4}`** — all four measured escape classes, one at `n = 8` and three at `n = 9`.

So the sentence "all escapes have `|Aut| = 8`" is true exactly for `n <= 9`, and its reason is
structural, not numerical: three 2-levels `<=>` three swaps `<=>` `|Aut| = 2^3`. The measured
`data/peel-escape-families.json` (which covers only `n = 8, 9`) is therefore consistent with, and
explained by, the level-vector formula; it is not evidence for "8" at larger `n`.

Also note the coincidence that makes the JSON self-consistent: for a layered poset
`e(P) = |Aut(P)| = 8`. The `linExt = 8` and `aut = 8` entries in the JSON are the same number for
a structural reason (`prod a_j!` computes both), not by accident.

---

## 6. Verification faces

**(a) Against the shop's measured lists (`data/peel-escape-families.json`).** The JSON contains
4 classes: `n = 8` `[1,2,2,2,1]`; `n = 9` `[1,2,2,2,1,1]`, `[1,1,2,2,2,1]`, `[1,2,2,1,2,1]`.
`escape_layers(8)` and `escape_layers(9)` reproduce these vectors exactly (as sets), and per
class `exp5` reproduces `e(P) = 8`, `width = 2`, `#interior = 3`, all `p = 1/2`, `|Aut| = 8`,
`tight = False` — the same six numbers as the JSON, computed independently. At `n = 8, 9` the
class has 1 and 3 members, so the class *equals* the measured set at those levels (no extra, no
missing).

**(b) The count law.**

| n | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|
| `e(n) = beta(n-4)` (fresh) | 1 | 2 | 4 | 8 | 15 | 27 |
| `d(n) = sum_{k<=n} e(k)` | 1 | 3 | 7 | 15 | 30 | 57 |
| `Fib(n-1) - (c(n)-1)` | 1 | 3 | 7 | 15 | 30 | 57 |
| `|E(n)|` built from (2.1) | 1 | 3 | 7 | 15 | 30 | 57 |

**(c) Per-member faces** (`exp5`, all computed): `n = 8`: 1 member, `t = 3`, `|Aut| = 8`;
`n = 9`: 3 members, `t = 3`, `|Aut| = 8`; `n = 10`: 7 members, six with `t = 3` (`|Aut| = 8`) and
one with `t = 4` (`|Aut| = 16`); `n = 11`: 15 members, 10 with `|Aut| = 8` and 5 with `|Aut| = 16`
(histogram over all of `E(8..11)`: `{8: 20, 16: 6}`; over `E(8) ∪ E(9)` only: `{8: 4}`).

---

## 7. Honest gaps

1. **The class definition (2.1) is the shop's, not derived.** `scripts/peel_escapes.py` defines
   `E(n)` by the recursion "carry `(+) B1` or build fresh `[1]+w+[2,1]`". I verify that this
   reproduces the measured `n = 8, 9` lists exactly and that its count is `d(n)`, but I do not
   derive the shape `[1]+w+[2,1]+[1]^j` from the peel recursion from first principles. In
   particular the two anchor blocks (`[1]` at the bottom, `[2,1]` at the top) are not explained
   here.
2. **`E(n)` is not "all near-tight posets".** It is much thinner. At `n = 7` there are 48 classes
   with exactly one interior pair; at `n = 9` there are 3,878 classes with exactly three interior
   pairs (`exp3`), of which only 3 are escapes. So the escape family is a specific thin
   sub-family of the near-tight posets; calling it "the posets with exactly one interior fair
   pair" (the task's phrasing) is too generous. The measured JSON is right, the phrase is not:
   each escape has **three** interior pairs, and there are many other posets with three.
3. **`d(n)` is not the gap between the unrestricted and restricted level dictionaries** — see §1;
   the "Fibonacci mirage" needs the shop's peel model to be made precise before it can be proved.
   What is proved here is: `|E(n)| = d(n)` and `E(n)` matches the measured lists at `n = 8, 9`.
4. **Layer count vs interior count.** The task brief says "exactly one interior fair pair"; the
   data says three. I follow the data (§6) and flag the discrepancy.

---

## 8. Files

* `exp5_t2t5.py` section `== T5 ==`: `beta` table (formula vs enumeration), `d(n)`, `|E(n)|`,
  exact power-series check of (3.2), per-member faces for `n = 8..11`, `|Aut|` histogram.
* `exp7_summary.py`: widths of all-extreme classes at `n = 9`; tight ledger.
* `data/peel-escape-families.json` (shop, read-only): the four measured escape classes.
