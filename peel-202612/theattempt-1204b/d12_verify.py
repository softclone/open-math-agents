import struct, json, numpy as np
from fractions import Fraction
from delib import *
from canon_util import canon_batch
from roles import role_in_bc

def read_dump(path,k):
    n=k+1; rec=8+2*k+2*n
    d=open(path,'rb').read(); assert len(d)%rec==0,(len(d),rec)
    out=[]
    for o in range(0,len(d),rec):
        out.append((struct.unpack_from('<q',d,o)[0],
                    struct.unpack_from(f'<{k}H',d,o+8),
                    struct.unpack_from(f'<{n}H',d,o+8+2*k)))
    return out

# census tight sets at n-1=11 from the C dump (seed-robust n<=11)
recs11=read_dump('tight-n11.bin',10)
tight11=set(canon_batch([Q for _,_,Q in recs11],11,tag='c11'))
chain11=canon_batch([chains(11)],11,tag='ch11')[0]
print('tight11',len(tight11))

# block-model tight set at 12
bm=[block_poset(c) for c in tight_comps(12)]
bmcf=set(canon_batch(bm,12,tag='bm12'))
print('block models 12',len(bmcf))

sets={}
for tag,path in [('s1','d12-s1-elig.bin'),('s2','d12-s2-elig.bin')]:
    recs=read_dump(path,11)
    cf=canon_batch([Q for _,_,Q in recs],12,tag=f'{tag}-q12')
    sets[tag]=set(cf)
    print(tag,'records',len(recs),'distinct',len(set(cf)),'==blockmodels',set(cf)==bmcf)
print('s1==s2',sets['s1']==sets['s2'])
# tail subset
rt=read_dump('d12-s1-tail2m.bin',11)
tcf=set(canon_batch([Q for _,_,Q in rt],12,tag='tail12'))
print('tail 40 subset of s1 59:',tcf<=sets['s1'],len(tcf))

# eligible index map
Eidx=np.load('eligible11-rel48-idx.npy')
# deletion + role analysis on s1 set (choose one record per distinct form)
seen=set(); rows=[]; one=zero=multi=0; good_t=good_c=0
roles={}; parentrel=[]; pidx=[]
for idx,P,Q in read_dump('d12-s1-elig.bin',11):
    qcf=canon_batch([Q],12,tag='q1')[0]
    if qcf in seen: continue
    seen.add(qcf)
    dels=max_deletions(Q,12)
    cfs=canon_batch([D for _,D in dels],11,tag='dl12')
    goods=[cf for cf in cfs if cf in tight11 or cf==chain11]
    if len(goods)==1: one+=1
    elif len(goods)==0: zero+=1
    else: multi+=1
    if goods:
        if goods[0] in tight11: good_t+=1
        else: good_c+=1
    role,inc=role_in_bc(Q,11)
    roles[role]=roles.get(role,0)+1
    parentrel.append(sum(x.bit_count() for x in P))
    pidx.append(int(Eidx[idx]))
print('deletion: one',one,'zero',zero,'multi',multi,'good_tight',good_t,'good_chain',good_c)
print('roles',roles)
print('parent global idx min/max',min(pidx),max(pidx),'outside slice5',sum(1 for x in pidx if x<38957855))
print('parent rel min/max',min(parentrel),max(parentrel))
print('distinct forms',len(seen))
json.dump(dict(s1=len(sets['s1']),s2=len(sets['s2']),equal=sets['s1']==sets['s2'],
               equal_blockmodels=sets['s1']==bmcf,tail_subset=len(tcf),
               one_good=one,zero=zero,multi=multi,good_tight=good_t,good_chain=good_c,
               roles=roles,parent_rel=[min(parentrel),max(parentrel)],
               parent_idx=[min(pidx),max(pidx)],outside_slice5=sum(1 for x in pidx if x<38957855)),
          open('d12_verify.json','w'),indent=1)
