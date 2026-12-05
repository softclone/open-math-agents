# Desk 2 / T2 — The labelled-species and transfer-matrix reading of `c(n)`

**Desk:** structural support theorems (T2+T3+T5), seat `deepseek-flash`, 2026-12-04.
**Target:** make `tight(n) = n!(c(n) - 1)`, `c(n) = c(n-1) + c(n-3)`, a **coefficient identity of
a combinatorial species**, and identify `c(n)` as a 1D monomer–trimer partition function with an
explicit transfer matrix.
**Result:** both are done and proved. The species is `SEQ(X + B3) - SEQ(X)`; the identity is a
two-line consequence of the rigidity of `B3` and of `SEQ` of rigid species. Two corrections to
the dossier's physics paragraph are documented in §5 (the sequence is **A000930**, growth
`1.4655712...`, **not** the plastic number `1.3247180...`).

**GP841:** all numbers printed by `exp5_t2t5.py` (section `== T2 ==`) and `exp7_summary.py`.

---

## 1. The species

Work with **poset species**: `F[S]` is a set of posets on the finite label set `S`, natural in
bijections. `|F[n]| := |F[{1,...,n}]|`, EGF `F(x) = sum_n |F[n]| x^n / n!`. Two standard facts:

* the number of labelled `F`-structures on `n` labels is `|F[n]|`;
* the number of isomorphism classes is the number of `S_n`-orbits on `F[n]`; a structure with
  automorphism group `Aut(p)` lies in an orbit of size `n!/|Aut(p)|`.

Define

```
X    : the one-point poset species.      X[S] = {S} for |S| = 1, empty otherwise.   EGF  x
B3   : the species of posets isomorphic to T = chain_2 ⊔ chain_1.
```

**`B3` in full.** On a 3-element set `S` there are `C(3,2) = 3` choices of the comparable pair and
`2` orientations of that pair, and each choice is a different poset on `S`; all `6` are
isomorphic to `T`. So

```
|B3[3]| = 6,        B3 has one isomorphism class,        EGF(B3) = 6 x^3/3! = x^3.
```

Every `T`-poset has trivial automorphism group: its unique relation `u < v` must be preserved, and
the third element is the only element of degree 0 in the comparability graph, so it is fixed too.
Equivalently `B3 ≅ X^3` (ordered triples of distinct labels: `6` structures on a 3-set, rigid),
under the `S_3`-equivariant bijection

```
(u, v, w)  |-->  ( u < v,  w isolated ).
```

**Why this is the whole content of T2.** The trimer block is a *rigid ordered object*, not a
3-element set. Had we used `E_3` (the set species, `|E_3[3]| = 1`, EGF `x^3/6`), the generating
function would be `1/(1 - x - x^3/6)` and the labelled counts would be wrong. The reason the law
`tight(n) = n!(c(n)-1)` holds with no `6` in the denominator is precisely that a `T`-poset is
rigid.

Now put

```
Tight  :=  SEQ( X + B3 )  -  SEQ( X ).
```

`SEQ(F)` is the species of finite ordered sequences of `F`-structures supported on a set partition
of the labels (the order of the blocks is part of the structure); its EGF is `1/(1 - F(x))`. The
subtraction is a set-theoretic difference *inside* `SEQ(X + B3)`: the structures whose blocks are
all singletons are exactly `SEQ(X)`, i.e. the chains. Therefore

```
Tight(x) = 1/(1 - x - x^3) - 1/(1 - x) = sum_{n>=0} (c(n) - 1) x^n .                 (1.1)
```

The combinatorial content of (1.1): a `Tight`-structure is a **linear order of blocks**, each
block a singleton (`X`) or a `T`-poset (`B3`), with at least one `T`-block. The poset is the
ordinal sum of the blocks. The number of block-size compositions of `n` into `{1,3}` is `c(n)`,
and removing the all-singleton composition (the chain) gives `c(n) - 1`.

**Rigidity gives the labelling.** `SEQ` of a rigid species is rigid: an automorphism of an
ordered sequence of blocks must preserve the ordered list of blocks (hence each block's label
set) and therefore acts inside each block, where rigidity forces the identity. `X` and `B3` are
rigid, so every `Tight`-structure is rigid, and for every `n`

```
#labelled Tight-structures on n labels  =  n! * #isomorphism classes
                                       =  n! * (c(n) - 1)   =   tight(n).            (1.2)
```

That is exactly the statement "the EGF of a rigid species is the ordinary generating function of
its classes", applied to (1.1).

---

## 2. The species equation, and why it is `c(n) = c(n-1) + c(n-3)`

`C := SEQ(X + B3)` satisfies the recursive species equation

```
C  =  1  +  (X + B3) * C        (a tiling is empty, or a first block followed by a tiling)
```

