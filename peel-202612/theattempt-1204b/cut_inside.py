from delib import *
# S = (B3 with z above I0) with R above all of B3, z incomparable to R
# build = osum( (B3+z above I0), R )?  No: R above B3 only, not above z.
# Construct directly: elements 0=p,1=q,2=r, 3=z, then R elements 4...
def build(I0, R):
    # base: p<q ; r free.  indices: p=0,q=1,r=2,z=3
    down=[0]*4
    down[1] = 1<<0          # p<q
    down[3] = I0            # z above I0 (subset of {p,r,q} bits)
    n=4+len(R)
    down += [0]*len(R)
    allb3 = 0b111
    for j,rd in enumerate(R):
        # R block element j: copy internal relations + all of B3 below
        down[4+j] = (rd << 4) | allb3
    return tuple(down), n
names={1:'{p}',2:'{q}',4:'{r}',3:'{p,q}',5:'{p,r}',6:'{q,r}'}
for I0,label in [(1,'{p}'),(5,'{p,r}'),(3,'{p,q}')]:
    print('=== I0',label)
    for rn in range(0,6):
        for Rcomp in compositions(rn):
            R = block_poset(Rcomp)
            Q,n = build(I0,R)
            f = faces(Q,n)
            ints = [(a,b,str(p)) for a,b,c,p in f['interior']]
            print(' R',Rcomp,'total',f['total'],'interior',ints[:6], 'tight',len(f['fair'])>0 and not f['interior'])
        if rn==0: continue
