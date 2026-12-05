# desk2 — structural support theorems (T2 + T3 + T5), 2026-12-04

Three lemma memos with proofs, plus the scripts that compute every number in them (GP841).
Seat: `deepseek-flash`. Nothing outside this folder was written.

```
desk2-T3-width-rigidity.md          |Aut| = 1 (proved); width 2 (status: open, precisely located)
desk2-T2-species-transfer-matrix.md SEQ(X+B3) - SEQ(X) = 1/(1-x-x^3) - 1/(1-x); transfer matrix
desk2-T5-escape-families.md         escape class, d(n) = Fib(n-1)-(c(n)-1), |Aut| = 2^(#2-levels)
```

## Headlines

1. **`|Aut| = 1` is proved** (T3, Theorem 3.1), for every poset with no interior fair pair — not
   just tight ones. The proof runs on three lemmas: moved elements of an automorphism are
   incomparable; every relative order of an antichain occurs with positive probability; hence the
   cyclic sum over a 3-antichain is strictly between 1 and 2. Automorphism orders 2, even, 3 and
   odd `>= 5` are each killed (§3 of the T3 memo).
2. **`width <= 2` is not proved, and cannot be, from the fair-pair condition alone.**
   `tight` is exactly `delta(P) = 1/3` (the balance constant of the 1/3–2/3 literature). The
   general classification of such posets is **open**; the width-2 case is **Aigner's 1985
   theorem**, and the width-2 case of the 1/3–2/3 conjecture is **Linial 1984**. The memo proves
   that the natural strengthening ("no interior pair ⟹ width 2") would imply the 1/3–2/3
   conjecture, so it is out of reach; the weaker statement T3 actually needs is isolated as
   `(W1)`, together with the sharpest sub-lemma I can state (`(L6?)`).
   **Consequence for the programme: the shop's structure theorem = Aigner (width 2) + an open
   width reduction; the counting law `tight(n) = n!(c(n)-1)` inherits exactly that gap.**
3. **T2 is complete**: `Tight = SEQ(X + B3) - SEQ(X)` with `B3` the *rigid* `T`-poset species
   (`|B3[3]| = 6`, EGF `x^3`). Because `SEQ` of rigid species is rigid, the EGF is the class
   generating function and `tight(n) = n![x^n]Tight(x) = n!(c(n)-1)`. The transfer matrix is the
   companion of `x^3 - x^2 - 1`.
4. **T5 is complete as a count and a structure theorem**: `|E(n)| = d(n) = Fib(n-1)-(c(n)-1)` by
   generating function (and by an independent index identity), and for a layered poset
   `e(P) = |Aut(P)| = prod a_j!`, interior pairs = intra-level pairs at `p = 1/2`. `|Aut| = 8` at
   `n = 8, 9` because every escape there has exactly three 2-levels; at `n = 10, 11` the class
   splits `{8: 6, 16: 1}` and `{8: 10, 16: 5}`.

## Corrections to the dossier (all computed, not asserted)

| dossier says | computed truth | where |
|---|---|---|
| `total = |J(P)|`, `c = |{I: x in I, y not in I}|` | `total = e(P)`, `cnt[x*n+y] = #exts with x before y` (brute-force checked, 4450 posets, 0 mismatches) | T3 §0 |
| "`#ideals = 3^#B3`" | `3^{#B3}` is `e(P)`; `|J(P)| = 2^{#B1} 6^{#B3}` | T2 §5 |
| "Padovan A000931, plastic number 1.324718" | `c(n)` is A000930 (Narayana's cows), growth root of `x^3-x^2-1` = **1.4655712...** (supergolden) | T2 §5 |
| escapes have "exactly one interior fair pair" | each has **three** interior pairs (all `p = 1/2`, one per 2-level); many other posets have three, so the escape family is thinner than "near-tight" | T5 §7 |

## Exhaustive faces (my own)

* **All unlabeled posets** `n = 7, 8, 9` (2,045 / 16,999 / 183,231 classes): tight = block model
  exactly (no drop, no extra), `tight = c(n)-1`, and **all-extreme = tight ∪ {chain}**, every
  member of width `<= 2`. This is the strongest empirical form of the width statement at these
  levels — it covers *all* posets without interior pairs, not just tight ones.
* `n = 4, 5, 6` exhaustive labeled: same dichotomy (`all-extreme = tight + n!`).
* Lemmas machine-checked: full support (3,550 antichains at `n=5`; 1.54M order embeddings acyclic
  at `n=6`), strict cyclic inequality (256,380 antichains at `n=6`), dominant order (120 / 10,800
  non-vacuous cases), `|Aut|>1 ⟹ interior pair` (216 / 1,315 / 10,142 classes at `n = 6,7,8`),
  odd-order `S`-lemma for `k = 5..31`.
* T5: escape class \= the four measured JSON classes at `n = 8, 9` (layer vectors and all six
  per-class numbers), counts to `n = 13`, `|Aut|` histogram `{8: 20, 16: 6}` over `n = 8..11`.

## Reproduce

```
C:/Python313/python.exe exp1_boundary.py        # pair face vs brute force; labeled census n=4,5,6
C:/Python313/python.exe exp3_unlabeled.py 7 exp3-n7.json
C:/Python313/python.exe exp3_unlabeled.py 8 exp3-n8.json
C:/Python313/python.exe exp3_unlabeled.py 9 exp3-n9.json
C:/Python313/python.exe exp4_local.py           # local predicates around boundary pairs
C:/Python313/python.exe exp5_t2t5.py            # T2 + T5 faces  -> exp5-out.txt, exp5-t2t5.json
C:/Python313/python.exe exp6_lemmas.py          # lemma checks
C:/Python313/python.exe exp7_summary.py         # n=9 widths, dominant-order check, ledger
C:/Python313/python.exe exp8_final.py           # level dictionary, JSON match, odd-order S-lemma
```

`desk2_lib.py` is the shared library. Note it widens `ideal_dp.BITS_CACHE` from 256 to 4096
entries: `ideal_face2` fails with `IndexError` for `n >= 9` as shipped (`ideal_lattice` indexes
`BITS_CACHE[downs[j]]`, and `downs[j]` can exceed 255 at `n = 9`). That is a real bug in the shop
rig for `n >= 9`, found while running the `n = 9` census.

## Files

| file | role |
|---|---|
| `desk2-T3-width-rigidity.md` | T3 memo: definition repair, literature status, Lemmas 2.1–2.4, Theorem 3.1 (`|Aut|=1`), Proposition 4.2 (block model), Prop 5.1/5.2 (width status), exhaustive census |
| `desk2-T2-species-transfer-matrix.md` | T2 memo: species, rigidity ⟹ labelled count, generating function, transfer matrix, growth constant |
| `desk2-T5-escape-families.md` | T5 memo: level dictionary, escape class, count theorem, layered structure theorem, `|Aut| = 8` |
| `desk2_lib.py` | profile / width / layered / block-model helpers |
| `exp1..exp8*.py` | the eight experiment scripts (see above) |
| `exp*-out.txt`, `exp3-n*.json`, `exp5-t2t5.json` | captured outputs used in the memos |
