#!/usr/bin/env python3
"""Structure theorem: tight posets = ordinal sums of B1 (singleton) and
B3 = chain_2 ⊔ chain_1 (the n=3 seed), with >=1 B3.
Count t(n) = c(n)-1, c(n)=#compositions of n into {1,3}, c(n)=c(n-1)+c(n-3).
Verify: (i) every block-model poset is tight (ideal_dp), (ii) |Aut|=1,
(iii) labeled count n!*(c(n)-1) == census tight(n) for n=3..9.
Since block-model labelings ⊆ tight labelings and cardinalities match,
block-model == tight EXACTLY. GP841: all numbers printed in-code."""
import json, sys, math, time
from pathlib import Path
sys.path.insert(0, "C:/Users/user/shop4/scripts")
import ideal_dp as D
import census_n56 as C
from peel_explore import bits, up_masks, aut_count, canonical, width_of

DATA = Path("C:/Users/user/shop4/data")

# B3 seed = T3.0: down=[4,0,0] meaning 2<0, element 1 isolated.
B3 = (4, 0, 0)
B1 = (0,)

def ordinal_sum(P, Q):
    a, b = len(P), len(Q)
    fullP = (1 << a) - 1
    nd = list(P) + [0]*b
    for j in range(b):
        nd[a+j] = (Q[j] << a) | fullP   # shift Q internal bits; every P below every Q
    return tuple(nd)

def block_poset(comp):
    """comp = tuple of block sizes in {1,3}, bottom->top order."""
    P = ()
    for s in comp:
        P = ordinal_sum(P, B1 if s == 1 else B3)
    return P

def compositions_13(n):
    """All compositions of n into parts {1,3}, as tuples (bottom->top)."""
    out = []
    def rec(rem, acc):
        if rem == 0:
            out.append(tuple(acc)); return
        for s in (1, 3):
            if s <= rem:
                acc.append(s); rec(rem-s, acc); acc.pop()
    rec(n, [])
    return out

def is_tight(down, n):
    res, total, fair, boundary, interior, best = D.pair_stats(down, n)
    return (len(fair) > 0 and len(interior) == 0), total, fair, interior

def fib(n):
    a, b = 1, 1
    for _ in range(n-1):
        a, b = b, a+b
    return a  # F_n with F_1=1,F_2=1

def main():
    doc = json.load(open(DATA/"census-n56.json"))
    census_tight = {3: 6}
    for n in (4,5,6,7):
        census_tight[n] = doc["results"][f"n{n}"]["tight_posets_all_fair_pairs_on_boundary"]
    d8 = json.load(open(DATA/"census-n8.json"))
    census_tight[8] = d8["tight_posets"]
    d9 = json.load(open(DATA/"census-n9w2.json"))
    census_tight[9] = d9["tight_posets"]

    # c(n) recurrence
    c = {0:1, 1:1, 2:1}
    for n in range(3, 13):
        c[n] = c[n-1] + c[n-3]

    print("n | c(n) | t(n)=c(n)-1 | F_{n-1} | dev | census_tight | n!*t(n) | match")
    results = {}
    for n in range(3, 10):
        comps = compositions_13(n)
        tight_comps = [cp for cp in comps if 3 in cp]   # >=1 B3
        t_n = len(tight_comps)
        assert t_n == c[n]-1, (n, t_n, c[n]-1)
        # build each unlabeled class, verify tight + Aut=1
        all_tight = True; all_aut1 = True; widths=set(); exts=set()
        reps = []
        for cp in tight_comps:
            P = block_poset(cp)
            ok, total, fair, interior = is_tight(P, n)
            a = aut_count(P, n)
            w = width_of(P, n)
            widths.add(w); exts.add(total)
            if not ok: all_tight = False
            if a != 1: all_aut1 = False
            reps.append((cp, P, total, a, ok))
        labeled = math.factorial(n) * t_n
        match = (labeled == census_tight[n])
        dev = fib(n-1) - t_n
        print(f"{n} | {c[n]} | {t_n} | {fib(n-1)} | {dev} | {census_tight[n]} | "
              f"{labeled} | {match}  all_tight={all_tight} all_aut1={all_aut1} "
              f"widths={sorted(widths)} linExt={sorted(exts)}")
        assert all_tight and all_aut1 and match, (n, all_tight, all_aut1, match)
        results[n] = {"t_n": t_n, "c_n": c[n], "fib": fib(n-1), "dev": dev,
                      "census_tight": census_tight[n], "reps": reps}
    print("\nSTRUCTURE THEOREM VERIFIED n=3..9: block-model labelings == tight labelings")
    print("(subset by per-poset tightness; equal cardinality to census => equality)")

    # recurrence t(n)=t(n-1)+t(n-3)+1 check
    print("\nrecurrence t(n)=t(n-1)+t(n-3)+1:")
    t = {n: results[n]["t_n"] for n in range(3,10)}
    t[0]=t[1]=t[2]=0
    for n in range(6,10):
        print(f"  t({n})={t[n]}  t({n-1})+t({n-3})+1={t[n-1]+t[n-3]+1}  "
              f"ok={t[n]==t[n-1]+t[n-3]+1}")

    # escape arithmetic: f(n)=F_{n-1}=f(n-1)+f(n-2); e(n)=f(n-2)-t(n-3)-1; d(n)=sum e
    print("\nescape arithmetic (Fibonacci 2-branch excess):")
    d=0
    for n in range(8,13):
        e = fib(n-3) - (t.get(n-3, c.get(n-3,1)-1)) - 1
        # t(n-3) for n-3<3 is 0
        tn3 = t.get(n-3, 0)
        e = fib(n-3) - tn3 - 1
        d += e
        print(f"  n={n}: e(n)=F_{{n-3}}-t(n-3)-1={fib(n-3)}-{tn3}-1={e}  "
              f"cumulative d(n)={d}  actual dev={fib(n-1)-(c[n]-1)}")
    # save reps for n=8,9 for the escape/derivation doc
    out = {n: [{"comp": list(cp), "down": list(P), "linExt": tot, "aut": a}
               for cp,P,tot,a,ok in results[n]["reps"]] for n in (8,9)}
    json.dump(out, open(DATA/"peel-block-reps.json","w"), indent=1)
    print(f"\nsaved block reps n=8,9 -> data/peel-block-reps.json")

if __name__ == "__main__":
    main()