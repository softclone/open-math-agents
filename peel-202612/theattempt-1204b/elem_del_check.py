import json
from delib import *
from canon_util import canon_batch
rows=[]
for n in range(3,13):
    # universe at n-1: all block chains (BC) = tight comps + chain
    uni=[]; meta=[]
    if n-1>=1:
        for c in compositions(n-1):
            uni.append(block_poset(c)); meta.append(c)
    ucf=canon_batch(uni,n-1,tag=f'uni-n{n-1}') if uni else []
    uset=set(ucf)
    bad=0; tot=0; hist={}
    for c in tight_comps(n):
        Q=block_poset(c); k=c.count(3)
        rem=[]
        for z in range(n):
            D=delete_element(Q,n,z)
            cf=canon_batch([D],n-1,tag=f'elem-n{n}')[0]
            tot+=1
            if cf in uset: rem.append(z)
            else: bad+=1
        hist[len(rem)]=hist.get(len(rem),0)+1
        assert len(rem)==n-2*k, (n,c,len(rem),n-2*k)
        # maximal removable elements
        ups=up_masks(Q,n); maxs=[i for i in range(n) if ups[i]==0]
        mrem=[z for z in rem if z in maxs]
        assert len(mrem)==1, (n,c,mrem)
    rows.append(dict(n=n,comps=len(tight_comps(n)),checked=tot,not_BC=bad,removed_hist=hist))
    print(rows[-1])
json.dump(rows,open('elem_del_check.json','w'),indent=1)
