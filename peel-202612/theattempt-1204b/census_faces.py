import json
from delib import *
from canon_util import canon_batch
from analyze_census import read_dump
rows=[]
for n in (9,10,11):
    recs=read_dump(f'tight-n{n}.bin',n-1)
    ok=True; ks={}; es=set(); fairn=set(); w=set()
    for _,_,Q in recs:
        f=faces(Q,n); k=f['total']
        # k = log_3(total)
        kk=0; t=1
        while t<k: t*=3; kk+=1
        assert t==k
        ks[kk]=ks.get(kk,0)+1
        es.add(k); fairn.add(len(f['fair']))
        if f['interior'] or len(f['boundary'])!=len(f['fair']) or len(f['fair'])!=2*t.bit_length()//2*0: pass
        if f['interior'] or len(f['fair'])!=2*kk or any(p not in (__import__('fractions').Fraction(1,3),__import__('fractions').Fraction(2,3)) for *_,p in f['fair']):
            ok=False
        # width by brute check of max antichain for n<=11 (2^n subsets) - do it
        up=up_masks(Q,n); best=0
        for S in range(1<<n):
            if S.bit_count()<=best: continue
            ant=True
            for i in bits(S):
                if up[i]&S: ant=False; break
            if ant: best=S.bit_count()
        w.add(best)
    rows.append(dict(n=n,records=len(recs),faces_ok=ok,b3_hist={str(a):b for a,b in sorted(ks.items())},
                     totals=sorted(es),fair_counts=sorted(fairn),widths=sorted(w)))
    print(rows[-1])
json.dump(rows,open('census_faces.json','w'),indent=1)
