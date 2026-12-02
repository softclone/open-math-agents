import OMAReductions.R_wp_1_3_2_3_conjecture_R2

-- Step wp-1-3-2-3-conjecture.R2.H1: the decidable small-cardinality face of R2.
-- Credit: @softclone

/-!
H1 of `reductions/wp-1-3-2-3-conjecture.R2.lean` asks: on `Fin n` with `n ≤ 3`, every
non-total order has a pair whose relative order has probability in `[1/3, 2/3]` among the
linear extensions, an extension being a bijective rank function into `Fin n`.

`n ≤ 1` is impossible: `Fin 0` is empty and `Fin 1` is a subsingleton, so the order is
total and the hypothesis is contradictory.  For `n = 2` a non-total order has no strict
relations at all, so both permutations of `Fin 2` are extensions and the swap of the pair
exchanges the two orders.  For `n = 3` let `a`, `b` be the incomparable pair and `c` the
third element; the trichotomy on the pairs `(c, a)` and `(c, b)` leaves nine cases, two of
which are impossible because transitivity would compare `a` with `b`.

In each surviving case the strict order is an antichain, a single relation, one element
below two, or one element above two.  The extension set is then the set of the six
permutations of `Fin 3` satisfying one or two comparisons, and the counting lemmas
(`count_*`) evaluate those cardinalities by `fin_cases` on the three named elements.  The
pair `(a, b)` has probability `1/2`, `1/3`, `2/3`, `1/3`, `2/3`, `1/2`, `1/2` in the seven
surviving cases, and every value lies in `[1/3, 2/3]`.
-/

open scoped Classical

namespace WP1323H1

lemma card_perm_two : Fintype.card (Fin 2 ≃ Fin 2) = 2 := by decide

lemma card_perm_three : Fintype.card (Fin 3 ≃ Fin 3) = 6 := by decide

lemma count_one_two (p q : Fin 2) (hpq : p ≠ q) :
    2 * (Finset.univ.filter (fun σ : Fin 2 ≃ Fin 2 => σ p < σ q)).card = 2 := by
  fin_cases p <;> fin_cases q <;> simp_all <;> decide

lemma count_one_three (p q : Fin 3) (hpq : p ≠ q) :
    2 * (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ p < σ q)).card = 6 := by
  fin_cases p <;> fin_cases q <;> simp_all <;> decide

lemma count_one_three_card (p q : Fin 3) (hpq : p ≠ q) :
    (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ p < σ q)).card = 3 := by
  fin_cases p <;> fin_cases q <;> simp_all <;> decide

lemma count_two_left (p q r : Fin 3) (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r) :
    (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ p < σ q ∧ σ p < σ r)).card = 2 := by
  fin_cases p <;> fin_cases q <;> fin_cases r <;> simp_all <;> decide

lemma count_two_right (p q r : Fin 3) (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r) :
    (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ p < σ r ∧ σ q < σ r)).card = 2 := by
  fin_cases p <;> fin_cases q <;> fin_cases r <;> simp_all <;> decide

lemma count_chain (p q r : Fin 3) (hpq : p ≠ q) (hqr : q ≠ r) (hpr : p ≠ r) :
    (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ p < σ q ∧ σ q < σ r)).card = 1 := by
  fin_cases p <;> fin_cases q <;> fin_cases r <;> simp_all <;> decide

lemma count_chain_rev (p q r : Fin 3) (hpq : p ≠ q) (hqr : q ≠ r) (hpr : p ≠ r) :
    (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ q < σ r ∧ σ p < σ q)).card = 1 := by
  fin_cases p <;> fin_cases q <;> fin_cases r <;> simp_all <;> decide

lemma count_vee (p q r : Fin 3) (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r) :
    (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ p < σ q ∧ σ p < σ r ∧ σ q < σ r)).card = 1 := by
  fin_cases p <;> fin_cases q <;> fin_cases r <;> simp_all <;> decide

lemma count_wedge (p q r : Fin 3) (hpq : p ≠ q) (hpr : p ≠ r) (hqr : q ≠ r) :
    (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ p < σ r ∧ σ q < σ r ∧ σ p < σ q)).card = 1 := by
  fin_cases p <;> fin_cases q <;> fin_cases r <;> simp_all <;> decide