which on EGFs reads `C(x) = 1 + (x + x^3) C(x)`, i.e. `C = 1/(1 - x - x^3)`, i.e.
`c(n) = c(n-1) + c(n-3)`. So the species equation **is** the recurrence:

* the `x` term = a **monomer** first (one label, a singleton block);
* the `x^3` term = a **trimer** first (an ordered triple, i.e. a `T`-block, rigid);
* the product = ordered concatenation (ordinal sum) of blocks.

In tree language: a `Tight`-structure is a **path** (a `SEQ`) whose vertices are decorated by
monomer leaves or by 3-leaf combs with a marked relation, at least one of the latter. There is no
branching, which is why the recurrence has one term per block type and why the EGF is a degree-3
rational function.

---

## 3. Transfer matrix: the monomer–trimer gas

`C(x) = 1/(1 - x - x^3)` is the grand partition function of a one-dimensional **hard-core
polymer gas**: sites `1..n` on a line, each site covered by exactly one tile; tiles are intervals
of length 1 (monomer, activity `x`) or length 3 (trimer, activity `x^3`); tiles do not overlap.
`c(n) = Z_n` is the number of coverings.

**(a) Companion (length-transfer) matrix.** With `v_n = (Z_n, Z_{n-1}, Z_{n-2})^T`,

```
        | 1  0  1 |
   A =  | 1  0  0 |,          v_{n+1} = A v_n,        Z_n = c(n),
        | 0  1  0 |

   det(xI - A) = x^3 - x^2 - 1 .
```

Verified in code for `n = 2..13` (`exp5_t2t5.py`, face "transfer matrix A"): `A v_n = v_{n+1}`
holds exactly with `v_2 = (c(2), c(1), c(0))`.

**(b) Occupancy automaton (the statistical-mechanics matrix).** Track the occupancy of the last
two sites, state in `{00, 01, 10, 11}`; appending a site either puts a monomer there
(`(b1,b2) -> (b2,1)`, weight `x`) or starts a trimer there, which forces the next two sites
occupied (`-> (1,1)`, weight `x^3`; the weight carries the length, so this is a weighted
automaton rather than a homogeneous matrix). Eliminating the two transient states returns (a)
and `x^3 - x^2 - 1`. The hard-core constraint is what removes all interior degrees of freedom
and leaves a three-term recurrence.

**(c) Growth constants.** The dominant root of `x^3 - x^2 - 1` is

```
rho = 1.46557123187676802665673122522...        ("supergolden ratio", root of x^3 = x^2 + 1),
```

computed by Newton iteration in `exp5_t2t5.py`. Hence `c(n) ~ const * rho^n` and

```
tight(n) = n!(c(n)-1)  ~  n! * const * rho^n .
```

Measured ratios `c(n+1)/c(n)`, `n = 6..13`:
`1.500000, 1.444444, 1.461538, 1.473684, 1.464286, 1.463415, 1.466667, 1.465909`.

---

## 4. The coefficient identity, proved

**Theorem 4.1.** For `n >= 1`, `[x^n]( 1/(1-x-x^3) - 1/(1-x) ) = c(n) - 1`, where
`c(n) = c(n-1) + c(n-3)`, `c(0) = c(1) = c(2) = 1`.

*Proof.* Multiply: `(1 - x - x^3) sum_n c(n) x^n` has constant term `c(0) = 1`, `x`-coefficient
`c(1) - c(0) = 0`, `x^2`-coefficient `c(2) - c(1) = 0`, and for `n >= 3` coefficient
`c(n) - c(n-1) - c(n-3) = 0`; so the product is `1`, i.e. `1/(1-x-x^3) = sum c(n)x^n`. Subtract
`1/(1-x) = sum x^n`. `[]`

**Theorem 4.2 (coefficient identity for tight posets).** If every tight poset is an ordinal sum
of `B1`/`B3` blocks with at least one `B3` (this is Aigner's theorem when `width <= 2`; the
general case is the open problem isolated in the T3 memo §5), then

```
tight(n) = n! [x^n] Tight(x) = n! (c(n) - 1).
```

*Proof.* By Proposition 4.2 of the T3 memo every block poset is tight, rigid and of width 2, and
the block decomposition is canonical, so the map `composition -> poset` is injective and hits only
tight posets. Rigidity gives `n!` labelled posets per class (1.2). The number of compositions of
`n` into `{1,3}` with at least one `3` is `c(n) - 1` (compositions of `n` into `{1,3}` are counted
by `c(n)`, and the unique composition with no `3` is `1+1+...+1`). Sum. `[]`

Note the direction of the logic: **the species identity (1.1) is unconditional** — it counts
ordinal sums of `B1`/`B3` with at least one `B3`. What needs the classification is only the
statement that these are *all* the tight posets. T2 is therefore complete as a counting
statement and inherits exactly the gap of T1/T3.

---

## 5. Two corrections to the dossier's physics paragraph

