import json, time
from delib import *
from canon_util import canon_batch

t0=time.time()
res={}
all_posets={}   # n -> list of (kind, comp/index, down)
meta={}         # (n,id) -> desc
for n in range(3,13):
    tc = tight_comps(n)
    Ps = [(c, block_poset(c)) for c in tc]
    for c,P in Ps:
        i=len(all_posets.setdefault(n,[])); all_posets[n].append(P)
        meta[(n,i)]=('tight',c)
    # chains
    C=chains(n); i=len(all_posets[n]); all_posets[n].append(C); meta[(n,i)]=('chain',(1,)*n)
print('built', {n:len(v) for n,v in all_posets.items()}, 'sec', round(time.time()-t0,2))

# canonical forms per n
canon={}
for n,lst in all_posets.items():
    cf = canon_batch(lst,n,tag='blockmodel')
    canon[n]=cf
    assert len(set(cf))==len(cf), (n,len(set(cf)),len(cf))
print('canon done', {n:len(v) for n,v in canon.items()})

# tightness of every block model + chain, and deletion faces
rows=[]
for n in range(3,13):
    tight_cf = set()
    for i,(kind,c) in [(i,meta[(n,i)]) for i in range(len(all_posets[n]))]:
        if kind=='tight': tight_cf.add(canon[n][i])
    # membership universe at n-1 handled below
for n in range(4,13):
    uni = set(canon[n-1])  # tight block models + chain at n-1, all distinct? chain may equal tight? no
    # actually canon[n-1] includes tight comps and chain; tight set is subset
    tight_prev = {canon[n-1][i] for i in range(len(all_posets[n-1])) if meta[(n-1,i)][0]=='tight'}
    chain_prev = {canon[n-1][i] for i in range(len(all_posets[n-1])) if meta[(n-1,i)][0]=='chain'}
    assert not (tight_prev & chain_prev)
    tally={'Q':0,'one_good':0,'multi_good':0,'zero_good':0,'good_tight':0,'good_chain':0,
           'bad_deletions':0,'census_parent_good':0,'fiber':{}}
    for i in range(len(all_posets[n])):
        kind,c = meta[(n,i)]
        if kind!='tight': continue
        Q=all_posets[n][i]; tally['Q']+=1
        dels=max_deletions(Q,n)
        cfs=canon_batch([D for z,D in dels],n-1,tag=f'del-n{n}-{i}')
        good=[]
        for (z,D),cf in zip(dels,cfs):
            if cf in tight_prev: good.append((z,'tight',cf))
            elif cf in chain_prev: good.append((z,'chain',cf))
            else: tally['bad_deletions']+=1
        if len(good)==1: tally['one_good']+=1
        elif len(good)==0: tally['zero_good']+=1
        else: tally['multi_good']+=1
        if good:
            g=good[0]
            tally['good_'+g[1]]+=1
            tally['fiber'].setdefault(g[2],0); tally['fiber'][g[2]]+=1
    fibers=sorted(tally['fiber'].values())
    rows.append(dict(n=n, **{k:v for k,v in tally.items() if k!='fiber'},
                     fiber_hist={str(k):fibers.count(k) for k in set(fibers)},
                     max_fiber=max(fibers) if fibers else 0))
    print(rows[-1], flush=True)
json.dump(rows,open('block_del_check.json','w'),indent=1)
print('total sec', round(time.time()-t0,2))
