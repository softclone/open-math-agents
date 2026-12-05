import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, describe, fmt_comp, comps_13, bc_from_comp

def block_windows(comp):
    """list of (block_index, typ, [elem indices], lo_rank, hi_rank)"""
    blocks, roles = bc_from_comp(comp)
    out=[]; e=0; prefix=0
    for bi,(typ,ids) in enumerate(blocks):
        out.append((bi,typ,ids,prefix+1,prefix+len(ids)))
        e+=len(ids); prefix+=len(ids)
    return out

def median_block(comp):
    """block whose rank window contains ceil((n+1)/2)"""
    n=sum(comp); target=(n+1)//2
    for bi,typ,ids,lo,hi in block_windows(comp):
        if lo<=target<=hi: return bi,typ,ids,lo,hi
    return None

# Rule R2: all pairs between the median block of Q and the median block of R
NMAX=15
tot=0; ok=0; fails=[]
for total in range(2,NMAX+1):
    for q in range(1,total):
        r=total-q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                if set((q,r))=={1,2}: continue
                M,_,_=cross_probs(cQ,cR)
                mq=median_block(cQ); mr=median_block(cR)
                found=any(Fraction(1,3)<M[x][y]<Fraction(2,3) for x in mq[2] for y in mr[2])
                tot+=1
                if found: ok+=1
                else: fails.append((cQ,cR,mq,mr))
print("Rule R2 (median block x median block): configs=%d works=%d fails=%d"%(tot,ok,len(fails)))
for f in fails[:15]: print("   fail", fmt_comp(f[0]), "|", fmt_comp(f[1]), " median blocks:", f[2][:2], f[3][:2])
