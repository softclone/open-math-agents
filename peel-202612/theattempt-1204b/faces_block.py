import json, math
from delib import *
A000112={1:1,2:2,3:5,4:16,5:63,6:318,7:2045,8:16999,9:183231,10:2567284,11:46749427,12:1104891746}
rows=[]
for n in range(3,13):
    tc=tight_comps(n)
    ks=[]; es=[]; fairn=[]; widths=[]; ok=True
    for c in tc:
        P=block_poset(c)
        f=faces(P,n)
        ks.append(c.count(3)); es.append(f['total']); fairn.append(len(f['fair']))
        widths.append(max(len([x for x in range(n) if not ((P[y]>>x)&1 or (P[x]>>y)&1)]) for y in range(n)) if n>1 else 1)
        if f['interior'] or f['total']!=3**c.count(3) or len(f['fair'])!=2*c.count(3): ok=False
    t=len(tc); tot=A000112[n]
    rows.append(dict(n=n,t=t,c=len(compositions(n)),density=t/tot,
                     b3_hist={str(k):ks.count(k) for k in sorted(set(ks))},
                     maxfair=max(fairn) if fairn else 0,
                     all_faces_ok=ok,
                     logratio=(math.log(t)-math.log(rows[-1]['t'])) if rows else None))
    print(rows[-1])
# growth ratios
print('ratios t(n)/t(n-1):', [(r['n'], round(r['t']/rows[i-1]['t'],6)) for i,r in enumerate(rows) if i>0])
print('supergolden root:', (lambda x: x)(1.4655712318767682))
# exact density strings
from fractions import Fraction
for r in rows:
    fr=Fraction(r['t'],A000112[r['n']])
    print(r['n'], r['t'], '/', A000112[r['n']], '=', float(fr), fr)
json.dump(rows,open('faces_block.json','w'),indent=1)