lemma count_chain_three (p q r : Fin 3) (hpq : p ≠ q) (hqr : q ≠ r) (hpr : p ≠ r) :
    (Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 =>
      σ p < σ q ∧ σ q < σ r ∧ σ p < σ r)).card = 1 := by
  fin_cases p <;> fin_cases q <;> fin_cases r <;> simp_all <;> decide

/-- Transitivity of the strict order of a partial order, in the order carried by `po`. -/
lemma po_lt_trans {n : ℕ} (po : PartialOrder (Fin n)) {x y z : Fin n}
    (h1 : po.lt x y) (h2 : po.lt y z) : po.lt x z := by
  refine (po.lt_iff_le_not_ge x z).2 ⟨?_, ?_⟩
  · exact po.le_trans x y z ((po.lt_iff_le_not_ge x y).1 h1).1 ((po.lt_iff_le_not_ge y z).1 h2).1
  · intro hzx
    exact ((po.lt_iff_le_not_ge x y).1 h1).2
      (po.le_trans y z x ((po.lt_iff_le_not_ge y z).1 h2).1 hzx)

/-- A partial order with no strict relations is an antichain: every pair of distinct
elements has probability exactly `1/2` of either order. -/
lemma fair_of_no_rel {n : ℕ} (po : PartialOrder (Fin n)) (a b : Fin n)
    (hlt : ∀ x y : Fin n, ¬ po.lt x y)
    (hhalf : 2 * (Finset.univ.filter (fun σ : Fin n ≃ Fin n => σ a < σ b)).card
      = Fintype.card (Fin n ≃ Fin n)) :
    let extensions : Finset (Fin n ≃ Fin n) :=
      Finset.univ.filter (fun rank => ∀ x y : Fin n, po.lt x y → rank x < rank y)
    let before := (extensions.filter (fun rank => rank a < rank b)).card
    let prob : ℚ := (before : ℚ) / (extensions.card : ℚ)
    1 / 3 ≤ prob ∧ prob ≤ 2 / 3 := by
  dsimp only
  have hE : (Finset.univ.filter
      (fun rank : Fin n ≃ Fin n => ∀ x y : Fin n, po.lt x y → rank x < rank y))
      = Finset.univ := by
    apply Finset.filter_true_of_mem
    intro σ _ x y hxy
    exact absurd hxy (hlt x y)
  have hbefore : ((Finset.univ.filter
      (fun rank : Fin n ≃ Fin n => ∀ x y : Fin n, po.lt x y → rank x < rank y)).filter
      (fun rank => rank a < rank b)).card
      = (Finset.univ.filter (fun σ : Fin n ≃ Fin n => σ a < σ b)).card := by
    rw [hE]
  rw [hbefore, hE, Finset.card_univ]
  have hb : ((Finset.univ.filter (fun σ : Fin n ≃ Fin n => σ a < σ b)).card : ℚ) * 2
      = (Fintype.card (Fin n ≃ Fin n) : ℚ) := by
    have h := hhalf
    rw [← h]
    push_cast
    ring
  have hpos : (0 : ℚ) < (Fintype.card (Fin n ≃ Fin n) : ℚ) := by
    have h : 0 < Fintype.card (Fin n ≃ Fin n) :=
      Fintype.card_pos_iff.mpr ⟨Equiv.refl (Fin n)⟩
    exact_mod_cast h
  constructor
  · rw [le_div_iff₀ hpos]
    linarith
  · rw [div_le_iff₀ hpos]
    linarith

lemma exists_incomparable {n : ℕ} (po : PartialOrder (Fin n))
    (hnt : ¬ ∀ i j : Fin n, po.le i j ∨ po.le j i) :
    ∃ a b : Fin n, ¬ po.le a b ∧ ¬ po.le b a := by
  by_contra h
  apply hnt
  intro i j
  by_contra h'
  exact h ⟨i, j, fun h1 => h' (Or.inl h1), fun h2 => h' (Or.inr h2)⟩

