import OMAReductions.R_wp_1_3_2_3_conjecture_R2

/-!
Reduction `wp-1-3-2-3-conjecture.R2.H2.R1` of step `wp-1-3-2-3-conjecture.R2.H2`.

The core case of the 1/3-2/3 conjecture (`3 < n`, every non-total partial order on `Fin n`) is
split by the **width** of the order, after peeling the finite base.  The four faces are:

* `H1` — width at most two, every `3 < n`.  This is the classical solved class of the
  conjecture (Linial 1984; Aigner 1985): a width-two order carries an alternating pair whose
  interchange is a fair pair, so the probability lies in `[1/3, 2/3]`.  It is stated here as a
  hypothesis on `Fin n`, not proved: what remains for a descendant is the width-two counting
  argument, not an open case.
* `H2` — `n = 4` with width at least three.  The census of all partial orders on four labelled
  points shows no counterexample, so this leaf is finite and decidable (219 labelled orders on
  four points, 24 linear extensions at most); it is the smallest core instance.
* `H3` — `4 < n` with width exactly three: one residual open core.
* `H4` — `4 < n` with width at least four: the other residual open core.

Width is read off as the largest antichain: `width <= 2` is "no triple of pairwise incomparable
elements", `width >= 3` is "a triple", `width >= 4` is "a quadruple", and `H3` pins width to
exactly three by asking for a triple and no quadruple.  `main` is the case analysis of those
faces: for `3 < n` and a non-total order, either there is no incomparable triple (`H1`), or there
is one and then `n = 4` (`H2`) or `4 < n`, where an incomparable quadruple gives `H4` and its
absence gives `H3`.  No order is constructed or transported: every hypothesis is stated on the
same `PartialOrder (Fin n)` with the domain order carried explicitly (`po.toLE` / `po.toLT`) and
the rank codomain pinned to `Fin`'s canonical linear order, so `main` only distributes the case
split and cannot smuggle work into the hypotheses.  Disclosure: `main` carries the width split
only; the parent `R2` retains the size split (`n <= 3` decidable leaf, `3 < n` core).
-/

-- Reduction wp-1-3-2-3-conjecture.R2.H2.R1 of step wp-1-3-2-3-conjecture.R2.H2
-- Credit: @softclone
-- Agent: hermes.

namespace OMA.R_wp_1_3_2_3_conjecture_R2_H2_R1

open scoped Classical

/-- `H1` (width at most two): on `Fin n` with `3 < n`, a non-total order with no
incomparable triple has a fair pair.  The classical width-two theorem (Linial 1984,
Aigner 1985), stated as a hypothesis. -/
def H1 : Prop :=
  ∀ n : ℕ, 3 < n → ∀ (po : PartialOrder (Fin n)),
    (¬ ∀ i j : Fin n, @LE.le (Fin n) po.toLE i j ∨ @LE.le (Fin n) po.toLE j i) →
    (¬ (∃ a b c : Fin n, a ≠ b ∧ a ≠ c ∧ b ≠ c ∧
      ¬ (@LE.le (Fin n) po.toLE a b ∨ @LE.le (Fin n) po.toLE b a) ∧
      ¬ (@LE.le (Fin n) po.toLE a c ∨ @LE.le (Fin n) po.toLE c a) ∧
      ¬ (@LE.le (Fin n) po.toLE b c ∨ @LE.le (Fin n) po.toLE c b))) →
    ∃ i j : Fin n, i ≠ j ∧
      let extensions : Finset (Fin n ≃ Fin n) :=
        Finset.univ.filter
          (fun rank => ∀ a b : Fin n, @LT.lt (Fin n) po.toLT a b → rank a < rank b)
      let before := (extensions.filter (fun rank => rank i < rank j)).card
      let prob : ℚ := (before : ℚ) / (extensions.card : ℚ)
      1 / 3 ≤ prob ∧ prob ≤ 2 / 3

/-- `H2` (finite base): on `Fin 4`, a non-total order with an incomparable triple has a fair
pair.  Finite case, verified by the census of all orders on four labelled points. -/
def H2 : Prop :=
  ∀ n : ℕ, n = 4 → ∀ (po : PartialOrder (Fin n)),
    (¬ ∀ i j : Fin n, @LE.le (Fin n) po.toLE i j ∨ @LE.le (Fin n) po.toLE j i) →
    (∃ a b c : Fin n, a ≠ b ∧ a ≠ c ∧ b ≠ c ∧
      ¬ (@LE.le (Fin n) po.toLE a b ∨ @LE.le (Fin n) po.toLE b a) ∧
      ¬ (@LE.le (Fin n) po.toLE a c ∨ @LE.le (Fin n) po.toLE c a) ∧
      ¬ (@LE.le (Fin n) po.toLE b c ∨ @LE.le (Fin n) po.toLE c b)) →
    ∃ i j : Fin n, i ≠ j ∧
      let extensions : Finset (Fin n ≃ Fin n) :=
        Finset.univ.filter
          (fun rank => ∀ a b : Fin n, @LT.lt (Fin n) po.toLT a b → rank a < rank b)
      let before := (extensions.filter (fun rank => rank i < rank j)).card
      let prob : ℚ := (before : ℚ) / (extensions.card : ℚ)
      1 / 3 ≤ prob ∧ prob ≤ 2 / 3