The dossier (§3, literature map) says:

> "compositions-into-{1,3} = hard-core model on a 1D chain with trimers -> transfer matrix IS the
> Padovan recurrence ... growth = plastic number rho^3=rho+1, rho ~ 1.324718"

Both identifications are wrong, and this matters because the growth rate is used as a sanity
check. Computed (`exp5_t2t5.py`):

| quantity | recurrence | characteristic polynomial | dominant root |
|---|---|---|---|
| this programme's `c(n)` | `c(n) = c(n-1) + c(n-3)` | `x^3 - x^2 - 1` | **1.4655712318767680...** |
| Padovan `A000931` | `P(n) = P(n-2) + P(n-3)` | `x^3 - x - 1` | 1.3247179572447460... (plastic number) |

The two sequences:

```
c(n), n=0..12:  1, 1, 1, 2, 3, 4, 6, 9, 13, 19, 28, 41, 60    <- A000930, Narayana's cows
P(n), n=0..12:  1, 0, 1, 1, 1, 2, 2, 3,  4,  5,  7,  9, 12    <- A000931, Padovan
```

`c(n)` is **A000930** (`a(n) = a(n-1) + a(n-3)`, Narayana's cows), not Padovan `A000931`; the
growth constant is the **supergolden ratio** `1.4655712...` (root of `x^3 = x^2 + 1`), not the
plastic number `1.3247180...` (root of `x^3 = x + 1`). A Padovan reading would belong to a
monomer–dimer-with-one-gap gas satisfying `Z_n = Z_{n-2} + Z_{n-3}`, which is not the `{1,3}`
tiling model (that one gives `x^3 = x^2 + 1`).

Second correction, same paragraph: `linExt(P) = 3^{#B3}` is the number of **linear extensions**,
not of ideals. For a block poset `e(P) = prod e(block) = 3^{#B3}` while the ideal count is
`|J(P)| = prod |J(block)| = 2^{#B1} 6^{#B3}`. The dossier's line "every block poset has ...
`#ideals = 3^#B3`" cannot be right; `3^{#B3}` is `e(P)`. (Consistent with the T3 memo's §0
repair: the rig's `total` is `e(P)`.)

---

## 6. Numbers (all computed)

| n | c(n) | t(n)=c(n)-1 | n!·t(n) | measured tight(n) | match |
|---|---|---|---|---|---|
| 3 | 2 | 1 | 6 | 6 | ✓ |
| 4 | 3 | 2 | 48 | 48 | ✓ |
| 5 | 4 | 3 | 360 | 360 | ✓ |
| 6 | 6 | 5 | 3,600 | 3,600 | ✓ |
| 7 | 9 | 8 | 40,320 | 40,320 | ✓ |
| 8 | 13 | 12 | 483,840 | 483,840 | ✓ |
| 9 | 19 | 18 | 6,531,840 | 6,531,840 | ✓ |
| 10 | 28 | 27 | 97,977,600 | 97,977,600 | ✓ |
| 11 | 41 | 40 | 1,596,672,000 | 1,596,672,000 | ✓ |

`[x^n](C(x) - 1/(1-x))` computed as an exact power series over `Q`:
`0,0,0,1,2,3,5,8,12,18,27,40,59` = `c(n)-1` ✓ (the `59` is the `n = 12` prediction).

Per-class faces (`exp5_t2t5.py`, block-model loop): for every composition at `n = 3..10`
(1, 2, 3, 5, 8, 12, 18, 27 classes respectively) every block poset satisfies
`tight = True`, `|Aut| = 1`, `width = 2`, `e(P) = 3^{#B3}` — all four clauses true.

---

## 7. Honest gaps

1. **The identification "block model = tight" is not proved here.** It is Aigner (width 2) plus
   the width step; see the T3 memo §5. The species statement (1.1) is unconditional; the *tight*
   statement (1.2) is not.
2. **`B3` vs `E_3`.** The trimer must be the rigid ordered object (`|B3[3]| = 6`, EGF `x^3`), not
   a 3-element set (`|E_3[3]| = 1`, EGF `x^3/6`). Using `E_3` would give `1/(1 - x - x^3/6)` and a
   wrong law. This is the one error-prone step in the species bookkeeping, and it is the reason
   the labelled count is `n!·classes` with no `6` in the denominator.
3. **The transfer matrix is a 1D length-transfer matrix**, not a genuine 2D statistical model:
   there is no temperature and no phase transition, only the tiling count. The "hard-core gas"
   language is exact but thin.
4. **The asymptotic constant is not computed** (only the exponential rate `rho`).

---

## 8. Files

`exp5_t2t5.py` (section `== T2 ==`) prints: composition counts vs `c(n)`, the `c(n)` table, the
exact EGF power series, the transfer-matrix verification, both characteristic roots, the Padovan
cross-check, and the per-class block-model face at `n = 3..10`.
