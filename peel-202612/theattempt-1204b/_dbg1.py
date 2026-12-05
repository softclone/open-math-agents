import sys, itertools
from fractions import Fraction
sys.path.insert(0,"C:/Users/user/shop4/scripts"); sys.path.insert(0,"C:/Users/user/shop4/data/theattempt-1204")
sys.path.insert(0, ".")
import ideal_dp as ID
if len(ID.BITS_CACHE) < (1<<14):
    ID.BITS_CACHE=[tuple(i for i in range(m.bit_length()) if (m>>i)&1) for m in range(1<<14)]
from gapx_lib import bc_down, bc_rank_laws, cross_probs

def brute(down,n):
    cnt=[0]*(n*n); tot=0
    for perm in itertools.permutations(range(n)):
        pos={e:k for k,e in enumerate(perm)}
        ok=all(pos[j]<pos[i] for i in range(n) for j in range(n) if (down[i]>>j)&1)
        if not ok: continue
        tot+=1
        for x in range(n):
            for y in range(n):
                if x!=y and pos[x]<pos[y]: cnt[x*n+y]+=1
    return tot,cnt

for compQ,compR in [((1,1),(3,)), ((3,),(2,))]:
    if 2 in compR or 2 in compQ: continue
    from desk1_lib import disjoint_union
    P=disjoint_union(bc_down(compQ),bc_down(compR)); q=sum(compQ); n=q+sum(compR)
    tot,cnt=brute(P,n)
    f=ID.ideal_face2(P,n)
    print("comp",compQ,compR,"n",n,"brute total",tot,"dp total",f["total"])
    print(" brute cnt row0:",cnt[0:n])
    print(" dp    cnt row0:",f["cnt"][0:n])
    print(" brute Pr[0<2]=",Fraction(cnt[0*n+2],tot)," dp=",Fraction(f["cnt"][0*n+2],f["total"]))
    A,_,_=cross_probs(compQ,compR)
    print(" formula row0:",A[0])
