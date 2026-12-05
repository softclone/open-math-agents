# C-interop upgrade path — census canonical hot core (shop host)

Status: **DESIGNED + BUILT + VERIFIED** on this host. `canon.dll` compiles with the
MSVC BuildTools already installed; ctypes wrapper verified equal to the reference
on 110,000 n=9 + 100 n=12 real children (0 mismatches).

## Host toolchain (probed, grounded)
- Rig interpreter: `C:/Python313/python.exe` (3.13.5), **numpy 2.4.5 present**,
  `ctypes` OK (64-bit).
- No gcc/clang/cl on PATH, **but MSVC BuildTools is installed**:
  - `cl.exe`: `C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\VC\Tools\MSVC\14.51.36231\bin\Hostx64\x64\cl.exe`
  - `vcvars64.bat`: `...\18\BuildTools\VC\Auxiliary\Build\vcvars64.bat`
- So the C path needs **no new install** — just call vcvars64 then cl.

## Build (one step, `c_interop/build_c.bat`)
```
call "C:\Program Files (x86)\Microsoft Visual Studio\18\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
cd /d C:\Users\user\shop4\data\theattempt-1204\c_interop
cl /nologo /O2 /LD /Fe:canon.dll canon.c
```
Verified BUILD_EXIT=0 -> canon.dll (~107 KB). Portable C99: no `__builtin_ctz`
(MSVC lacks it) — uses a `ctz16` helper; no GCC extensions.

## C API (`canon.c`)
```
void canon_c(const uint16_t* down, int n, uint16_t* out);          /* one poset  */
void canon_batch(const uint16_t* downs, int n, int count, uint16_t* outs); /* row-major chunk */
```
- n <= 12, masks fit `uint16_t`. Same min-code as `peel_memo.canonical` /
  `opt_core.canonical_opt`: ordered relabeled down-mask tuple, new labels laid out
  block-by-block in sorted (|down|,|up|) order.
- Algorithm = true-twin pruning + incremental branch-and-bound (the hybrid), in C.
- **Pitfall fixed:** the leaf min-compare must be NUMERIC lexicographic (`less16`),
  NOT `memcmp` — little-endian byte order mis-ranks masks >= 256 (caused 1/100
  n=12 mismatch before the fix; 0 after).

## Python integration (`c_interop/c_interop.py`)
```
import c_interop as C
C.canonical_c(down, n)          # -> tuple, single
C.canonical_batch(downs, n)     # -> [tuple], whole chunk (numpy uint16 matrix)
```
`canonical_batch` packs children into a contiguous `numpy.uint16` (count, n) array
and makes ONE ctypes call per chunk — amortizes the ~1-2 us/call ctypes overhead
that would otherwise dominate at C speed. This is how the gen12 worker should call
it: collect a chunk's raw children, batch-canonicalize, then dedup.

### Drop-in for the gen12 worker hot loop
Current: `for child in expand_children(parent): key = canonical(child); ...`
Upgrade: `keys = C.canonical_batch(list(expand2(parent, k)), k+1)` then dedup.
Keep `expand2` (Python, x1.5) or port expand to C later; canonical is the dominant
cost and the batch C call removes it.

## Measured gains (`c_verify_results.json`)
| regime | ref | C | C vs ref | C vs Python opt |
|---|---|---|---|---|
| n=9 (110k children) | 25.48 us | 1.76 us | **x14.5** | x8.9 |
| n=12 mid (100) | 5200 us | 4.90 us | **x1061** | x34.5 |

## Projection with C canonical
Pure-Python opt total wall ~27.4 h at 6 workers (x6.5 vs ref 178 h). The canonical
portion is ~11.8 ms of the 12.66 ms opt CPU/parent. C canonical is x8.9-34.5 faster
than Python opt -> canonical portion drops to ~0.3-1.3 ms/parent; with expand
(~0.9 ms) + set/tight overhead, projected opt+C wall ~**8-12 h** at 6 workers
(**~x15-22 vs the live reference**). The hard large-block chunks collapse hardest.

## Fallback / deployable floor
If a build is ever unavailable, `opt_core.canonical_opt` (pure Python stdlib) is the
verified floor: x6.5 total wall, x4672 on the hard children, no compiler needed.
The C path is a strict upgrade with identical output (verified).

## Reproduce
```
cmd.exe /c C:\Users\user\shop4\data\theattempt-1204\c_interop\build_c.bat
C:/Python313/python.exe C:/Users/user/shop4/data/theattempt-1204/c_verify.py
```
