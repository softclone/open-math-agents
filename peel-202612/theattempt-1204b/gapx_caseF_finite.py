"""gapx_caseF_finite.py -- CASE F for r <= 17: chain2 (x) R, all block chains R."""
import sys, json, os
from fractions import Fraction
sys.path.insert(0, ".")
from gapx_lib import cross_probs, comps_13, bc_size
OUT = os.path.dirname(os.path.abspath(__file__))
cQ = (1,1)
bad=[]; tot=0; by_r={}
for r in range(1, 18):
    cnt=0; badr=0
    for cR in comps_13(r):
        M,_,_=cross_probs(cQ,cR); tot+=1; cnt+=1
        if not any(Fraction(1,3)<M[x][y]<Fraction(2,3) for x in range(2) for y in range(r)):
            bad.append((cR,)); badr+=1
    by_r[r]=(cnt,badr)
    print("  r=%2d  block chains=%3d  interior-free=%d"%(r,cnt,badr))
print("chain2 x R, total pairs=%d  interior-free=%d"%(tot,len(bad)))
for b in bad: print("   ",b)
with open(os.path.join(OUT,"gapx_caseF_finite.json"),"w") as fh:
    json.dump(dict(tot=tot,bad=[str(b) for b in bad],by_r={str(k):v for k,v in by_r.items()}),fh,indent=1)
