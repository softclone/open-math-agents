import struct, json, numpy as np
from delib import *
from canon_util import canon_batch
from roles import role_in_bc

def read_dump(path,k):
    n=k+1; rec=8+2*k+2*n
    d=open(path,'rb').read(); assert len(d)%rec==0
    return [(struct.unpack_from('<q',d,o)[0],
             struct.unpack_from(f'<{k}H',d,o+8),
             struct.unpack_from(f'<{n}H',d,o+8+2*k)) for o in range(0,len(d),rec)]
Eidx=np.load('eligible11-rel48-idx.npy')
out={}
for tag in ('s1','s2'):
    recs=read_dump(f'd12-{tag}-elig.bin',11)
    cf=canon_batch([Q for _,_,Q in recs],12,tag=f'{tag}f')
    with open(f'd12-{tag}-forms.txt','w') as f:
        for c in sorted(cf): f.write(' '.join(map(str,c))+'\n')
    pidx=[int(Eidx[idx]) for idx,_,_ in recs]
    rels=[sum(x.bit_count() for x in P) for _,P,_ in recs]
    roles={}
    for _,P,Q in recs:
        r,_=role_in_bc(Q,11); roles[r]=roles.get(r,0)+1
    out[tag]=dict(records=len(recs),distinct=len(set(cf)),
                  parent_idx_min=min(pidx),parent_idx_max=max(pidx),
                  outside_slice5=sum(1 for x in pidx if x<38957855),
                  rel_min=min(rels),rel_max=max(rels),roles=roles)
    print(tag,out[tag])
print('sets equal', set(open('d12-s1-forms.txt').read().split('\n'))==set(open('d12-s2-forms.txt').read().split('\n')))
json.dump(out,open('d12_seed_faces.json','w'),indent=1)