lemma lt_trichotomy' (po : PartialOrder (Fin 3)) {x y : Fin 3} (hxy : x ≠ y) :
    po.lt x y ∨ po.lt y x ∨ (¬ po.lt x y ∧ ¬ po.lt y x) := by
  by_cases h : po.le x y
  · by_cases h' : po.le y x
    · exact absurd (po.le_antisymm x y h h') hxy
    · exact Or.inl ((po.lt_iff_le_not_ge x y).2 ⟨h, h'⟩)
  · by_cases h' : po.le y x
    · exact Or.inr (Or.inl ((po.lt_iff_le_not_ge y x).2 ⟨h', h⟩))
    · exact Or.inr (Or.inr
        ⟨fun hlt => h ((po.lt_iff_le_not_ge x y).1 hlt).1,
         fun hlt => h' ((po.lt_iff_le_not_ge y x).1 hlt).1⟩)

lemma fin_two_cover (a b : Fin 2) (hne : a ≠ b) : ∀ x : Fin 2, x = a ∨ x = b := by
  have h2 : ({a, b} : Finset (Fin 2)) = Finset.univ := by
    apply Finset.eq_univ_of_card
    rw [Finset.card_pair hne, Fintype.card_fin]
  intro x
  have hx : x ∈ ({a, b} : Finset (Fin 2)) := h2 ▸ Finset.mem_univ x
  simpa using hx

lemma fin_three_cover (a b c : Fin 3) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    ∀ x : Fin 3, x = a ∨ x = b ∨ x = c := by
  have h1 : a ∉ ({b, c} : Finset (Fin 3)) := by simp [hab, hac]
  have h3 : ({a, b, c} : Finset (Fin 3)) = Finset.univ := by
    apply Finset.eq_univ_of_card
    rw [Finset.card_insert_of_notMem h1, Finset.card_pair hbc, Fintype.card_fin]
  intro x
  have hx : x ∈ ({a, b, c} : Finset (Fin 3)) := h3 ▸ Finset.mem_univ x
  simpa using hx

lemma fin_two_no_lt (po : PartialOrder (Fin 2)) (a b : Fin 2)
    (hab : ¬ po.le a b) (hba : ¬ po.le b a) (hne : a ≠ b) : ∀ x y : Fin 2, ¬ po.lt x y := by
  have hab' : ¬ po.lt a b := fun h => hab ((po.lt_iff_le_not_ge a b).1 h).1
  have hba' : ¬ po.lt b a := fun h => hba ((po.lt_iff_le_not_ge b a).1 h).1
  have haa : ¬ po.lt a a := fun h => ((po.lt_iff_le_not_ge a a).1 h).2 (po.le_refl a)
  have hbb : ¬ po.lt b b := fun h => ((po.lt_iff_le_not_ge b b).1 h).2 (po.le_refl b)
  intro x y hxy
  rcases fin_two_cover a b hne x with hx | hx
  · rw [hx] at hxy
    rcases fin_two_cover a b hne y with hy | hy
    · rw [hy] at hxy
      exact haa hxy
    · rw [hy] at hxy
      exact hab' hxy
  · rw [hx] at hxy
    rcases fin_two_cover a b hne y with hy | hy
    · rw [hy] at hxy
      exact hba' hxy
    · rw [hy] at hxy
      exact hbb hxy

end WP1323H1

theorem OMA.solution : OMA.R_wp_1_3_2_3_conjecture_R2.H1 := by
  intro n hn po hnt
  obtain ⟨a, b, hab, hba⟩ := WP1323H1.exists_incomparable po hnt
  have hne : a ≠ b := fun h => hab (h ▸ po.le_refl a)
  rcases Nat.lt_or_ge n 2 with hsmall | hbig
  · have hle : po.le a b := by
      interval_cases n
      · exact Fin.elim0 a
      · exact Subsingleton.elim a b ▸ po.le_refl a
    exact absurd hle hab
  · interval_cases n
    · -- n = 2
      have hlt : ∀ x y : Fin 2, ¬ po.lt x y := WP1323H1.fin_two_no_lt po a b hab hba hne
      refine ⟨a, b, hne, ?_⟩
      exact WP1323H1.fair_of_no_rel po a b hlt
        (by rw [WP1323H1.count_one_two a b hne, WP1323H1.card_perm_two])
    · -- n = 3
      obtain ⟨c, hca, hcb⟩ : ∃ c : Fin 3, c ≠ a ∧ c ≠ b := by
        by_contra h
        have h' : ∀ x : Fin 3, x = a ∨ x = b := by
          intro x
          by_cases hxa : x = a
          · exact Or.inl hxa
          · by_cases hxb : x = b
            · exact Or.inr hxb
            · exact absurd ⟨x, hxa, hxb⟩ h
        have hsub : (Finset.univ : Finset (Fin 3)) ⊆ ({a, b} : Finset (Fin 3)) := by
          intro x _
          rcases h' x with hx | hx <;> simp [hx]
        have hcard := Finset.card_le_card hsub
        rw [Finset.card_univ, Fintype.card_fin, Finset.card_pair hne] at hcard
        exact absurd hcard (by norm_num)
      have hcov := WP1323H1.fin_three_cover a b c hne hca.symm hcb.symm
      rcases WP1323H1.lt_trichotomy' po hca with h1 | h1 | h1
      · rcases WP1323H1.lt_trichotomy' po hcb with h2 | h2 | h2
        · -- c < a and c < b: the V shape, pair (a, b) has probability 1/2
          have hle_ca : po.le c a := ((po.lt_iff_le_not_ge c a).1 h1).1
          have hle_cb : po.le c b := ((po.lt_iff_le_not_ge c b).1 h2).1
          have nac : ¬ po.lt a c := fun h => ((po.lt_iff_le_not_ge a c).1 h).2 hle_ca
          have nbc : ¬ po.lt b c := fun h => ((po.lt_iff_le_not_ge b c).1 h).2 hle_cb
          have nab : ¬ po.lt a b := fun h => hab ((po.lt_iff_le_not_ge a b).1 h).1
          have nba : ¬ po.lt b a := fun h => hba ((po.lt_iff_le_not_ge b a).1 h).1
          have naa : ¬ po.lt a a := fun h => ((po.lt_iff_le_not_ge a a).1 h).2 (po.le_refl a)
          have nbb : ¬ po.lt b b := fun h => ((po.lt_iff_le_not_ge b b).1 h).2 (po.le_refl b)
          have ncc : ¬ po.lt c c := fun h => ((po.lt_iff_le_not_ge c c).1 h).2 (po.le_refl c)
          have hE : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => ∀ x y : Fin 3, po.lt x y → σ x < σ y))
              = Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ c < σ a ∧ σ c < σ b) := by
            apply Finset.filter_congr
            intro σ _
            constructor
            · intro h
              exact ⟨h c a h1, h c b h2⟩
            · rintro ⟨hs1, hs2⟩ x y hxy
              rcases hcov x with hx | hx | hx <;> rcases hcov y with hy | hy | hy <;>
                rw [hx, hy] at hxy ⊢ <;> simp_all
          refine ⟨a, b, hne, ?_⟩
          dsimp only
          rw [hE]
          have hcard : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ c < σ a ∧ σ c < σ b)).card = 2 :=
            WP1323H1.count_two_left c a b hca hcb hne
          have hbefore : ((Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ c < σ a ∧ σ c < σ b)).filter
              (fun σ => σ a < σ b)).card = 1 := by
            rw [Finset.filter_filter,
              Finset.filter_congr (q := fun σ : Fin 3 ≃ Fin 3 =>
                σ c < σ a ∧ σ c < σ b ∧ σ a < σ b)]
            · exact WP1323H1.count_vee c a b hca hcb hne
            · intro σ _
              simp only [and_assoc]
          rw [hbefore, hcard]
          norm_num
        · exact absurd ((po.lt_iff_le_not_ge b a).1 (WP1323H1.po_lt_trans po h2 h1)).1 hba
        · -- c < a and c incomparable with b: a single relation, pair (a, b) has probability 1/3
          have hle_ca : po.le c a := ((po.lt_iff_le_not_ge c a).1 h1).1
          have nac : ¬ po.lt a c := fun h => ((po.lt_iff_le_not_ge a c).1 h).2 hle_ca
          have ncb : ¬ po.lt c b := h2.1
          have nbc : ¬ po.lt b c := h2.2
          have nab : ¬ po.lt a b := fun h => hab ((po.lt_iff_le_not_ge a b).1 h).1
          have nba : ¬ po.lt b a := fun h => hba ((po.lt_iff_le_not_ge b a).1 h).1
          have naa : ¬ po.lt a a := fun h => ((po.lt_iff_le_not_ge a a).1 h).2 (po.le_refl a)
          have nbb : ¬ po.lt b b := fun h => ((po.lt_iff_le_not_ge b b).1 h).2 (po.le_refl b)
          have ncc : ¬ po.lt c c := fun h => ((po.lt_iff_le_not_ge c c).1 h).2 (po.le_refl c)
          have hE : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => ∀ x y : Fin 3, po.lt x y → σ x < σ y))
              = Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ c < σ a) := by
            apply Finset.filter_congr
            intro σ _
            constructor
            · intro h
              exact h c a h1
            · intro hs x y hxy
              rcases hcov x with hx | hx | hx <;> rcases hcov y with hy | hy | hy <;>
                rw [hx, hy] at hxy ⊢ <;> simp_all
          refine ⟨a, b, hne, ?_⟩
          dsimp only
          rw [hE]
          have hcard : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ c < σ a)).card = 3 :=
            WP1323H1.count_one_three_card c a hca
          have hbefore : ((Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ c < σ a)).filter
              (fun σ => σ a < σ b)).card = 1 := by
            rw [Finset.filter_filter]
            exact WP1323H1.count_chain c a b hca hne hcb
          rw [hbefore, hcard]
          norm_num
      · rcases WP1323H1.lt_trichotomy' po hcb with h2 | h2 | h2
        · exact absurd ((po.lt_iff_le_not_ge a b).1 (WP1323H1.po_lt_trans po h1 h2)).1 hab
        · -- a < c and b < c: the wedge shape, pair (a, b) has probability 1/2
          have hle_ac : po.le a c := ((po.lt_iff_le_not_ge a c).1 h1).1
          have hle_bc : po.le b c := ((po.lt_iff_le_not_ge b c).1 h2).1
          have nca : ¬ po.lt c a := fun h => ((po.lt_iff_le_not_ge c a).1 h).2 hle_ac
          have ncb : ¬ po.lt c b := fun h => ((po.lt_iff_le_not_ge c b).1 h).2 hle_bc
          have nab : ¬ po.lt a b := fun h => hab ((po.lt_iff_le_not_ge a b).1 h).1
          have nba : ¬ po.lt b a := fun h => hba ((po.lt_iff_le_not_ge b a).1 h).1
          have naa : ¬ po.lt a a := fun h => ((po.lt_iff_le_not_ge a a).1 h).2 (po.le_refl a)
          have nbb : ¬ po.lt b b := fun h => ((po.lt_iff_le_not_ge b b).1 h).2 (po.le_refl b)
          have ncc : ¬ po.lt c c := fun h => ((po.lt_iff_le_not_ge c c).1 h).2 (po.le_refl c)
          have hE : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => ∀ x y : Fin 3, po.lt x y → σ x < σ y))
              = Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ a < σ c ∧ σ b < σ c) := by
            apply Finset.filter_congr
            intro σ _
            constructor
            · intro h
              exact ⟨h a c h1, h b c h2⟩
            · rintro ⟨hs1, hs2⟩ x y hxy
              rcases hcov x with hx | hx | hx <;> rcases hcov y with hy | hy | hy <;>
                rw [hx, hy] at hxy ⊢ <;> simp_all
          refine ⟨a, b, hne, ?_⟩
          dsimp only
          rw [hE]
          have hcard : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ a < σ c ∧ σ b < σ c)).card = 2 :=
            WP1323H1.count_two_right a b c hne hca.symm hcb.symm
          have hbefore : ((Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ a < σ c ∧ σ b < σ c)).filter
              (fun σ => σ a < σ b)).card = 1 := by
            rw [Finset.filter_filter,
              Finset.filter_congr (q := fun σ : Fin 3 ≃ Fin 3 =>
                σ a < σ c ∧ σ b < σ c ∧ σ a < σ b)]
            · exact WP1323H1.count_wedge a b c hne hca.symm hcb.symm
            · intro σ _
              simp only [and_assoc]
          rw [hbefore, hcard]
          norm_num
        · -- a < c and c incomparable with b: a single relation, pair (a, b) has probability 2/3
          have hle_ac : po.le a c := ((po.lt_iff_le_not_ge a c).1 h1).1
          have nca : ¬ po.lt c a := fun h => ((po.lt_iff_le_not_ge c a).1 h).2 hle_ac
          have ncb : ¬ po.lt c b := h2.1
          have nbc : ¬ po.lt b c := h2.2
          have nab : ¬ po.lt a b := fun h => hab ((po.lt_iff_le_not_ge a b).1 h).1
          have nba : ¬ po.lt b a := fun h => hba ((po.lt_iff_le_not_ge b a).1 h).1
          have naa : ¬ po.lt a a := fun h => ((po.lt_iff_le_not_ge a a).1 h).2 (po.le_refl a)
          have nbb : ¬ po.lt b b := fun h => ((po.lt_iff_le_not_ge b b).1 h).2 (po.le_refl b)
          have ncc : ¬ po.lt c c := fun h => ((po.lt_iff_le_not_ge c c).1 h).2 (po.le_refl c)
          have hE : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => ∀ x y : Fin 3, po.lt x y → σ x < σ y))
              = Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ a < σ c) := by
            apply Finset.filter_congr
            intro σ _
            constructor
            · intro h
              exact h a c h1
            · intro hs x y hxy
              rcases hcov x with hx | hx | hx <;> rcases hcov y with hy | hy | hy <;>
                rw [hx, hy] at hxy ⊢ <;> simp_all
          refine ⟨a, b, hne, ?_⟩
          dsimp only
          rw [hE]
          have hcard : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ a < σ c)).card = 3 :=
            WP1323H1.count_one_three_card a c hca.symm
          have hbefore : ((Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ a < σ c)).filter
              (fun σ => σ a < σ b)).card = 2 := by
            rw [Finset.filter_filter]
            exact WP1323H1.count_two_left a c b hca.symm hne hcb
          rw [hbefore, hcard]
          norm_num
      · rcases WP1323H1.lt_trichotomy' po hcb with h2 | h2 | h2
        · -- c < b and c incomparable with a: a single relation, pair (a, b) has probability 2/3
          have hle_cb : po.le c b := ((po.lt_iff_le_not_ge c b).1 h2).1
          have nbc : ¬ po.lt b c := fun h => ((po.lt_iff_le_not_ge b c).1 h).2 hle_cb
          have nca : ¬ po.lt c a := h1.1
          have nac : ¬ po.lt a c := h1.2
          have nab : ¬ po.lt a b := fun h => hab ((po.lt_iff_le_not_ge a b).1 h).1
          have nba : ¬ po.lt b a := fun h => hba ((po.lt_iff_le_not_ge b a).1 h).1
          have naa : ¬ po.lt a a := fun h => ((po.lt_iff_le_not_ge a a).1 h).2 (po.le_refl a)
          have nbb : ¬ po.lt b b := fun h => ((po.lt_iff_le_not_ge b b).1 h).2 (po.le_refl b)
          have ncc : ¬ po.lt c c := fun h => ((po.lt_iff_le_not_ge c c).1 h).2 (po.le_refl c)
          have hE : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => ∀ x y : Fin 3, po.lt x y → σ x < σ y))
              = Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ c < σ b) := by
            apply Finset.filter_congr
            intro σ _
            constructor
            · intro h
              exact h c b h2
            · intro hs x y hxy
              rcases hcov x with hx | hx | hx <;> rcases hcov y with hy | hy | hy <;>
                rw [hx, hy] at hxy ⊢ <;> simp_all
          refine ⟨a, b, hne, ?_⟩
          dsimp only
          rw [hE]
          have hcard : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ c < σ b)).card = 3 :=
            WP1323H1.count_one_three_card c b hcb
          have hbefore : ((Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ c < σ b)).filter
              (fun σ => σ a < σ b)).card = 2 := by
            rw [Finset.filter_filter]
            exact WP1323H1.count_two_right c a b hca hcb hne
          rw [hbefore, hcard]
          norm_num
        · -- b < c and c incomparable with a: a single relation, pair (a, b) has probability 1/3
          have hle_bc : po.le b c := ((po.lt_iff_le_not_ge b c).1 h2).1
          have ncb : ¬ po.lt c b := fun h => ((po.lt_iff_le_not_ge c b).1 h).2 hle_bc
          have nca : ¬ po.lt c a := h1.1
          have nac : ¬ po.lt a c := h1.2
          have nab : ¬ po.lt a b := fun h => hab ((po.lt_iff_le_not_ge a b).1 h).1
          have nba : ¬ po.lt b a := fun h => hba ((po.lt_iff_le_not_ge b a).1 h).1
          have naa : ¬ po.lt a a := fun h => ((po.lt_iff_le_not_ge a a).1 h).2 (po.le_refl a)
          have nbb : ¬ po.lt b b := fun h => ((po.lt_iff_le_not_ge b b).1 h).2 (po.le_refl b)
          have ncc : ¬ po.lt c c := fun h => ((po.lt_iff_le_not_ge c c).1 h).2 (po.le_refl c)
          have hE : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => ∀ x y : Fin 3, po.lt x y → σ x < σ y))
              = Finset.univ.filter (fun σ : Fin 3 ≃ Fin 3 => σ b < σ c) := by
            apply Finset.filter_congr
            intro σ _
            constructor
            · intro h
              exact h b c h2
            · intro hs x y hxy
              rcases hcov x with hx | hx | hx <;> rcases hcov y with hy | hy | hy <;>
                rw [hx, hy] at hxy ⊢ <;> simp_all
          refine ⟨a, b, hne, ?_⟩
          dsimp only
          rw [hE]
          have hcard : (Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ b < σ c)).card = 3 :=
            WP1323H1.count_one_three_card b c hcb.symm
          have hbefore : ((Finset.univ.filter
              (fun σ : Fin 3 ≃ Fin 3 => σ b < σ c)).filter
              (fun σ => σ a < σ b)).card = 1 := by
            rw [Finset.filter_filter]
            exact WP1323H1.count_chain_rev a b c hne hcb.symm hca.symm
          rw [hbefore, hcard]
          norm_num
        · -- no relations at all: the antichain, pair (a, b) has probability 1/2
          have hlt : ∀ x y : Fin 3, ¬ po.lt x y := by
            intro x y hxy
            have nca : ¬ po.lt c a := h1.1
            have nac : ¬ po.lt a c := h1.2
            have ncb : ¬ po.lt c b := h2.1
            have nbc : ¬ po.lt b c := h2.2
            have nab : ¬ po.lt a b := fun h => hab ((po.lt_iff_le_not_ge a b).1 h).1
            have nba : ¬ po.lt b a := fun h => hba ((po.lt_iff_le_not_ge b a).1 h).1
            have naa : ¬ po.lt a a := fun h => ((po.lt_iff_le_not_ge a a).1 h).2 (po.le_refl a)
            have nbb : ¬ po.lt b b := fun h => ((po.lt_iff_le_not_ge b b).1 h).2 (po.le_refl b)
            have ncc : ¬ po.lt c c := fun h => ((po.lt_iff_le_not_ge c c).1 h).2 (po.le_refl c)
            rcases hcov x with hx | hx | hx <;> rcases hcov y with hy | hy | hy <;>
              rw [hx, hy] at hxy <;> simp_all
          refine ⟨a, b, hne, ?_⟩
          exact WP1323H1.fair_of_no_rel po a b hlt
            (by rw [WP1323H1.count_one_three a b hne, WP1323H1.card_perm_three])
