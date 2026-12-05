import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, describe, fmt_comp, comps_13

NMAX=15
rows=[]
for total in range(2,NMAX+1):
    for q in range(1,total):
        r=total-q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                if set((q,r))=={1,2}: continue
                M,_,_=cross_probs(cQ,cR)
                best=None
                for x in range(q):
                    for y in range(r):
                        p=M[x][y]
                        if Fraction(1,3)<p<Fraction(2,3):
                            m=min(p-Fraction(1,3),Fraction(2,3)-p)
                            if best is None or m>best[0]: best=(m,x,y,p)
                rows.append((best[0],total,cQ,cR,best))
rows.sort()
print("configs where the BEST interior witness is weakest:")
for m,total,cQ,cR,b in rows[:20]:
    print("  best-margin=%-12s total=%2d %-22s | %-22s  witness %s vs %s = %s"%(
        m,total,fmt_comp(cQ),fmt_comp(cR),describe(cQ,b[1]),describe(cR,b[2]),b[3]))
print()
print("overall: min best-margin =",rows[0][0], " count configs:",len(rows))
# distribution
import collections
buckets=collections.Counter()
for m,*_ in rows:
    if m>=Fraction(1,6): buckets["1/6+"]+=1
    elif m>=Fraction(1,10): buckets["1/10..1/6"]+=1
    elif m>=Fraction(1,20): buckets["1/20..1/10"]+=1
    elif m>=Fraction(1,50): buckets["1/50..1/20"]+=1
    else: buckets["<1/50"]+=1
print("best-margin distribution:",dict(buckets))
