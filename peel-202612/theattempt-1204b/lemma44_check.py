from delib import *
bad=[]; checked=0
for n in range(2,13):
    for c in compositions(n):
        J=block_poset(c)
        Q=tuple(list(J)+[0])   # point parallel: new isolated element
        f=faces(Q,n+1)
        interior=len(f['interior'])>0
        checked+=1
        if interior != (c!=(1,1)):
            bad.append((n,c,interior,[(a,b,str(p)) for a,b,_,p in f['interior']][:4]))
print('block chains checked',checked,'violations',len(bad))
for b in bad[:10]: print(b)
