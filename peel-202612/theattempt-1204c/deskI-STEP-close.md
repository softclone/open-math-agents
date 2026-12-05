# deskI — STEP proved: GAP-X closed, Theorem SP complete

Date: 2026-12-04. Desk I. Target: **STEP** of `theattempt-1204b/deskG-gapX-close.md` §6
— the single named residual of **Lemma X**, hence of **Theorem SP** (N-free posets:
tight ⟺ block chain with ≥ 1 B3).

Companion code (this directory; every number below is produced by it — GP841):

| file | content |
|---|---|
| `step_explore.py` | first-pass scan; finds the small-q exceptions |
| `step_bounds.py` | tightness of the two analytic bounds (t=0, t=1) |
| `step_e1_probe.py` | rational criterion for t=1; structural checks (monotone in r, min at i_min) |
| `step_verify.py` | faces V1–V9: identities, profile bound, exhaustive max, exceptions, criteria |
| `step_verify2.py` | faces V4c, V10–V15: theorem-range max, far-field scans, structural polynomials, sharpness |
| `step_e1_verify.py` | faces W1–W6: the corrected t = 1 certificate (monotonicities, exact range, tail) |
| `step_tables.py` | the exact tables T1–T5 quoted below |
| `step_constants.py` | every numeric constant quoted below, with assertions |
| `step_theorem_check.py` | face V16: brute force of Theorem STEP (every t, no structure) |

Receipts: `step_explore.json`, `step_bounds.json`, `step_e1_probe.json`,
`step_verify.json`, `step_verify2.json`, `step_e1_verify.json`, `step_e1_fix.json`,
`step_tables.json`, `step_constants.json`, `step_theorem_check.json`.

---

## 0. Result

**Theorem STEP.** Let q ≥ 5, r ≥ 6 be integers, and let

    I_q := { i ∈ Z : 1 ≤ i ≤ q,  (q+1)/3 − 1 < i < 2(q+1)/3 + 1 }
        = { ⌊(q+1)/3⌋ , … , q+1−⌊(q+1)/3⌋ }                       (0.1)

be the *slack range* of desk G §6. Then for every i ∈ I_q and every 0 ≤ t ≤ r,

    a(i,t;q,r) := C(i−1+t,t)·C(q−i+r−t,q−i) / C(q+r,q)  <  1/3.      (0.2)

This is proved outright — no unproved analytic lemma is left. The proof has four
pieces:

| piece | ranks | mechanism | status |
|---|---|---|---|
| **M** | 2 ≤ t ≤ r−2 | the atom is a beta-binomial mixture, hence ≤ the *profile maximum* M(r,t) = max_p Bin(r,t)-atom; M(·) is single-peaked at t=2 | proved, sharp constant 80/243 (§2) |
| **E0** | t = 0 | explicit product ∏(1−i/(q+j)), two-term log bound | proved (§3) |
| **E1** | t = 1 | explicit product with r−1 factors, two-term log bound, atanh upper bound for log | proved (§4) |
| **mirror** | t ∈ {r−1, r} | rank reversal a(i,t) = a(q+1−i, r−t) | proved (§4) |

E0 and E1 reduce, by monotonicity in i and in r, to a one-dimensional inequality in q.
For E0 that inequality is proved analytically for q ≥ 11 and checked exactly for
q ∈ [5,10] (table T1). For E1 it is checked exactly (rational arithmetic) for
5 ≤ q ≤ 4000 and proved analytically for q > 4000. Nothing is assumed beyond elementary
calculus, the inequalities log(1−x) ≤ −x−x²/2 (0 ≤ x < 1), log y ≤ U(y) (Lemma 4.3,
atanh series), and that finite exact computation.

**Corollary (GAP-X closed).** Lemma X of `desk1-theorem-T1.md` §5 — the parallel step of
Theorem SP — holds for *all* block-chain pairs Q,R. Hence **Theorem SP is a theorem**:
for every N-free (= series-parallel) poset P, P is tight iff P is a block chain with at
least one B3 block. See §7.

**Two corrections to desk G** (details §8):

1. desk G's STEP, stated for q ≥ 1, is **false at q = 3 and q = 4** for the extreme rank
   i = 1 (resp. its mirror i = q): exact values 1/3 at (q,i,r,t) = (3,1,6,0) and
   2/5 at (4,1,6,0). The slack range does contain i = 1 for q = 3,4. The sweep argument
   is nevertheless saved by the rank laws actually produced by Lemma 5.1 (§6): the
   atoms are always combined with weights (1,2)/3 on ≤ 3 consecutive ranks, and the
   exact identity Σ_i a(i,t;q,r) = q/(r+1) handles the only dangerous combination.
2. desk G's Lemma 6.2 (`max_t a ≤ max_t` binomial atom at the same mean) is **not
   needed** here, and is **false without its p-restriction**: at (q,i,r) = (4,1,6),
   p = 1/5, the left side is 2/5 = 0.4 while the right side is 6144/15625 = 0.393216.

**Sharpness.** Within piece M the bound is exactly M(6,2) = 80/243 = 0.3292181…, and it
is attained in the limit: a(i,2;q,6) → 80/243 as q → ∞ with i/(q+1) → 1/3
(table T3: 0.32911936 at q = 10⁴, 0.32921481 at q = 3·10⁵). So the true supremum of
a(i,t;q,r) over the theorem's range is at least 80/243 and, by Theorem STEP, less
than 1/3; the constant 1/3 of STEP is 1.2 % loose and cannot be lowered below 80/243.

---

