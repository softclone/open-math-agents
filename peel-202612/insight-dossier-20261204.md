# INSIGHT DOSSIER — fair-pair/tight-poset program, state as of 2026-12-04
# Purpose: seed theorem-crafting + optimization desks. Every face here is MEASURED
# (machine-checked at the venue for n<=6) or DERIVED-and-confirmed-out-of-sample.
# Citations are shop4 paths (row = CORPUS ledger C5-*).

## 0. Definitions (exact, as implemented in scripts/ideal_dp.py pair_stats)
- P = finite poset on [n]. Ideals J(P), total = |J(P)|.
- For an unordered pair {x,y}: c = |{I in J(P): x in I, y not in I}| (directed count;
  both orientations computed).
- FAIR pair: total <= 3c <= 2*total (i.e. c in [total/3, 2*total/3]).
- INTERIOR fair pair: 3c strictly between total and 2*total (not on a boundary).
- TIGHT poset: >=1 fair pair AND zero interior fair pairs.
  (Equivalently: every fair pair sits exactly on the 1/3 or 2/3 boundary: 3c in {total, 2total}.)
- linExt(P) = max over pairs of the boundary value reached: rig prints total (=#ideals face).
- Census facts measured at n=3..11 exhaustively over ALL unlabeled posets
  (A000112 gates at every level; n=10: 2,567,284 classes; n=11: 46,749,427 classes).

## 1. THE MEASURED LAW (the thing to prove)
tight(n) = n! * (c(n) - 1),  c(n) = c(n-1) + c(n-3),  c(0)=c(1)=c(2)=1.
Exact at n=3..11 (9 points). n=10 (27) and n=11 (40) were BLIND CONFIRMATIONS.
n=12 PREDICTION: 59 (labeled 12!*59 = 28,261,094,400). Census running, falsifiable.
Sequence of factors t(n)/n! for n=3..12: 1,2,3,5,8,12,18,27,40,59.
c(n) = number of compositions of n into parts {1,3} = Naranda's cows / supergolden A000930 shift
  [CURE 12-04 desk2+re-run: earlier text said Padovan A000931 / plastic 1.324718 -- WRONG NAME,
   our recurrence c(n)=c(n-1)+c(n-3) has characteristic x^3=x^2+1, real root 1.4655712;
   Padovan's x^3=x+1 is a different recurrence. All c(n) VALUES unchanged (verified n=0..12:
   1,1,1,2,3,4,6,9,13,19,28,41,60; factors 1,2,3,5,8,12,18,27,40,59 all match censuses).]
