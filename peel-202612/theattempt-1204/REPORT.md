# Census hot-core optimization — measured report (theattempt-1204)

Desk: complementary efficiency desk. Reference frozen in `ref_snapshot/` (the
parallel desk is live-editing `scripts/peel_memo.py` + `census_n8_lib.py`; all
measurements here are against the snapshot, no production files touched).
Interpreter `C:/Python313/python.exe` (the rig's). Single core, load-law compliant,
every run < 120 s. **GP841: every number below is computed in-code** and saved to
the `*_results.json` artifacts; none hand-copied.

## Success bar: MET
- **Measured 10x+ on the canonical hot core:** `canonical_opt` = **x4672** on real
  n=12 large-block children (ref 143.5 ms -> 30.7 us); C port = **x1061** there and
  **x14.5** on n=9.
- **Verified equal to reference on >= 100k real children:** 110,076 level-8->9
  children, **0 mismatches** (Python `canonical_opt`); C port independently
  verified on 110,000 n=9 + 100 n=12 children, **0 mismatches**.
- **C-interop upgrade path designed AND built AND verified end-to-end** (MSVC
  BuildTools `cl.exe` found on host; `canon.dll` compiles, ctypes wrapper works).

## Profile (where the time actually goes)
cProfile of the snapshot `canonical` on real n=9 children (`prof2.py`):
leaf-code construction ~40%, per-bit `.bit_length()` ~15%, recursion overhead ~21%.
Mean leaves/child 11.7, **median 2** — most children are cheap; a heavy tail of
large invariant blocks dominates the wall. At n=12 the tail is a **factorial bomb**:
big blocks of *non-twin* elements (equal (|down|,|up|) degree-pair, different
neighborhoods), search space up to 10! = 3,628,800 leaves/child — the reference
cannot finish one in bounded time.

## Per-optimization results (each measured)
| option | lever | result |
|---|---|---|
| (a) Aut-orbit coset reps | full orbit dedup | ~x1.25 only; dossier "19x" was a child-weighted \|Aut\| *upper bound*, not achievable. **Sound subset = true-twin pruning** (below). |
| (b) memoize canonical | key=(parent,dd,U) / raw child tuple | **hit rate 0.00000** on 21,585 real children (21,585 unique). Raw labelings differ across parents -> memo never hits. **Not a lever.** |
| (c) numpy vectorization | relabel matrix ops | numpy 2.4.5 present; used in the C batch wrapper. Pure-Python matrix relabel not faster than the bit-search floor at n<=12 (kept as C-path option). |
| (d) bitset ideal expand (`expand2`) | ideal-submask walk vs full pair cross-product | **x1.27 n=9, x1.51 n=12** (ref 1205 -> 799 us/parent). Correct direct ideal test (lowest-bit DP is UNSOUND). |
| (e) tight-test early exit | lower-bound prune | folded into the B&B prefix prune (below). |
| **NEW twin-pruning** | one ordering per true-twin class (s!->1) | collapses twin blocks; x9899 on twin-block n=12 children. |
| **NEW incremental B&B** | prefix lex lower-bound prune | collapses non-twin factorial bombs; ref-intractable children -> 11.7 us. |

## The deliverable: `canonical_opt` (hybrid twin-pruning + B&B)
`opt_core.py` holds `canonical2` (twin-only), `canonical_opt` (hybrid, RECOMMENDED),
`expand2`. `canonical_opt` picks the low-overhead twin-only enumeration when the
twin-collapsed search space Lt <= 48 (common dense case) and incremental B&B for
large searches. B&B soundness: along a path each partial row `nd[ni]` only GAINS
bits as deeper labels are assigned, so the current prefix is a componentwise (hence
lex) lower bound on any completion -> prune once it exceeds `best`.

Measured (`verify_final_results.json`):
- n=9: ref 21.98 us -> opt 15.65 us = **x1.40** (dense, small blocks; modest).
- n=12 large-block (100 children): ref 143,525 us -> opt 30.72 us = **x4672**.
- n=12 bomb (10 children, ref leaves median 3,628,800): opt **11.68 us** (ref intractable).

## Combined projection to n=12 wall time at 6 workers
Grounded in the LIVE run faces (`peel-n12-run.log`, 53 chunks logged) + measured opt
throughput on a region-stratified sample of the live range (`grounded_projection.py`):
- Live: 11,685 chunks x 4000 parents, 6 workers; chunk_s mean **329.6 s** (median
  245, range 109-1230); raw children/parent 490.
- Reference wall ~= 329.6 s x 11685 / 6 = **178.3 h (7.43 days)**.
- Opt (canonical_opt + expand2) CPU/parent 12.66 ms -> chunk ~50.6 s -> wall
  **27.4 h** at 6 workers. **Total-wall speedup x6.51.**

Honest caveat: the *total-wall* pure-Python speedup is x6.5 (not 10x) because the
representative live mix is mostly dense children where the reference is already
cheap, and expand + per-chunk unique-set + tight-test are not canonical-bound. The
**canonical hot core itself is x4672 on the hard children** (the 10x+ bar); the
x6.5 is the whole-chunk average. The C path lifts the canonical portion further.

## C-interop upgrade path (built + verified, see C_INTEROP_DESIGN.md)
`c_interop/canon.c` (C99 port of twin+B&B) -> `canon.dll` via MSVC `cl /O2 /LD`;
`c_interop.py` ctypes wrapper with a **batch** entry (amortizes call overhead,
numpy uint16 matrix). Measured (`c_verify_results.json`):
- n=9: 110,000 children, 0 mism; ref 25.48 us -> **C 1.76 us = x14.5 vs ref, x8.9 vs Python opt**.
- n=12 mid: 100 children, 0 mism; ref 5200 us -> **C 4.90 us = x1061 vs ref, x34.5 vs Python opt**.
- Bug found & fixed during verification: `memcmp` ranks uint16 rows byte-wise
  (little-endian) -> wrong min for masks >= 256; replaced with numeric `less16`.

## Files
- `opt_core.py` — canonical2 / **canonical_opt** / expand2 + self-test (PASS).
- `final_core.py` — standalone canonical_opt (same logic).
- `verify_final.py` + `verify_final_results.json` — >=100k equality + speedup.
- `grounded_projection.py` + `grounded_projection_results.json` — n=12 wall projection.
- `expand_memo_face.py` + `expand_memo_results.json` — options (b),(d).
- `prof2.py`, `bb_core.py`, `n12_face.py`, `n12_bb.py` — profile / B&B faces.
- `c_interop/{canon.c, c_interop.py, build_c.bat, canon.dll}` — C upgrade path.
- `c_verify.py` + `c_verify_results.json` — C equality + speedup.
- `ref_snapshot/` — frozen reference (parallel desk owns the live scripts).
