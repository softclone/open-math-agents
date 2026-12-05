import struct, json, sys, time
from delib import *
from canon_util import canon_batch

def read_dump(path, k):
    n=k+1
    recsize=8+2*k+2*n
    data=open(path,'rb').read()
    assert len(data)%recsize==0, (len(data),recsize)
    out=[]
    for off in range(0,len(data),recsize):
        idx=struct.unpack_from('<q',data,off)[0]
        P=struct.unpack_from(f'<{k}H',data,off+8)
        Q=struct.unpack_from(f'<{n}H',data,off+8+2*k)
        out.append((idx,P,Q))
    return out

def analyze(path,k,label):
    n=k+1
    recs=read_dump(path,k)
    print(f'[{label}] records={len(recs)}')
    Qs=[Q for _,_,Q in recs]; Ps=[P for _,P,_ in recs]
    qcf=canon_batch(Qs,n,tag=f'{label}-Q')
    pcf=canon_batch(Ps,k,tag=f'{label}-P')
    # block model canonical sets
    bm=[block_poset(c) for c in compositions(n)]
    bmcf=canon_batch(bm,n,tag=f'{label}-bm')
    bmmap={cf:c for cf,c in zip(bmcf,compositions(n))}
    tightset={cf for cf,c in bmmap.items() if 3 in c}
    # all tight block models are the tight comps
    missing=[q for q in qcf if q not in tightset]
    print('  distinct Q forms',len(set(qcf)),'all in block-model tight set:',len(missing)==0)
    # parents: BC at n-1?
    bmp=[block_poset(c) for c in compositions(k)]
    bmpcf=set(canon_batch(bmp,k,tag=f'{label}-bmp'))
    pbad=[i for i,cf in enumerate(pcf) if cf not in bmpcf]
    print('  parents all BC(k):',len(pbad)==0,'bad',len(pbad))
    tight_prev={cf for cf,c in zip(bmcf,compositions(n)) if 3 in c} if False else None
    # deletion check on actual Q forms
    tight_k=set()
    for c in tight_comps(k):
        tight_k.add(canon_batch([block_poset(c)],k,tag='tk')[0])
    chain_k=set(canon_batch([chains(k)],k,tag='ck'))
    one=zero=multi=0; good_t=good_c=0; bad=0
    for Q in Qs:
        dels=max_deletions(Q,n)
        cfs=canon_batch([D for _,D in dels],k,tag=f'{label}-del')
        goods=[cf for cf in cfs if cf in tight_k or cf in chain_k]
        if len(goods)==1: one+=1
        elif len(goods)==0: zero+=1
        else: multi+=1
        if goods:
            if goods[0] in tight_k: good_t+=1
            else: good_c+=1
        bad+=len(cfs)-len(goods)
    print(f'  deletion: one_good={one} zero={zero} multi={multi} good_tight={good_t} good_chain={good_c} bad_deletions={bad}')
    # census parent == canonical deletion parent?
    same=0
    for (idx,P,Q),pq,pc in zip(recs,pcf,qcf):
        dels=max_deletions(Q,n)
        cfs=canon_batch([D for _,D in dels],k,tag=f'{label}-del2')
        if pq in cfs: same+=1
    print('  census parent equals some maximal deletion:',same,'/',len(recs))
    return dict(label=label,k=k,records=len(recs),distinct_Q=len(set(qcf)),
                all_block_model=len(missing)==0, parents_BC=len(pbad)==0,
                one_good=one,zero=zero,multi=multi,good_tight=good_t,good_chain=good_c,
                bad_deletions=bad,parent_is_maxdel=same)

res=[]
for k,path,label in [(9,'tight-n10.bin','n10'),(10,'tight-n11.bin','n11')]:
    res.append(analyze(path,k,label))
json.dump(res,open('parse_dump.json','w'),indent=1)
