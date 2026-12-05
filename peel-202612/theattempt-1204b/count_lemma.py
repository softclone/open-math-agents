import itertools
from fractions import Fraction
from delib import *
def extensions(down,n):
    out=[]
    for perm in itertools.permutations(range(n)):
        pos={e:i for i,e in enumerate(perm)}
        if all(pos[j]<pos[i] for i in range(n) for j in bits(down[i])):
            out.append(perm)
    return out
# B3 labeling: 0=q (top), 1=r (free), 2=p (bottom), 3=z.  I0 subsets over {0,1,2}
cases=[(4,'{p}',(0,1)),(6,'{p,r}',(2,1)),(5,'{p,q}',(0,1)),(5,'{p,q} alt',(1,2))]
for I0,label,pair in cases:
    down=list(B3)+[I0]; n=4
    ex=extensions(tuple(down),n)
    last=[L for L in ex if L[-1]==3]
    pair_ex=[L for L in ex if L.index(pair[0])<L.index(pair[1])]
    pair_last=[L for L in last if L.index(pair[0])<L.index(pair[1])]
    print('I0',label,'pair',pair,'|E|',len(ex),'zlast',len(last),'pair ext',len(pair_ex),'pair+zlast',len(pair_last))
    print('   ext:', [''.join('qrpz'[i] for i in L) for L in ex])
    A,a,B,b=len(ex),len(last),len(pair_ex),len(pair_last)
    for m in range(0,5):
        num=(B-b)+b*(m+1); den=(A-a)+a*(m+1)
        print('   m=',m,'Pr=',Fraction(num,den))
