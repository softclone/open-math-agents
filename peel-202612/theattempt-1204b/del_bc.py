import numpy as np, subprocess, struct, json
from delib import *
from canon_util import canon_batch
# build Del(BC12) = all one-element deletions of the 59 tight block chains at n=12
delp=[]; meta=[]
for c in tight_comps(12):
    Q=block_poset(c)
    for z in range(12):
        delp.append(delete_element(Q,12,z)); meta.append((c,z))
print('deletions',len(delp))
dcf=canon_batch(delp,11,tag='delbc12')
Dset=set(dcf)
print('distinct Del(BC12) forms',len(Dset))
# eligible file rows
E=np.fromfile('eligible11-rel48.bin',dtype=np.uint16).reshape(-1,11)
I=np.load('eligible11-rel48-idx.npy')
print('eligible rows',E.shape)
rows=[tuple(int(x) for x in r) for r in E]
ecf=canon_batch(rows,11,tag='elig11')
inD=[i for i,cf in enumerate(ecf) if cf in Dset]
idx=I[inD]
print('eligible rows in Del(BC12):',len(inD))
print('their index min/max',idx.min(),idx.max())
print('outside slice5',int((idx<38957855).sum()))
print('sorted idx head',sorted(idx.tolist())[:10])
json.dump(dict(deletions=len(delp),distinct=len(Dset),eligible=len(rows),
               eligible_in_Del=len(inD),min_idx=int(idx.min()),max_idx=int(idx.max()),
               outside_slice5=int((idx<38957855).sum()),
               idx=sorted(int(x) for x in idx)),open('del_bc.json','w'),indent=1)