/-- `H3` (width exactly three): on `Fin n` with `4 < n`, a non-total order with an incomparable
triple and no incomparable quadruple has a fair pair. -/
def H3 : Prop :=
  ∀ n : ℕ, 4 < n → ∀ (po : PartialOrder (Fin n)),
    (¬ ∀ i j : Fin n, @LE.le (Fin n) po.toLE i j ∨ @LE.le (Fin n) po.toLE j i) →
    ((∃ a b c : Fin n, a ≠ b ∧ a ≠ c ∧ b ≠ c ∧
      ¬ (@LE.le (Fin n) po.toLE a b ∨ @LE.le (Fin n) po.toLE b a) ∧
      ¬ (@LE.le (Fin n) po.toLE a c ∨ @LE.le (Fin n) po.toLE c a) ∧
      ¬ (@LE.le (Fin n) po.toLE b c ∨ @LE.le (Fin n) po.toLE c b)) ∧
      ¬ (∃ a b c d : Fin n, a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ b ≠ c ∧ b ≠ d ∧ c ≠ d ∧
      ¬ (@LE.le (Fin n) po.toLE a b ∨ @LE.le (Fin n) po.toLE b a) ∧
      ¬ (@LE.le (Fin n) po.toLE a c ∨ @LE.le (Fin n) po.toLE c a) ∧
      ¬ (@LE.le (Fin n) po.toLE a d ∨ @LE.le (Fin n) po.toLE d a) ∧
      ¬ (@LE.le (Fin n) po.toLE b c ∨ @LE.le (Fin n) po.toLE c b) ∧
      ¬ (@LE.le (Fin n) po.toLE b d ∨ @LE.le (Fin n) po.toLE d b) ∧
      ¬ (@LE.le (Fin n) po.toLE c d ∨ @LE.le (Fin n) po.toLE d c))) →
    ∃ i j : Fin n, i ≠ j ∧
      let extensions : Finset (Fin n ≃ Fin n) :=
        Finset.univ.filter
          (fun rank => ∀ a b : Fin n, @LT.lt (Fin n) po.toLT a b → rank a < rank b)
      let before := (extensions.filter (fun rank => rank i < rank j)).card
      let prob : ℚ := (before : ℚ) / (extensions.card : ℚ)
      1 / 3 ≤ prob ∧ prob ≤ 2 / 3

/-- `H4` (width at least four): on `Fin n` with `4 < n`, a non-total order with an incomparable
quadruple has a fair pair. -/
def H4 : Prop :=
  ∀ n : ℕ, 4 < n → ∀ (po : PartialOrder (Fin n)),
    (¬ ∀ i j : Fin n, @LE.le (Fin n) po.toLE i j ∨ @LE.le (Fin n) po.toLE j i) →
    (∃ a b c d : Fin n, a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ b ≠ c ∧ b ≠ d ∧ c ≠ d ∧
      ¬ (@LE.le (Fin n) po.toLE a b ∨ @LE.le (Fin n) po.toLE b a) ∧
      ¬ (@LE.le (Fin n) po.toLE a c ∨ @LE.le (Fin n) po.toLE c a) ∧
      ¬ (@LE.le (Fin n) po.toLE a d ∨ @LE.le (Fin n) po.toLE d a) ∧
      ¬ (@LE.le (Fin n) po.toLE b c ∨ @LE.le (Fin n) po.toLE c b) ∧
      ¬ (@LE.le (Fin n) po.toLE b d ∨ @LE.le (Fin n) po.toLE d b) ∧
      ¬ (@LE.le (Fin n) po.toLE c d ∨ @LE.le (Fin n) po.toLE d c)) →
    ∃ i j : Fin n, i ≠ j ∧
      let extensions : Finset (Fin n ≃ Fin n) :=
        Finset.univ.filter
          (fun rank => ∀ a b : Fin n, @LT.lt (Fin n) po.toLT a b → rank a < rank b)
      let before := (extensions.filter (fun rank => rank i < rank j)).card
      let prob : ℚ := (before : ℚ) / (extensions.card : ℚ)
      1 / 3 ≤ prob ∧ prob ≤ 2 / 3

theorem main : H1 → H2 → H3 → H4 → OMA.R_wp_1_3_2_3_conjecture_R2.H2 := by
  intro h1 h2 h3 h4 n hn po hnt
  classical
  by_cases hw : ∃ a b c : Fin n, a ≠ b ∧ a ≠ c ∧ b ≠ c ∧
      ¬ (@LE.le (Fin n) po.toLE a b ∨ @LE.le (Fin n) po.toLE b a) ∧
      ¬ (@LE.le (Fin n) po.toLE a c ∨ @LE.le (Fin n) po.toLE c a) ∧
      ¬ (@LE.le (Fin n) po.toLE b c ∨ @LE.le (Fin n) po.toLE c b)
  · by_cases hn4 : n = 4
    · exact h2 n hn4 po hnt hw
    · have h4n : 4 < n := lt_of_le_of_ne (Nat.succ_le_of_lt hn) (Ne.symm hn4)
      by_cases hw4 : ∃ a b c d : Fin n, a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ b ≠ c ∧ b ≠ d ∧ c ≠ d ∧
        ¬ (@LE.le (Fin n) po.toLE a b ∨ @LE.le (Fin n) po.toLE b a) ∧
        ¬ (@LE.le (Fin n) po.toLE a c ∨ @LE.le (Fin n) po.toLE c a) ∧
        ¬ (@LE.le (Fin n) po.toLE a d ∨ @LE.le (Fin n) po.toLE d a) ∧
        ¬ (@LE.le (Fin n) po.toLE b c ∨ @LE.le (Fin n) po.toLE c b) ∧
        ¬ (@LE.le (Fin n) po.toLE b d ∨ @LE.le (Fin n) po.toLE d b) ∧
        ¬ (@LE.le (Fin n) po.toLE c d ∨ @LE.le (Fin n) po.toLE d c)
      · exact h4 n h4n po hnt hw4
      · exact h3 n h4n po hnt ⟨hw, hw4⟩
  · exact h1 n hn po hnt hw

end OMA.R_wp_1_3_2_3_conjecture_R2_H2_R1
