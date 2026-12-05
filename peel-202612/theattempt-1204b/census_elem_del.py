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
tight={}; chain={}
for n,path in [(9,'tight-n9.bin'),(10,'tight-n10.bin'),(11,'tight-n11.bin')]:
    recs=read_dump(path,n-1)
    tight[n]=set(canon_batch([Q for _,_,Q in recs],n,tag=f'ce{n}'))
    chain[n]=canon_batch([chains(n)],n,tag=f'cc{n}')[0]
# n=12 form set
recs12=read_dump('d12-s1-elig.bin',11)
tight[12]=set(canon_batch([Q for _,_,Q in recs12],12,tag='ce12'))
chain[12]=canon_batch([chains(12)],12,tag='cc12')[0]
rows=[]
for n in (10,11,12):
    recs={10:read_dump('tight-n10.bin',9),11:read_dump('tight-n11.bin',10),12:recs12}[n]
    bad=0; checked=0; hist={}
    for _,_,Q in recs:
        k=0; t=faces(Q,n)['total']
        while 3**k<t: k+=1
        assert 3**k==t
        rem=[]
        for z in range(n):
            cf=canon_batch([delete_element(Q,n,z)],n-1,tag='ced')[0]
            checked+=1
            if cf in tight[n-1] or cf==chain[n-1]:
                role,_=role_in_bc(Q,z)
                assert role in ('B1','free'),(n,z,role)
                rem.append(z)
            else:
                role,_=role_in_bc(Q,z)
                assert role in ('p','q'),(n,z,role)
        hist[len(rem)]=hist.get(len(rem),0)+1
        if len(rem)!=n-2*k: bad+=1
    rows.append(dict(n=n,records=len(recs),checked=checked,removable_hist={str(a):b for a,b in sorted(hist.items())},violations=bad))
    print(rows[-1])
json.dump(rows,open('census_elem_del.json','w'),indent=1)
