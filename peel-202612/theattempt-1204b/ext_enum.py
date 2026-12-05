import sys, time
from delib import *
t0=time.time()
bad=[]
summary={}
for n in range(2,10):
    cnt=0; tight_ext=0; exp=0
    for comp in compositions(n):
        P = block_poset(comp)
        assert len(P)==n
        pref=[0]
        for s in comp: pref.append(pref[-1]+s)
        for S in ideal_masks(P,n):
            Q = add_maximal(P,n,S)
            cnt+=1
            if not is_tight(Q,n+1): continue
            tight_ext+=1
            # expected classification
            is_bc = any(S == (1<<k)-1 for k in pref)
            k = S.bit_count() if is_bc else None
            E1 = is_bc and k==n and (3 in comp)
            E2 = is_bc and k==n-2 and comp[-2:]==(1,1)
            if E1 or E2: exp+=1
            else:
                bad.append((n,comp,S,is_bc,k,Q))
    summary[n]=(cnt,tight_ext,exp)
    print(f'n={n}: extensions={cnt} tight={tight_ext} explained={exp} unexplained={len(bad)} t={time.time()-t0:.1f}s',flush=True)
print('BAD count',len(bad))
for b in bad[:20]: print(b[:5])