## 1. The atom: three identities

Throughout, q = |Q|, r = |R|, and a(i,t;q,r) is the probability that exactly t elements
of R precede the i-th element of Q in a uniform interleaving of a q-chain and an r-chain.
The shuffle lemma of desk G (its Lemma 1.2) gives

    Pr[y_t < x < y_{t+1}] = Σ_i ρ_x(i) · a(i,t;q,r)                  (1.1)

for a rank law ρ_x = (1/3)·(integer weights), so the sweep step of Lemma 2.1 of desk G
is a convex combination of atoms. Everything below is about a(i,t;q,r).

**Lemma 1.1 (atom formula and product form).** For 1 ≤ i ≤ q, 0 ≤ t ≤ r,

    a(i,t;q,r) = C(i−1+t,t)·C(q−i+r−t,q−i) / C(q+r,q)                (1.2)
               = ∏_{j=1}^{r} (1 − i/(q+j))                            if t = 0,   (1.4)
               = [ i·r/(q+r) ] · ∏_{j=1}^{r−1} (1 − i/(q+j))          if t = 1.   (1.3)

*Proof.* (1.2) is desk G's definition; it is the number of interleavings in which the
i-th Q-element is preceded by exactly t R-elements, divided by C(q+r,q). For (1.4):
putting t = 0 in (1.2) gives C(q−i+r,q−i)/C(q+r,q) = C(q−i+r,r)/C(q+r,r)
= ∏_{j=1}^{r}(q−i+j)/(q+j). For (1.3): putting t = 1 gives
i·C(q−i+r−1,q−i)/C(q+r,q) = i·(q−i+r−1)!·q!·r!/((q−i)!·(r−1)!·(q+r)!)
= [ir/(q+r)]·∏_{j=1}^{r−1}(q−i+j)/(q+j). ∎

(Checked exactly, face V1 of `step_verify.py`: the two forms agree with the
beta-binomial expression C(r,t)B(t+i, r−t+q+1−i)/B(i,q+1−i) on all q,r ≤ 8.)

**Lemma 1.2 (beta-binomial mixture).** Let P ~ Beta(i, q+1−i). Then for 0 ≤ t ≤ r,

    a(i,t;q,r) = E[ C(r,t)·P^t(1−P)^{r−t} ].                          (1.5)

*Proof.* For integer arguments B(x,y) = (x−1)!(y−1)!/(x+y−1)!, so

    C(r,t)·B(t+i, r−t+q+1−i)/B(i, q+1−i)
      = [r!/(t!(r−t)!)] · [(t+i−1)!/(i−1)!] · [(r−t+q−i)!/(q−i)!] · [q!/(q+r)!]
      = C(i−1+t,t)·C(q−i+r−t,q−i)/C(q+r,q),

using (t+i−1)!/(i−1)! = t!·C(i−1+t,t), (r−t+q−i)!/(q−i)! = (r−t)!·C(q−i+r−t,q−i) and
r!·t!·(r−t)!·q!/(t!(r−t)!(q+r)!) = 1/C(q+r,q). The beta integral gives the same value
for E[C(r,t)P^t(1−P)^{r−t}]. ∎

(Verified exactly: face V1.)

**Lemma 1.3 (gap identity).** For every q ≥ 1, r ≥ 1, 0 ≤ t ≤ r,

    Σ_{i=1}^{q} a(i,t;q,r) = q/(r+1).                                 (1.6)

