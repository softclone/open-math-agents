import sys
from fractions import Fraction
sys.path.insert(0,".")
from gapx_lib import cross_probs, comps_13, bc_from_comp

def b3_elems(comp):
    """list of (block_index, p_idx, q_idx, r_idx, window_lo, window_hi)"""
    blocks,roles=bc_from_comp(comp); out=[]; prefix=0
    for bi,(typ,ids) in enumerate(blocks):
        if typ==3:
            p,q,r=ids
            out.append((bi,p,q,r,prefix+1,prefix+3))
        prefix+=len(ids)
    return out

NMAX=15
bad=[]; n=0
for total in range(2,NMAX+1):
    for q in range(1,total):
        r=total-q
        for cQ in comps_13(q):
            for cR in comps_13(r):
                A=b3_elems(cQ); B=b3_elems(cR)
                if not A or not B: continue
                M,_,_=cross_probs(cQ,cR)
                for (bi,p1,q1,r1,lo1,hi1) in A:
                    for (bj,p2,q2,r2,lo2,hi2) in B:
                        ov=(lo1/(q+1)<hi2/(r+1)) and (lo2/(r+1)<hi1/(q+1))
                        if not ov: continue
                        n+=1
                        val=M[r1][r2]
                        if not (Fraction(1,3)<val<Fraction(2,3)):
                            bad.append((cQ,cR,'r-r',val,lo1,hi1,lo2,hi2))
                        # also p of Q vs p of R, and q-q
print("overlapping r-r (free element) pairs: %d, outside: %d"%(n,len(bad)))
for b in bad[:10]: print("   ",b)

# test all four role-combos with overlapping windows
for roles in [('p','p'),('q','q'),('r','p'),('p','r'),('r','q'),('q','r')]:
    bad=[];n=0
    idx={'p':1,'q':2,'r':3}
    for total in range(2,NMAX+1):
        for q in range(1,total):
            r=total-q
            for cQ in comps_13(q):
                for cR in comps_13(r):
                    A=b3_elems(cQ); B=b3_elems(cR)
                    if not A or not B: continue
                    M,_,_=cross_probs(cQ,cR)
                    for (bi,p1,q1,r1,lo1,hi1) in A:
                        for (bj,p2,q2,r2,lo2,hi2) in B:
                            ov=(lo1/(q+1)<hi2/(r+1)) and (lo2/(r+1)<hi1/(q+1))
                            if not ov: continue
                            n+=1
                            val=M[[None,p1,q1,r1][idx[roles[0]]]][[None,p2,q2,r2][idx[roles[1]]]]
                            if not (Fraction(1,3)<val<Fraction(2,3)): bad.append((cQ,cR,val))
    print("roles %s-%s: overlapping pairs=%d outside=%d  %s"%(roles[0],roles[1],n,len(bad),bad[:3]))