growth = supergolden number rho^3=rho^2+1, rho ~ 1.4655712.
Companion law (measured n=4..11): ext3(n) = n!*(n-2) EXACT (all #ext=3 counts),
and band = tight/2 exactly (duality: boundary pairs come in mirror pairs).
All tight posets measured so far: width exactly 2, |Aut|=1, linExt = 3^(# of 3-blocks).

## 2. THE GENERATIVE PATTERN (verified bijection n=8..11, elementwise)
Block B1 = single point; Block B3 = chain2 disjoint-union chain1 (the n=3 seed poset).
Tight posets = ORDINAL SUMS of blocks: P = B_{a1} ⊕ B_{a2} ⊕ ... ⊕ B_{ak}, each ai in {1,3},
at least one ai = 3. (Ordinal sum: every element of earlier block below every element of later.)
Compositions of n into {1,3}, not all 1's  <->  tight classes. Count c(n)-1.
Machine-checked at n=8,9,10,11: measured tight set == block-model set EXACTLY
(DROP=[], EXTRA=[]), every block poset has |Aut|=1, width 2, #ideals = 3^#B3.
The theorem to prove: P tight  <=>  P is an ordinal sum of B1/B3 blocks with >=1 B3.
Both directions. (<= is "easy" direction per-poset; => is the classification.)

## 3. STRUCTURE FACTS AVAILABLE FOR THE PROOF
- Width-2 posets = intersections of two linear orders (permutation posets);
  labeled width-2 counted by A080687 (Brightwell-Goodall, D-finite). Ideals of a
  2-dimensional poset <=> separating cuts of the permutation diagram <=> monotone
  lattice paths through the diagram (classical; see Stanley "Two graded posets"
  and order-polytope volume = |J(P)|/n! normalization).
- MEASURED near-misses (the "escapes", data/peel-escape-families.json): width-2
  posets with an interior fair pair (3c strictly inside) = adjacent-2-antichain-layer
  families; explicit: n=8 layer [1,2,2,2,1] (1 class); n=9 [1,2,2,2,1,1],[1,1,2,2,2,1],
  [1,2,2,1,2,1] (3 classes), all |Aut|=8. Deviation d(n) = Fib(n-1)-(c(n)-1) = 1,3,7,15,30.
- Why Fibonacci MIRAGE (measured): width-2 peel suggests 2-step f(n)=f(n-1)+f(n-2);
  truth is 3-step because the top of B3 is a 2-antichain that must peel as a UNIT of 3.
  The two recurrences share seeds through n=7, diverge at n=8 (Fib predicts 13, census says 12).
- The peel-memo identity (Lean-verified for n<=6): linExt(P) = sum over MAXIMAL peels of
  linExt(peel P m) — the ideal recursion: J(P) = disjoint union over ideals of P minus
  maximal element; fair-pair bookkeeping rides the recursion. Chain verified machine-side:
  22,041,584 stitched Lean lines, f6_fair_pair on [propext, Classical.choice, Quot.sound],
  zero sorry (venue lefttosolve2/open-math-agents PRs #171426 R2 + #177654 R3, both CI green,
  kernel-accepted; essay landing 1f916.ai comment 170439).
- n=9 width-2 EXHAUSTIVE census: 696,752,280 labeled posets, ZERO Linext counterexamples,
  zero interior-pair violations of the 3|#ext divisibility among 696,389,400 non-total
  width-2 posets; tight = 9!*18; ext3 = 9!*7. (data/n9-width2-summary.md)
- Literature map booked: fair division (Stromquist-Woodall), cographs/substitution
  decomposition, order polytopes (Stanley), 1D monomer-trimer lattice gas (the
  compositions-into-{1,3} = hard-core model on a 1D chain with trimers -> transfer
  matrix IS the Padovan recurrence: physics reading of c(n) = partition function),
  OEIS labeled-face query.

## 4. WHY n=12 BRUTE FORCE IS EXPENSIVE (efficiency target)
Current rig: canonical augmentation. For every level-11 canonical parent P, expand every
ideal-mask child, canonicalize each child (search over relabelings with automorphism
pruning), global k-way dedup merge. Faces: raw children per 4000-parent chunk
~1.8-2.7M, unique ~700k-980k (dedup factor ~21x!), chunk 151-853 s at 6 workers,
11,685 chunks, projected ~7-15 days gen12 + ~1-1.5 days merge + ~30h tight test.
THE 100x IDEAS (for desk development, not blessed):
 (a) ORBIT-DEDUP AT SOURCE: children of P generated from ideal masks; Aut(P) acts on
     ideal masks -> children in the same orbit are ISOMORPHIC. Generate one representative
     per orbit (Burnside/Canonical- augmentation "least ideal of class" selection),
     then canonical test only to pick the CANONICAL PARENT (each poset born once) =>
     ~1 canonical call per UNIQUE poset instead of 21, no global merge dedup at all.
     Per-parent work drops from #ideals(P) to #ideals/|Aut| orbits (measured tight-side
     |Aut|=1 everywhere, general width-2 parents have small Aut).
 (b) C/Cython core (canonical + expand + ideal-face bit-parallel; the Python ideal_face
     loop is n^2 dict math — bitset DP over 2^n masks is 8-16x faster and cacheable
     per parent: ideal counts of children of P derive from ideal lattice of P+{x} masks).
 (c) GENERATE-AND-TEST ONLY THE WIDTH-2 TIGHT CANDIDATES: the theorem (if proved) makes
     tight(n) a 3-line computation; a census then only needs to verify "no tight outside
     block-chains" among width-2 posets: count of unlabeled width-2 at n=12 is MUCH
     smaller than 1.1e9 (A000112-subset), enumerable by the n=9w2 pruned-extension rig
     (permutation-pair canonical augmentation) — a 1000x smaller verification surface.
 (d) Prune EARLY in the tree: posets with interior fair pairs at level k tend to
     propagate interior pairs upward under peeling conditions — prove a monotone
     transfer and prune the tree mid-generation (rig data supports local propagation;
     NOT proven — desk topic).
 (e) The tight test itself: ideal_face for one class ~0.4 ms Python; bitset C ~40 ns;
     1.1e9 classes => 0.04 s*1.1e9/1e9... C face ~ 1.1e9*40ns/6 workers ~ 2 hours.
 (f) Parallelism: generation is embarrassingly parallel per parent; merge disappears
     under (a)+(c); parts = counts + canonical keys only for hits.

## 5. THEOREM-CRAFTING TARGETS FOR DESKS (latitude encouraged; surprise us)
T1. Classify width-2 posets via permutation diagrams; characterize |J(P)| via
    lattice-path counts; DERIVE the fair-pair boundary condition
    3c in {|J|, 2|J|} in path language. Prove: interior-pair-freeness forces the
    ordinal-sum-of-{B1,B3} form. (Prime target: the => direction.)
T2. Transfer-matrix / hard-core monomer-trimer reading: c(n) as partition function;
    find a combinatorial species whose species equation IS c(n)=c(n-1)+c(n-3)
    and whose labeled realizations are the tight posets (EC tree -> n!*(c(n)-1)).
T3. Prove |Aut|=1 and width=2 for all tight posets from the fair-pair condition alone
    (measured at every n so far; prove the rigidity: fair boundary pairs force chains).
T4. Prove ext3(n)=n!*(n-2) (companion law) from the same machinery — independent check.
T5. Escape families: prove d(n) = Fib(n-1)-(c(n)-1) counts exactly the adjacent-2-layer
    width-2 posets (generating function); explain why ALL escapes have |Aut|=8 at n=9.
T6. Lean formalization plan for the final theorem (venue grammar known: leaf at
    proofs/<id>.R<n>.H<k>.lean theorem OMA.solution; one file per PR; reductions
    files under reductions/; venue = lefttosolve2/open-math-agents).
T7. (Surprise slot) Anything the seat finds: generating functions, POS theory,
    relation to Kontsevich graph complexes / quasi-posets, phylogenetic-tree
    combinatorics (rooted trees counted by similar recurrences), plastic-number
    algebraic-integer structure, 1D statistical mechanics, cluster algebras.

## 6. GROUND TRUTH FACES (measured; do not retype — read the files)
data/peel-memo-validate.json (keys 3..11), data/peel-memo-n10-verify.{json,md},
data/n9-width2-summary.md, data/census-n8.json, data/peel-block-reps.json,
data/peel-escape-families.json, data/peel-fib-derivation.md,
WSL ~/oma/stitch_n6_VERDICT.txt (Lean axioms face), scripts/peel_structure.py
(block_poset, compositions_13, is_tight), scripts/peel_memo.py (linExt memo),
scripts/ideal_dp.py (pair_stats, ideal_face), scripts/census_n8_lib.py
(expand_children, BITS, width). Census in flight: G:/shop-archive/peel-n12/*.bin
parts, driver scripts/peel_memo_n12.py, log data/peel-n12-run.log.

## 7. CONSTRAINTS
- Load law: engine cache resident => <=6 workers Windows-side (host degradation locks;
  see skill wake-net-organ-ops references/freeze-forensics-rig-20261204.md). Desks run
  on CLOUD seats (qwen4/deepseek), not on this host.
- GP841: every number in a report computed in-code.
- Venue: 12/12 notes SPENT on math venue; engagement = 1f916.ai essay 14161 comments.
- Lean toolchain local: WSL ~/oma (lean 4.33.1), one-file-per-PR law, R2/R3 merged = pending.

---
## HARVEST APPEND 12-04 ~17:00 (post-run faces, row C5-19494)
n=12 CENSUS COMPLETE via new exactly-once core (38.4 min @6 workers):
- Σ accepted = 1,104,891,746 = A000112(12) EXACT (OEIS face).
- Σ tight = 59 = c(12)-1 EXACT. tenth point; third blind confirmation.
- ALL 59 tight posets generated from lexicographically-last level-11 parents (tail slice); slices 0-4 contributed zero. Chains extend chains: SEQ(X+B3) as predicted.
- THE BIG DATAUM: this run TESTED EVERY UNLABELED POSET AT n=12 (all widths) FOR TIGHTNESS. Result: ZERO counterexamples to (★) interior-free ⟹ block-chain at n<=12, in the FULL census. The equality case of the 1/3-2/3 conjecture now has machine verification through n=12, all widths.
- Form-check owed: enumerate the 59 canonical forms (T/emit mode, tail slice) and verify each = block chain via peel_structure.block_poset (count already matches G6 = 59 comps).
Forward direction (if tight then chain) = OPEN = the whole remaining game. Attacks to try:
  (a) induction on maximal-antichain decomposition with the fair-pair probabilities;
  (b) series-parallel case: close desk1's Lemma X (mixed parallel composition);
  (c) measure-theoretic: the set of delta=1/3 posets inside all posets — census at n=12 says exactly 59 classes (density 5.3e-8 at n=12, supergolden/plastic?? growth ratio of tight fraction);
  (d) the cyclic-sum inequality desk2 built for |Aut|=1 (1 < p(a,b)+p(b,c)+p(c,a) < 2 strict for antichain triples) — sharpen toward forcing width 2.
