#!/usr/bin/env python3
"""prof2.py — locate the TRUE hot spot in the snapshotted canonical on real n=9
children, and quantify the leaf-count reduction available from twin-pruning / B&B.
GP841, single core, <90s."""
import sys, pickle, time, random, math, cProfile, pstats, io, statistics
from collections import Counter
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204/ref_snapshot")
sys.path.insert(0, "C:/Users/user/shop4/data/theattempt-1204")
import census_n8_lib as L, peel_memo as PM, opt_core as O
DATA = Path("C:/Users/user/shop4/data")
reps = list(pickle.load(open(DATA/"peel-n10-level8.pkl","rb")).values())
rng = random.Random(7)
idx = rng.sample(range(len(reps)), 250)
children = []
for i in idx:
    children.extend(L.expand_children(reps[i], 8))
rng.shuffle(children)
children = children[:20000]

def leaves_ref(down, n):
    up = O._up_masks(down, n)
    dinv = [(O.POPC[down[i]], O.POPC[up[i]]) for i in range(n)]
    freq = Counter(dinv)
    return math.prod(math.factorial(v) for v in freq.values())

def leaves_twin(down, n):
    up = O._up_masks(down, n)
    key = [((O.POPC[down[i]], O.POPC[up[i]]), down[i], up[i]) for i in range(n)]
    freq = Counter(key)
    return math.prod(math.factorial(v) for v in freq.values())

lr = [leaves_ref(c, 9) for c in children]
lt = [leaves_twin(c, 9) for c in children]
print(f"[n=9 leaves] ref median={statistics.median(lr)} mean={statistics.mean(lr):.1f} "
      f"max={max(lr)} frac_L1={sum(x==1 for x in lr)/len(lr):.3f}")
print(f"[n=9 leaves] twin median={statistics.median(lt)} mean={statistics.mean(lt):.2f} "
      f"max={max(lt)} frac_L1={sum(x==1 for x in lt)/len(lt):.3f}")
print(f"[n=9 leaves] mean reduction ref/twin = {statistics.mean(lr)/statistics.mean(lt):.2f}x; "
      f"median ratio = {statistics.median([a/b for a,b in zip(lr,lt)]):.2f}x")

# setup-only cost (no search): up_masks + dinv + blocks
def setup(down, n):
    up = O._up_masks(down, n)
    dinv = [(O.POPC[down[i]], O.POPC[up[i]]) for i in range(n)]
    classes = sorted(set(dinv))
    blocks = [[i for i in range(n) if dinv[i]==cl] for cl in classes]
    return blocks
sub = children[:5000]
t0=time.perf_counter()
for c in sub: setup(c,9)
t_setup=(time.perf_counter()-t0)/len(sub)*1e6
t0=time.perf_counter()
for c in sub: PM.canonical(c,9)
t_ref=(time.perf_counter()-t0)/len(sub)*1e6
t0=time.perf_counter()
for c in sub: O.canonical2(c,9)
t_opt=(time.perf_counter()-t0)/len(sub)*1e6
print(f"[cost us/call] setup-only={t_setup:.2f} ref_full={t_ref:.2f} opt_full={t_opt:.2f}")
print(f"  -> ref search+leaf cost = {t_ref-t_setup:.2f}us; setup fraction of ref = {t_setup/t_ref:.2f}")

pr = cProfile.Profile()
pr.enable()
for c in children[:4000]: PM.canonical(c,9)
pr.disable()
s = io.StringIO()
pstats.Stats(pr, stream=s).sort_stats("tottime").print_stats(12)
print("[cProfile ref canonical]\n"+s.getvalue())