*Proof.* Σ_i a(i,t) = E[#{i : exactly t elements of R precede Q_i}] = E[g_t], where
(g_0,…,g_r) is the gap vector of the interleaving (g_t = number of Q's between the t-th
and (t+1)-th R, with R_0 = −∞, R_{r+1} = +∞). A uniform interleaving corresponds
bijectively to a weak composition of q into r+1 parts, all C(q+r,r) of them equally
likely; the composition vector is exchangeable, so E[g_t] = q/(r+1). ∎

(Verified exactly: face V2, 4600 checks, q,r ≤ 20.)

**Lemma 1.4 (rank reversal).** a(i,t;q,r) = a(q+1−i, r−t; q, r).

*Proof.* Substitute in (1.2) and use C(n,k) = C(n,n−k) twice:
C(q−i+r−t, r−t) = C(q−i+r−t, q−i) and C(i−1+t, i−1) = C(i−1+t,t). ∎

**Lemma 1.5 (log-concavity; only used in the numerics).** For fixed i,q,r the sequence
t ↦ a(i,t;q,r) is log-concave; its ratio is

    a(i,t+1)/a(i,t) = (i+t)(r−t) / ((t+1)(q−i+r−t)),                  (1.7)

strictly decreasing in t. Hence a(i,·) increases up to
t* = min(r, ⌈(i(r+1) − r − q)/(q−1)⌉) and decreases after it (with t* = 0 when the
numerator is ≤ 0), so max_t a(i,t;q,r) = a(i,t*;q,r).

*Proof.* Immediate from (1.2): each of the factors (i+t)/(t+1) = 1 + (i−1)/(t+1) and
(r−t)/(q−i+r−t) = 1 − (q−i)/(q−i+r−t) is positive and decreasing in t. The mode formula
is (1.7) > 1 solved for t. Face V4b checks the formula against brute force for all
q,r < 40. ∎

---

## 2. Case M: the middle ranks 2 ≤ t ≤ r−2

**Lemma 2.1 (profile bound).** For every q ≥ 1, 1 ≤ i ≤ q, 1 ≤ t ≤ r−1,

    a(i,t;q,r) ≤ M(r,t) := C(r,t)·(t/r)^t·((r−t)/r)^{r−t}.            (2.1)

*Proof.* By (1.5), a(i,t) = E[f_t(P)] with f_t(p) = C(r,t)p^t(1−p)^{r−t}, so
a(i,t) ≤ sup_{0≤p≤1} f_t(p). For 1 ≤ t ≤ r−1, log f_t(p) = const + t log p
+ (r−t)log(1−p) is strictly concave with derivative t/p − (r−t)/(1−p), vanishing at
p = t/r; hence the supremum is f_t(t/r) = M(r,t). ∎

No condition on i enters (2.1) — this is what replaces desk G's Lemma 6.2 and why the
sharp constant appears.

**Lemma 2.2 (single peak of the profile).** For r ≥ 6,
M(r,t+1)/M(r,t) = (1+1/t)^t·(1−1/(r−t))^{r−t−1} for 1 ≤ t ≤ r−2, and this is ≤ 1
whenever 2t ≤ r−1. Consequently

    max_{2 ≤ t ≤ r−2} M(r,t) = M(r,2).                                (2.2)

*Proof.* From M(r,t) = C(r,t)t^t(r−t)^{r−t}/r^r,

    M(r,t+1)/M(r,t) = [(r−t)/(t+1)]·(t+1)^{t+1}(r−t−1)^{r−t−1}/(t^t(r−t)^{r−t})
                    = (1+1/t)^t·((r−t−1)/(r−t))^{r−t−1}
                    = (1+1/t)^t / (1+1/s)^s ,   s := r−t−1.

The function x ↦ (1+1/x)^x is strictly increasing on x > 0, so the ratio is ≤ 1 iff
t ≤ s = r−t−1, i.e. 2t ≤ r−1. Iterating, M(r,t) ≤ M(r,2) for 2 ≤ t ≤ ⌊(r−1)/2⌋+1;
by the symmetry M(r,t) = M(r,r−t) (immediate from the definition) the same holds for
⌈(r−1)/2⌉+1 ≤ t ≤ r−2. These two ranges cover [2, r−2], so the maximum there is
M(r,2) (= M(r,r−2)). ∎

(Verified: face V3b, r ≤ 200, 0 violations.)

**Lemma 2.3 (the value at t = 2).** M(6,2) = 80/243, and r ↦ M(r,2) is non-increasing
for r ≥ 6. Hence for all r ≥ 6 and 2 ≤ t ≤ r−2,

    a(i,t;q,r) < 80/243 < 1/3.                                        (2.3)

*Proof.* M(6,2) = C(6,2)(2/6)²(4/6)⁴ = 15·(1/9)·(16/81) = 80/243; and 3·80 = 240 < 243.
For monotonicity write g(r) = log M(r,2) = log 2 + log(1−1/r) + (r−2)log(1−2/r). Then

    g'(r) = 1/(r(r−1)) + 2/r + log(1−2/r)
          ≤ 1/(r(r−1)) + 2/r − 2/r − 2/r² − 8/(3r³)     [log(1−x) ≤ −x−x²/2−x³/3]
          = 1/(r(r−1)) − 2/r² − 8/(3r³) < 0,

so M(r,2) ≤ M(6,2). (Face V3c: 0 violations for r ≤ 500.) Finally a(i,t) ≤ M(r,t) by
(2.1) and M(r,t) ≤ M(r,2) ≤ M(6,2) = 80/243 < 1/3 by (2.2) and the monotonicity. ∎

**This closes the ranks 2 ≤ t ≤ r−2 for all q ≥ 1, all i, all r ≥ 6.**
Verified: face V3a (21840 checks, 0 violations), face V15 (M(6,t) table).

---

## 3. Case E0: t = 0 (and, by Lemma 1.4, t = r)

For t = 0 the profile maximum M(r,0) = 1 is useless, and indeed a(1,0;q,r) = q/(q+r)
is close to 1 when q ≫ r. The constraint i ∈ I_q (= p = i/(q+1) not too small) is what
saves the statement.

**Lemma 3.1 (product and log bound).** For 1 ≤ i ≤ q,

    a(i,0;q,r) = ∏_{j=1}^{r} (1 − i/(q+j)) ≤ exp( −X0(i,q,r) ),        (3.1)

    X0(i,q,r) := i·S1 + (i²/2)·S2,   S1 = Σ_{j=1}^{r} 1/(q+j),  S2 = Σ_{j=1}^{r} 1/(q+j)².

*Proof.* (1.4) and log(1−x) ≤ −x−x²/2 for 0 ≤ x < 1; here 0 < i/(q+j) < 1. ∎

**Lemma 3.2 (reduction to i = ⌊(q+1)/3⌋ and r = 6).** X0 is strictly increasing in i
and strictly increasing in r. Hence for i ∈ I_q and r ≥ 6,

    X0(i,q,r) ≥ X0(i₀,q,6),   i₀ := ⌊(q+1)/3⌋.                        (3.2)

*Proof.* Every summand of S1, S2 is positive, so X0 increases in i; and S1(r+1) =
S1(r) + 1/(q+r+1), S2(r+1) = S2(r) + 1/(q+r+1)² increase in r. Finally i ≥ i₀ on I_q
by (0.1). ∎

**Lemma 3.3 (E0, the one-dimensional inequality).** For every q ≥ 5,

    X0(i₀,q,6) > log 3.                                               (3.3)

*Proof.* Two ranges.

*(i) q ≥ 11.* Each of the six summands of S1 is ≥ 1/(q+6) and each of S2 is ≥ 1/(q+6)²,
and i₀ ≥ (q−2)/3. Hence

    X0(i₀,q,6) ≥ 2(q−2)/(q+6) + (q−2)²/(3(q+6)²) =: L0(q).

L0 is increasing on q ≥ 11 (differentiate: 16/(q+6)² + (16/3)(q−2)/(q+6)³ > 0) and
L0(11) = 333/289 = 1.1522491… > 1.099 > log 3. (log 3 < 1.099 is certified by the
positive series log 3 = 2·Σ_{k≥0} (1/2)^{2k+1}/(2k+1), whose partial sums are lower
bounds and whose tail after 8 terms is < 10⁻⁴; `step_constants.py`.) 

*(ii) 5 ≤ q ≤ 10.* Exact rational evaluation of X0(i₀,q,6) (table T1):

| q | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|
| i₀ | 2 | 2 | 2 | 3 | 3 | 3 |
| X0(i₀,q,6) | 1.6619 | 1.4536 | 1.2927 | 1.8197 | 1.6508 | 1.5109 |

all > log 3 = 1.0986123. The minimum over the whole range q ≥ 5 is 1.29275, at q = 7
(face V6: worst 1.2927467 at (q,i,r) = (7,2,6), 0 violations for q ≤ 400). ∎

**Corollary 3.4 (E0).** For q ≥ 5, r ≥ 6, i ∈ I_q: a(i,0;q,r) < 1/3, and by Lemma 1.4
also a(i,r;q,r) < 1/3. The same proof gives the sharper bound a(i,0) ≤ exp(−1.2927) =
0.2745 < 80/243.

---

## 4. Case E1: t = 1 (and, by Lemma 1.4, t = r−1)

Here the profile bound is useless (M(r,1) = (1−1/r)^{r−1} = 0.4019 at r = 6), and the
constraint i ∈ I_q alone is not enough either: a(i,1) = a(i,0)·ir/(q−i+r) and the factor
ir/(q−i+r) can be as large as 2.7. The proof is a product bound with a *second-order*
log correction, followed by an honest comparison of two logarithms.

**Lemma 4.1 (product and log bound).** For 1 ≤ i ≤ q,

    a(i,1;q,r) = [ i·r/(q+r) ] · ∏_{j=1}^{r−1} (1 − i/(q+j))
               ≤ (y/3)·exp( −X1(i,q,r) ),      y := 3ir/(q+r),       (4.1)

    X1 := i·S1' + (i²/2)·S2',   S1' = Σ_{j=1}^{r−1} 1/(q+j),  S2' = Σ_{j=1}^{r−1} 1/(q+j)².

*Proof.* (1.3) and log(1−x) ≤ −x−x²/2, then i·r/(q+r) = y/3. ∎

**Lemma 4.2 (the criterion).** If X1(i,q,r) > log y, then a(i,1;q,r) < 1/3.

*Proof.* By (4.1), a(i,1) < 1/3 follows from (y/3)exp(−X1) < 1/3, i.e. from
exp(X1) > y, i.e. from X1 > log y. ∎

**Note on the direction.** The criterion needs an *upper* bound for log y, since X1 has
to dominate log y. (The classical bound log y ≥ 2(y−1)/(y+1) is the wrong direction and
must not be used; it was used in a draft of this note and produced a false certificate —
see §8.4.) The rational certificate below uses the atanh series, which is an upper
bound.

**Lemma 4.3 (rational certificate for log).** Put t = (y−1)/(y+1) ∈ [0,1) for y ≥ 1.
Then

    log y = 2·Σ_{k≥0} t^{2k+1}/(2k+1)
          ≤ 2·Σ_{k=0}^{4} t^{2k+1}/(2k+1) + 2t^{11}/(11(1−t²))  =:  U(y),        (4.2)

and U(y) is rational in y. Moreover U(y) − log y ≤ 2t^{11}/(11(1−t²)), which at r = 6
(where y < 6, so t ≤ 5/7) is at most 0.00116.

*Proof.* log y = 2 artanh t; the tail Σ_{k≥5} t^{2k+1}/(2k+1) is at most
t^{11}/(11(1−t²)) because Σ_{k≥5} t^{2k+1} ≤ t^{11}Σ_{j≥0}t^{2j}. The numerical bound
0.00116 is computed in `step_e1_verify.py` (face W1). ∎

### 4.1 The two monotonicities

**Lemma 4.4 (monotone in r; r = 6 is the worst).** Fix q ≥ 5, i ≥ i₀ = ⌊(q+1)/3⌋.
Then r ↦ X1(i,q,r) − log(3ir/(q+r)) is non-decreasing for r ≥ 6.

*Proof.* By (4.1)'s sums, X1(r+1) − X1(r) = i/(q+r) + (i²/2)/(q+r)² ≥ i/(q+r). And

    log(3i(r+1)/(q+r+1)) − log(3ir/(q+r)) = log(1 + q/(r(q+r+1))) ≤ q/(r(q+r+1)).

So the increment of X1 − log y is at least i/(q+r) − q/(r(q+r+1)), which is ≥ 0 iff
i·r·(q+r+1) ≥ q(q+r). With i ≥ i₀ ≥ (q−1)/3 this follows from

    (q−1)·r·(q+r+1) − 3q(q+r) = (r−3)·q(q+r) − r(r+1) ≥ r·q(r−3) − r(r+1) > 0,

since q(r−3) ≥ 5(r−3) ≥ r+1 for r ≥ 4. ∎

**Lemma 4.5 (monotone in i; i = i₀ is the worst).** Fix q ≥ 12 and r ≥ 6. Then
i ↦ X1(i,q,r) − log(3ir/(q+r)) is non-decreasing on i ≥ i₀.

*Proof.* Increasing i by 1 raises X1 by S1' + (i+½)S2' ≥ S1' ≥ (r−1)/(q+r), and raises
log y by log(1 + (3r/(q+r))/y) ≤ (3r/(q+r))/y = 1/i. So it suffices that
(r−1)/(q+r) ≥ 1/i, i.e. i(r−1) ≥ q+r; with i ≥ (q−1)/3 this is

    (q−1)(r−1) − 3(q+r) = q(r−4) − 4r + 1 ≥ 0,

which holds for r = 6 iff q ≥ 23/2 (true for q ≥ 12), and for r ≥ 7 iff
q ≥ (4r−1)/(r−4) ≤ 31/4 (true for q ≥ 12). ∎

### 4.2 The one-dimensional inequality, and the mirror

**Lemma 4.6 (E1 on the line r = 6, i = i₀).** For every q ≥ 5,

    X1(i₀,q,6) > log( 18 i₀/(q+6) ).                                   (4.3)

*Proof.* Two ranges.

*(i) 5 ≤ q ≤ 4000.* By Lemma 4.3 it suffices to check the *rational* inequality
X1(i₀,q,6) > U(18i₀/(q+6)), which is done in exact integer/rational arithmetic for every
q in the range (face W2). The smallest margin X1 − U is 0.08761, at q = 13, i₀ = 4
(y = 72/19). Table T2 lists the first twelve values; the minimum over 5 ≤ q ≤ 4000 is
0.08761.

*(ii) q > 4000.* Here i₀ ≥ (q−1)/3 > 1333, so

    X1(i₀,q,6) ≥ i₀·5/(q+6) + 5i₀²/(2(q+6)²)
                ≥ 5(q−1)/(3(q+6)) + 5(q−1)²/(18(q+6)²) =: F(q),

(the first inequality because each of the five summands of S1' exceeds 1/(q+6) and each
of S2' exceeds 1/(q+6)²; the second because i₀ ≥ (q−1)/3). Both summands of F are
increasing in q, so F(q) ≥ F(4000) = 1.940562 (exact value 1.9405622…). On the other
side 3i₀/(q+6) ≤ 6(q+1)/(q+6) < 6, so log y < log 6. And

    exp(1.9405) ≥ Σ_{k=0}^{13} (1.9405)^k/k! = 6.962231… > 6 > y,

the partial exponential being a rational lower bound for exp. Hence
X1 ≥ 1.940562 > 1.9405 > log 6 > log y. (Face W6 computes 6.962231 and the two summands
of F(4000) = 1.663754 + 0.276808.) ∎

**Corollary 4.7 (E1).** For q ≥ 5, r ≥ 6, i ∈ I_q: a(i,1;q,r) < 1/3, and by Lemma 1.4
also a(i,r−1;q,r) < 1/3.

*Proof.* For q = 5 the slack range is I₅ = {2,3,4} and the three margins X1 − U at
r = 6 are 0.39975, 1.00153, 1.80191 (positive, computed exactly, face W5). For
6 ≤ q ≤ 11 all i ∈ I_q are checked in the same way (face W5; worst 0.08940 at q = 10).
For q ≥ 12, Lemmas 4.4 and 4.5 reduce the criterion to (i₀, 6), where it is Lemma 4.6.
Finally a(i,r−1;q,r) = a(q+1−i, 1; q, r) by Lemma 1.4, and q+1−i ∈ I_q, so t = r−1 is
covered. ∎

---

## 5. Theorem STEP

*Proof of (0.2).* Let q ≥ 5, r ≥ 6, i ∈ I_q, 0 ≤ t ≤ r.
- 2 ≤ t ≤ r−2: a(i,t) ≤ 80/243 < 1/3 by Lemma 2.3 (no condition on i).
- t = 0: Corollary 3.4. t = r: Corollary 3.4 with Lemma 1.4.
- t = 1: Corollary 4.7. t = r−1: Corollary 4.7 with Lemma 1.4.
These exhaust 0 ≤ t ≤ r. ∎

**Remark 5.1 (where the slack range is used).** Only in E0/E1, through i ≥ i₀ =
⌊(q+1)/3⌋. Case M needs nothing. This is also why desk G's numerics show the worst
value at (q,i,r,t) = (130,44,6,2): that is the smallest i of the slack range at large q
(near p = 1/3, where the binomial profile at t = 2 peaks). Face V4c: the maximum over
q ∈ [5,130], r ∈ [6,130], i ∈ I_q, all t, is

    6387975/19844797 = 0.3218967…   at (q,i,r,t) = (130,44,6,2),

— exactly the witness printed by desk G, and below 80/243 = 0.3292181 (the q → ∞ limit).

**Remark 5.2 (how much room is left).** The three pieces give, uniformly,
a ≤ max(80/243, e^{−1.2927}, 0.3054) = 80/243; the binding piece is M. The proof is
therefore not merely "true with 1.3 % slack" in one spot: the whole inequality is a
1.2 %-tight version of a sharp limit statement.

---

## 6. The small-q cases q = 3, 4: repairing STEP

STEP as stated in `deskG-gapX-close.md` §6 has q ≥ 1 in its hypothesis. That is false:

**Fact 6.1.** Inside the slack range, the atoms ≥ 1/3 are exactly

    (q,i,r,t) = (3,1,6,0) : 28/84 = 1/3 ;   (3,3,6,6) : 1/3 ;
                (4,1,6,0) : 84/210 = 2/5 ;  (4,4,6,6) : 2/5 ;
                (4,1,7,0) : 4/11 ;          (4,4,7,7) : 4/11 ;
                (4,1,8,0) : 1/3 ;           (4,4,8,8) : 1/3

and no others (Theorem STEP covers q ≥ 5; q ∈ {3,4} is enumerated in faces V5, V8 and
`step_constants.py`, r ≤ 499, and for r ≥ 9 the only candidates q/(q+r) are < 1/3). For
q ≥ 5 the slack range excludes i = 1, and no atom reaches 1/3 (Theorem STEP).

So desk G's Case D (`q ≥ 3, r ≥ 6`) is not literally covered by STEP at q = 3,4. It is
nevertheless true, because the sweep never uses a single atom there: by (1.1) the step
is Σ_i ρ_x(i)a(i,t;q,r) with ρ_x the rank law of the element x produced by Lemma 5.1.

**Lemma 6.2 (rank laws at q = 3,4).** Let Q be a block chain of size q ∈ {3,4} and let
x ∈ Q have E[rank x]/(q+1) ∈ (1/3, 2/3). Then one of the following holds:

  (a) rank x is deterministic, and then (q, rank x) ∈ {(3,2), (4,2), (4,3)}; or
  (b) x is the free element of a B3 block, and its rank law is uniform on three
      consecutive integers {ν,ν+1,ν+2} ⊆ [1,q]; or
  (c) x is the p- or q-element of a B3 block, and its rank law is supported on two
      consecutive integers inside {2,3} (weights 2/3, 1/3).

*Proof.* q = 3: the block chains are chain3 (means 1,2,3) and B3 (means 4/3, 2, 8/3);
interior means are 2 (chain3, deterministic) and 2 (the free element of B3). q = 4: the
block chains are chain4 (means 1,2,3,4), B3⊕B1 (means 4/3, 2, 8/3, 4) and B1⊕B3
(means 1, 7/3, 3, 11/3); interior means are 2,3 (chain4), 2 and 8/3 (B3⊕B1), 7/3 and 3
(B1⊕B3). Of these, 2 and 3 are deterministic ranks or the B3 free element; 8/3 belongs
to the top element of the B3 (rank law δ₂ + 2δ₃, supported on {2,3}) and 7/3 to the
p-element (rank law 2δ₂ + δ₃, supported on {2,3}). In every case the support is either
a single rank in {2,3}, or {ν,ν+1,ν+2} with ν = 1 or 2, or a two-point subset of {2,3}. ∎

**Lemma 6.3 (the q = 3,4 atoms needed).** For all r ≥ 6 and all t:

  (i) a(2,t;3,r) < 1/3, a(2,t;4,r) < 1/3, a(3,t;4,r) < 1/3;
      in fact max_t a(2,t;3,r) ≤ 4/21, max_t a(2,t;4,r) ≤ 3/14, max_t a(3,t;4,r) ≤ 3/14;
  (ii) (1/3)·Σ_{i=ν}^{ν+2} a(i,t;q,r) ≤ (1/3)·q/(r+1) ≤ 4/21 for q ≤ 4.

*Proof.* (i) For 2 ≤ t ≤ r−2 Lemma 2.1 gives a ≤ M(r,t) ≤ M(r,2) = 80/243 < 1/3.
For t = 0 and t = 1 use (1.4),(1.3) in closed form:
a(2,0;3,r) = 6/((r+2)(r+3)), a(2,1;3,r) = 12r/((r+1)(r+2)(r+3));
a(2,0;4,r) = 12/((r+3)(r+4)), a(2,1;4,r) = 24r/((r+2)(r+3)(r+4));
a(3,0;4,r) = 24/((r+2)(r+3)(r+4)), a(3,1;4,r) = 72r/((r+1)(r+2)(r+3)(r+4));
each is ≤ 1/5 for r ≥ 6 (maxima at r = 6: 1/12, 1/7, 2/15, 1/5, 1/30, 3/35), so all
are < 1/3. t = r−1 and t = r follow from Lemma 1.4. The stated sharper maxima 4/21,
3/14, 3/14 are the exact values of max_t (table T5) and are not needed below.
(ii) The atoms are non-negative and Σ_{i=1}^{q} a(i,t;q,r) = q/(r+1) by Lemma 1.3, so
the sum over a subset of ranks is at most q/(r+1); for q ≤ 4, q/(3(r+1)) ≤ 4/21. ∎

**Corollary 6.4.** In Case D of desk G with q ∈ {3,4}, every sweep step is < 1/3:
in case (a) of Lemma 6.2 the step is the atom a(i,t) with i ∈ {2,3} < 1/3 by Lemma 6.3(i);
in case (c) it is a convex combination of a(2,t) and a(3,t), again < 1/3; in case (b) it
is (1/3)Σ_{i=ν}^{ν+2}a(i,t) < 1/3 by Lemma 6.3(ii).

So Theorem X's Case D is valid for every q ≥ 3.

---

## 7. Theorem X closed; Theorem SP

We can now assemble. Everything in `deskG-gapX-close.md` §2–§5 and §7 is used verbatim;
only the STEP input changes.

**Theorem X (= Lemma X).** Let Q,R be block chains. If Q ⊔ R has no strictly interior
pair, then {Q,R} = {chain2, chain1}, i.e. Q ⊔ R ≅ B3.

*Proof.* Follow desk G §7, Cases A–F, with the STEP input replaced by Theorem STEP
(this document) and Corollary 6.4:
- Case A (q=1), Case B (r=1), Case C (both chains), Case E (q,r ≤ 5), Case F
  (Q = chain2, all r): unchanged, as in desk G §7.
- Case D (q ≥ 3, r ≥ 6, and the mirror): Q ≠ chain2, q ≥ 3, so desk G's Lemma 5.1
  gives x ∈ Q with E[rank x]/(q+1) ∈ (1/3,2/3). Lemma 5.1's construction produces a
  B1 element (rank deterministic, equal to its mean), or the free element of a B3
  (support {ν,ν+1,ν+2}, mean ν+1), or the p-element (support {ν,ν+1}, mean ν+1/3), or
  the q-element (support {ν+1,ν+2}, mean ν+5/3). In each case every rank i of the
  support satisfies (q+1)/3 − 1 < i < 2(q+1)/3 + 1:
  for the p-element, ν = mean − 1/3 > (q+1)/3 − 1/3 and ν+1 = mean + 2/3 <
  2(q+1)/3 + 2/3; for the free element, ν = mean − 1 and ν+2 = mean + 1; for the
  q-element, ν+1 = mean − 2/3 and ν+2 = mean + 1/3; for B1, i = mean. So the step
  Σ_i ρ_x(i)a(i,t;q,r) is a convex combination of atoms with i ∈ I_q, each < 1/3 —
  by Theorem STEP for q ≥ 5, by Corollary 6.4 for q ∈ {3,4}. (The rank-in-slack-range
  claim is also verified exhaustively for q ≤ 200, face V12.) Lemma 2.1 of desk G
  (average identity + sweep) then produces y ∈ R with Pr[x<y] ∈ (1/3,2/3),
  contradicting interior-freeness. ∎

**Theorem SP.** For every N-free poset P: P is tight ⟺ P is a block chain with at least
one B3 block.

*Proof.* Desk 1's induction (§9 of desk G): (⟸) is Theorem A (block chains with a B3
are tight, e = 3^k, δ = 1/3, width 2); (⟹) uses Corollary P.1 (a sub-poset of an
interior-free poset is interior-free), the induction hypothesis (both factors of a
parallel composition are block chains) and Theorem X (the parallel step). The series
step is unchanged. With Theorem X now unconditional, the induction is complete. ∎

---

## 8. Corrections to desk G

**(8.1) STEP is false for q = 3,4.** See Fact 6.1. The repair is Corollary 6.4. Desk G's
own verification only covered q ≥ 5 (`gapx_pillars3.py`), which is why the exceptions
were not seen. The statement of STEP should read q ≥ 5, and the sweep needs the
rank-law argument of §6 for q = 3,4.

**(8.2) Lemma 6.2 is false without the p-restriction, and unnecessary.**
Lemma 6.2 of desk G asserts max_t a(i,t;q,r) ≤ max_t C(r,t)p^t(1−p)^{r−t} with
p = i/(q+1), and was tested with p ∈ (1/4,3/4). Without that restriction it fails:
(q,i,r) = (4,1,6) has p = 1/5, max_t a = a(1,0) = 2/5 = 0.4, while
max_t Bin(6,1/5) = 6144/15625 = 0.393216. Inside the tested box we reproduce desk G's
result: 13 950 checks, 0 violations (face F6 of `step_explore.py`). The present proof
does not use Lemma 6.2 at all: Lemma 2.1 replaces it by the *per-t* profile bound, which
is (a) elementary, (b) valid for all i, and (c) sharp (it produces exactly the constant
80/243 that the limit realises).

**(8.3) Reproduced numerics.** Desk G's two printed witnesses are reproduced exactly:
6387975/19844797 = 0.3218967 at (q,i,r,t) = (130,44,6,2) and 367524/1144055 = 0.3212468
at (119,40,6,2) (face V9). Its statement "verified for all q,r ≤ 130" holds for
q ≥ 5; the max over the full slack range including q = 3,4 is 2/5 at (4,1,6,0).

**(8.4) A self-correction inside this note (recorded because it is instructive).**
The first draft of §4 certified t = 1 through the *lower* bound
log y ≥ 2(y−1)/(y+1) of the Padé type, i.e. it verified X1 > 2(y−1)/(y+1) and concluded
X1 > log y. That inference is invalid: a lower bound for log y cannot certify
X1 > log y. The numerical margins of the draft were therefore meaningless. The corrected
criterion (§4.3) uses an *upper* bound U(y) ≥ log y, obtained from the atanh series, and
the margins quoted above (0.0876 at q = 13 for the range 5 ≤ q ≤ 4000, 16 % in the
exponential form for q > 4000) are margins of the correct inequality. Anyone re-using
this file should check the direction of any log comparison they add.

---

## 9. Verification faces

All exact (integer or `Fraction`); GP841.

| face | statement | scope | result |
|---|---|---|---|
| V1 | atom = beta-binomial point mass; (1.2) = (1.5) | q,r ≤ 8 | 0 violations |
| V2 | gap identity Σ_i a(i,t) = q/(r+1) | q,r ≤ 20, all t (4 600 checks) | 0 violations |
| V3a | profile bound a ≤ M(r,t) | q ≤ 20, r ≤ 13, all i,t (21 840) | 0 violations |
| V3b | M(r,t) ≤ M(r,2) on 2 ≤ t ≤ r−2 | r ≤ 200 | 0 violations |
| V3c | M(r,2) non-increasing | r ≤ 500 | 0 violations |
| V4 | max atom on the slack range, mode formula | q,r ≤ 130 (385 875 atoms) | 6387975/19844797 |
| V4b | mode formula = brute force | q,r < 40 | 0 violations |
| V4c | max atom, q ≥ 5 | q ≤ 130, r ≤ 130 | 6387975/19844797 at (130,44,6,2) |
| V5 | atoms ≥ 1/3, all i (not just the slack range) | q ≤ 7, r ≤ 60 | only i = 1 (t=0) and i = q (t=r); inside the slack range only q ≤ 4 |
| V6 | E0 criterion X0 > log 3 | q ≤ 400, r ≤ 60, all i | worst 1.29275 at (7,2,6) |
| W1 | U(y) ≥ log y; truncation at r = 6 | grid; q ≤ 4000 | excess ≤ 0.00116 |
| W2 | E1 criterion X1 > U(y) at r = 6, i = i₀ | 5 ≤ q ≤ 4000 (exact rational) | worst margin 0.08761 at q = 13 |
| W3 | i-monotonicity of X1 − log y | q ≤ 400, r ≤ 30, all i | 0 violations |
| W4 | r-monotonicity of X1 − log y | q ≤ 300, r ≤ 60, all i | 0 violations |
| W5 | E1 criterion, q ≤ 11, all i, r = 6 | exact rational | worst 0.08940 at (10,3) |
| W6 | tail chain q > 4000 | exact rational | F(4000) = 1.940562 ; exp(1.9405) ≥ 6.962231 > 6 |
| W7 | E1 criterion far field (floats, sanity) | q ≤ 10⁶, r ≤ 10⁵, 170 cases | worst 0.08761 (no violation) |
| V8 | atoms ≥ 1/3, q ∈ {3,4} | r ≤ 399 | 8 exceptions, all i = 1/q |
| V9 | desk G's witnesses | — | exact match |
| V11 | gap identity, q ∈ {3,4} | r ≤ 60, all t | exact |
| V12 | rank laws of interior-mean block elements lie in the slack range | q ≤ 200 | 0 violations |
| V14/T3 | sharpness a(i,2;q,6) → 80/243 | q ≤ 3·10⁵ | 0.32921481 |
| V15 | M(6,t) table; M(6,2) = 80/243 < 1/3 | exact | 240 < 243 |
| V16 | **Theorem STEP, brute force** (every t, no mode formula) | q ≤ 60, r ≤ 40 (603 120 atoms) | 0 violations; worst 61705/196664 = 0.31376 at (59,20,6,2) |

Faces V7, V10 and V13 of the earlier draft certified the *retracted* Padé criterion of
§8.4 and are no longer part of the proof; they are kept in `step_verify.py` /
`step_verify2.py` for the record.

---

## 10. What is still open

Nothing in GAP-X. Desk 1's **GAP-MAIN** ((★) for arbitrary posets) and **GAP-W2** are
untouched by this note and remain the only open items of the Theorem-SP programme; they
are independent of the parallel step.

The proof above uses only:
- desk G §2–§5 (average identity, sweep lemma, B3 triple identity and dichotomy,
  corrected middle-third lemma), all of which are proved there;
- desk G §7 Cases A–C, E, F (proved or finitely verified there);
- the new lemmas of this note (1.1–1.5, 2.1–2.3, 3.1–3.3, 4.1–4.7, 6.2–6.3), all proved
  above, together with the exact tables T1, T2.

---

## 11. Appendix: exact tables

**T1 (E0, r = 6, i = i₀ = ⌊(q+1)/3⌋).** X0 exceeds log 3 = 1.0986123 everywhere;
minimum 1.29275 at q = 7.

| q | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| i₀ | 2 | 2 | 2 | 3 | 3 | 3 | 4 | 4 | 4 | 5 | 5 |
| X0 | 1.6619 | 1.4536 | 1.2927 | 1.8197 | 1.6508 | 1.5109 | 1.9169 | 1.7749 | 1.6526 | 1.9830 | 1.8605 |

**T2 (E1, r = 6, i = i₀).** Margin X1 − U(y) > 0 everywhere (U the rational upper bound
of Lemma 4.3); minimum 0.08761 at q = 13.

| q | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| i₀ | 2 | 2 | 2 | 3 | 3 | 3 | 4 | 4 | 4 | 5 | 5 | 5 |
| margin | 0.27795 | 0.17442 | 0.10849 | 0.23247 | 0.14984 | 0.08940 | 0.21035 | 0.14164 | 0.08761 | 0.19746 | 0.13867 | 0.09034 |

The minimum over 5 ≤ q ≤ 4000 is 0.08761 (at q = 13); see face W2.

**T3 (sharpness).** a(i,2;q,6) with i = ⌊(q+1)/3⌋: 0.22727 (q=6), 0.30005 (30),
0.31953 (100), 0.32597 (300), 0.32823 (1000), 0.32889 (3000), 0.32912 (10⁴),
0.32919 (3·10⁴), 0.32921 (10⁵), 0.32921 (3·10⁵) → 80/243 = 0.3292181.

**T4 (the only atoms ≥ 1/3 on the slack range).** See Fact 6.1.

**T5 (q = 3,4 interior deterministic ranks).** max_t: a(2,·;3,6) ≤ 4/21 = 0.19048,
a(2,·;4,6) ≤ 3/14 = 0.21429, a(3,·;4,6) ≤ 3/14; at r = 400: 0.00373, 0.00442, 0.00442.
