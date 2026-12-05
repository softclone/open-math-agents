import sys, math
from fractions import Fraction
from math import comb, lgamma
sys.path.insert(0,".")

def atom(i,t,q,r):
    return Fraction(comb(i-1+t,t)*comb(q-i+r-t,q-i), comb(q+r,q))

def maxatom(i,q,r):
    jm=max(0,min(r,round((i-1)*r/(q+1))))
    return max(atom(i,t,q,r) for t in range(max(0,jm-4),min(r,jm+4)+1))

def binom_max(r,p):
    p=Fraction(p)
    return max(Fraction(comb(r,t))*p**t*(1-p)**(r-t) for t in range(r+1))

print("monotonicity in q of the mode atom (i = round(p(q+1))), r>=6")
for r in (6,7,8,10,12):
    for p in (Fraction(1,3), Fraction(2,5), Fraction(1,2), Fraction(3,5), Fraction(2,3)):
        vals=[]
        for q in (5,8,12,20,40,80,160,320):
            i=max(1,min(q,round(p*(q+1))))
            vals.append(float(maxatom(i,q,r)))
        mono=all(vals[k]<=vals[k+1]+1e-12 for k in range(len(vals)-1))
        print("  r=%2d p=%s  q=5..320: %s   monotone=%s  binomial=%s"%(r,p," ".join("%.4f"%v for v in vals),mono,binom_max(r,p)))
