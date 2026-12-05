import numpy as np, json, time
PATH='C:/Users/user/shop4/data/peel-n11-level11-sorted.bin'
N=46749427; K=11
lut=np.array([i.bit_count() for i in range(65536)],dtype=np.uint8)
mm=np.memmap(PATH,dtype=np.uint16,mode='r',shape=(N,K))
t0=time.time(); CH=2_000_000
hist=np.zeros(60,dtype=np.int64)
first={}
elig=[]; idxs=[]
for s in range(0,N,CH):
    e=min(N,s+CH)
    a=np.asarray(mm[s:e])
    rel=lut[a].sum(axis=1).astype(np.int16)
    h=np.bincount(rel,minlength=60); hist[:len(h)]+=h
    for thr in (47,48,49,50,51,52,53,54,55):
        c=int((rel>=thr).sum())
        if c and thr not in first: first[thr]=s+int(np.argmax(rel>=thr))
    m=rel>=48
    if m.any():
        elig.append(a[m]); idxs.append(np.nonzero(m)[0]+s)
E=np.concatenate(elig); I=np.concatenate(idxs)
E.tofile('eligible11-rel48.bin'); np.save('eligible11-rel48-idx.npy',I)
print('rows',N,'eligible rel>=48',len(E),'sec',round(time.time()-t0,1))
print('first index by threshold',first)
print('min eligible idx',int(I.min()),'max',int(I.max()))
print('eligible outside slice5 (idx<38957855)',int((I<38957855).sum()))
print('rel hist 45-55',{k:int(hist[k]) for k in range(45,56)})
json.dump(dict(eligible=int(len(E)),min_idx=int(I.min()),max_idx=int(I.max()),
               outside_slice5=int((I<38957855).sum()),
               hist45_55={str(k):int(hist[k]) for k in range(45,56)},
               first=first),open('scan_rel.json','w'),indent=1)
