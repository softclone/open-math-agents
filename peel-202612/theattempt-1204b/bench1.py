import time
from delib import *
P = block_poset(compositions(12)[-1])
t0=time.time()
for _ in range(20): f=faces(P,12)
print('n=12 faces sec each', (time.time()-t0)/20, 'total', f['total'])
P10 = block_poset(compositions(10)[0])
t0=time.time()
for _ in range(100): f=faces(P10,10)
print('n=10 sec each', (time.time()-t0)/100)
P11 = block_poset(compositions(11)[0])
t0=time.time()
for _ in range(50): f=faces(P11,11)
print('n=11 sec each', (time.time()-t0)/50)
