import struct, json
from delib import *
from canon_util import canon_batch
from roles import role_in_bc

def read_dump(path,k):
    n=k+1; rec=8+2*k+2*n
    d=open(path,'rb').read(); assert len(d)%rec==0
    return [(struct.unpack_from('<q',d,o)[0],
             struct.unpack_from(f'<{k}H',d,o+8),
             struct.unpack_from(f'<{n}H',d,o+8+2*k)) for o in range(0,len(d),rec)]

dumps={}
for n in (9,10,11):
    dumps[n]=read_dump(f'tight-n{n}.bin',n-1)
    print('n',n,'records',len(dumps[n]))

# census canonical tight sets (all from C core, any seed n<=11 trustworthy)
tight_cf={}; chain_cf={}
for n,recs in dumps.items():
    Qs=[Q for _,_,Q in recs]
    cf=canon_batch(Qs,n,tag=f'cen-Q-n{n}')
    tight_cf[n]=set(cf)
    chain_cf[n]=canon_batch([chains(n)],n,tag=f'cen-C-n{n}')[0]
    assert len(tight_cf[n])==len(recs), (n,len(tight_cf[n]),len(recs))
    print('n',n,'distinct census tight',len(tight_cf[n]))

out=[]
for n in (10,11):
    recs=dumps[n]; k=n-1
    Qs=[Q for _,_,Q in recs]; Ps=[P for _,P,_ in recs]
    qcf=canon_batch(Qs,n,tag=f'q{n}')
    pcf=canon_batch(Ps,k,tag=f'p{n}')
    ok_del=0; zero=0; multi=0; good_t=0; good_c=0; bad_del=0
    role_hist={}; role_parent_BC={}
    rels=[]
    for (idx,P,Q),pq,qc in zip(recs,pcf,qcf):
        dels=max_deletions(Q,n)
        cfs=canon_batch([D for _,D in dels],k,tag=f'd{n}')
        goods=[cf for cf in cfs if cf in tight_cf[k] or cf==chain_cf[k]]
        if len(goods)==1: ok_del+=1
        elif len(goods)==0: zero+=1
        else: multi+=1
        if goods:
            if goods[0] in tight_cf[k]: good_t+=1
            else: good_c+=1
        bad_del+=len(cfs)-len(goods)
        role,inc=role_in_bc(Q,n-1)
        role_hist[role]=role_hist.get(role,0)+1
        isBC = pq in tight_cf[k] or pq==chain_cf[k]
        role_parent_BC.setdefault(role,[0,0])[0 if isBC else 1]+=1
        rels.append(sum(x.bit_count() for x in P))
    row=dict(n=n,records=len(recs),distinct=len(set(qcf)),
             one_good=ok_del,zero=zero,multi=multi,good_tight=good_t,good_chain=good_c,
             bad_deletions=bad_del,role_hist=role_hist,
             role_parent_BC={r:{'BC':v[0],'notBC':v[1]} for r,v in role_parent_BC.items()},
             parent_rel_min=min(rels),parent_rel_max=max(rels),
             parent_rel_hist={str(x):rels.count(x) for x in sorted(set(rels))})
    out.append(row); print(row)
json.dump(out,open('analyze_census.json','w'),indent=1)
