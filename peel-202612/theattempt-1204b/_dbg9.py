import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import g

QMAX=26
bad_lo=[]; bad_hi=[]
for q in range(1,QMAX):
    for r in range(1,QMAX):
        for i in range(1,q+1):
            for j in range(1,r+1):
                a=Fraction(i,q+1); b=Fraction(j,r+1)
                p=g(i,j,q,r)
                if a<b and p<=Fraction(1,3): bad_lo.append((q,r,i,j,p,a,b))
                if a>b and p>=Fraction(2,3): bad_hi.append((q,r,i,j,p,a,b))
print("claim i/(q+1)<j/(r+1) => g>1/3 : violations=%d"%len(bad_lo))
for b in bad_lo[:10]: print("   ",b)
print("claim i/(q+1)>j/(r+1) => g<2/3 : violations=%d"%len(bad_hi))
for b in bad_hi[:10]: print("   ",b)

# also test the stronger 2-sided window: how wide is the band around the diagonal where g in (1/3,2/3)?
# find, for each (q,r), the minimal |a-b| such that g outside
print("\nfor each (q,r): max over pairs with g in (1/3,2/3) of |a-b|, and min |a-b| of a pair with g outside (excluding exact boundary):")
res=[]
for q in range(2,QMAX):
    for r in range(2,QMAX):
        inside=[]; outside=[]
        for i in range(1,q+1):
            for j in range(1,r+1):
                p=g(i,j,q,r); a=Fraction(i,q+1); b=Fraction(j,r+1)
                if Fraction(1,3)<p<Fraction(2,3): inside.append(abs(a-b))
                else: outside.append(abs(a-b))
        if inside:
            res.append((min(inside),q,r))
res.sort()
print("  smallest |a-b| among interior pairs (i.e. worst case):",[(str(x[0]),x[1],x[2]) for x in res[:6]])
