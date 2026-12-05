import sys
from fractions import Fraction
from math import comb
sys.path.insert(0,".")
from gapx_lib import g, g_num

print("exact 1/2 pairs g(i,j;q,r)=1/2:")
for q in range(1,10):
    row=[]
    for r in range(1,10):
        half=[(i,j) for i in range(1,q+1) for j in range(1,r+1) if g(i,j,q,r)==Fraction(1,2)]
        row.append("%d:%-2d"%(r,len(half)))
    print("  q=%d  "%q+" ".join(row))

print("\ndetail q=5,r=3 matrix:")
for i in range(1,6):
    print("  ", " ".join("%-8s"%str(g(i,j,5,3)) for j in range(1,4)))
print("\ndetail q=8,r=5 (i/(q+1) vs j/(r+1)):")
print("      "+"".join("%-22s"%("j=%d/%d"%(j,j+1/1)) for j in range(1,6)))
for i in range(1,9):
    print("i=%d/%d  "%(i,9)+"".join("%-22s"%str(g(i,j,8,5)) for j in range(1,6)))

# how far from 1/2 for "matched" pairs? scan
worst=[]
for q in range(1,26):
    for r in range(1,26):
        for i in range(1,q+1):
            for j in range(1,r+1):
                a=i/(q+1); b=j/(r+1)
                if 0.35<=a<=0.65 and 0.35<=b<=0.65 and abs(a-b)<=0.08:
                    p=g(i,j,q,r); dev=abs(p-Fraction(1,2))
                    worst.append((dev,q,r,i,j,p,a,b))
worst.sort(reverse=True)
print("\nlargest deviations from 1/2 among 'matched' pairs (|a-b|<=0.08, a,b in [.35,.65]):")
for w in worst[:8]:
    print("   dev=%-10s q=%d r=%d i=%d j=%d p=%s a=%.3f b=%.3f"%(w[0],w[1],w[2],w[3],w[4],w[5],w[6],w[7]))
