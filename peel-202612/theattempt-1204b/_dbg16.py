import sys
from fractions import Fraction
from math import comb
sys.path.insert(0,".")

def atom(k,j,q,r):
    if j<0 or j>r: return Fraction(0)
    return Fraction(comb(k-1+j,j)*comb(q-k+r-j, q-k), comb(q+r,q))

# best middle-third rank k for Q (k/(q+1) in (1/3,2/3)), and its worst atom over j
worst=[]
for q in range(1,61):
    for r in range(1,61):
        cand=[k for k in range(1,q+1) if Fraction(1,3)<Fraction(k,q+1)<Fraction(2,3)]
        if not cand: continue
        best=min(max(atom(k,j,q,r) for j in range(r+1)) for k in cand)
        worst.append((best,q,r))
worst.sort(reverse=True)
print("worst (largest) 'middle-third atom max' over q,r<=60:")
for w in worst[:20]: print("   %-12s q=%2d r=%2d"%(w[0],w[1],w[2]))
print()
# for each r, the max over q of that quantity
import collections
byr=collections.defaultdict(Fraction)
for val,q,r in worst:
    if val>byr[r]: byr[r]=val
print("max over q of middle-third atom (as function of r):")
for r in range(1,31):
    print("   r=%2d  %s"%(r,byr[r]))
