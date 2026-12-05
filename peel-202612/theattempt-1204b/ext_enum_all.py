import json, time
from delib import *
rows=[]; t0=time.time()
for n in range(2,12):
    cnt=tight_ext=exp=0; bad=[]
    for comp in compositions(n):
        P=block_poset(comp); pref=[0]
        for s in comp: pref.append(pref[-1]+s)
        for S in ideal_masks(P,n):
            Q=add_maximal(P,n,S); cnt+=1
            if not is_tight(Q,n+1): continue
            tight_ext+=1
            is_bc=any(S==(1<<k)-1 for k in pref); k=S.bit_count() if is_bc else None
            E1=is_bc and k==n and (3 in comp)
            E2=is_bc and k==n-2 and comp[-2:]==(1,1)
            if E1 or E2: exp+=1
            else: bad.append((list(comp),S,k,is_bc))
    rows.append(dict(n=n,extensions=cnt,tight=tight_ext,explained=exp,bad=bad[:5]))
    print(rows[-1],flush=True)
json.dump(rows,open('ext_enum.json','w'),indent=1)
print('sec',round(time.time()-t0,2))
