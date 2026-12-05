from delib import *
from canon_util import canon_batch
bad=0; checked=0
for n in range(3,13):
    uni=[block_poset(c) for c in compositions(n-1)]
    uset=set(canon_batch(uni,n-1,tag=f'ut-n{n-1}'))
    for c in tight_comps(n):
        Q=block_poset(c); s=0; expect=set()
        for b in c:
            if b==1: expect.add(s)
            else: expect.add(s+2)   # free point r of B3 (p=s,q=s+1,r=s+2)
            s+=b
        rem=set()
        for z in range(n):
            cf=canon_batch([delete_element(Q,n,z)],n-1,tag='et')[0]
            if cf in uset: rem.add(z)
        checked+=1
        if rem!=expect:
            bad+=1; print('BAD',n,c,sorted(rem),sorted(expect))
print('comps_checked',checked,'type_rule_violations',bad)
