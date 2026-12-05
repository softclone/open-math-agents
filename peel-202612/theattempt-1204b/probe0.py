import sys, time
sys.path.insert(0,'C:/Users/user/shop4/scripts')
sys.path.insert(0,'C:/Users/user/shop4/data/theattempt-1204')
import ideal_dp as D
from desk3_bitset import ideal_face_bitset2
from fractions import Fraction

def tight(down, n):
    r = ideal_face_bitset2(down, n)
    total = r['total']; cnt = r['cnt']
    fair=[]; interior=[]
    for x in range(n):
        for y in range(x+1,n):
            c = cnt[x*n+y]
            if 3*c >= total and 3*c <= 2*total:
                p = Fraction(c,total)
                fair.append((x,y,p))
                if 3*c != total and 3*c != 2*total:
                    interior.append((x,y,p))
    return len(fair)>0 and len(interior)==0, total, fair, interior

# posets
def chain(m):
    return tuple((1<<i)-1 for i in range(m))  # i has all below
B3 = (4,0,0)  # p=0<q=1, r=2 free: 0 below element1
V = (4,0,2)   # ? let's define explicitly
# V: 0 below 1 and 2, 1 and 2 incomparable: down[0]=0,down[1]=1,down[2]=1
V = (0,1,1)
# antichain2
A2=(0,0)
for name,P in [('chain3',chain(3)),('B3',B3),('V',V),('A2',A2)]:
    ok,total,fair,inter = tight(P,len(P))
    print(name,P,'total',total,'fair',fair,'interior',inter,'tight',ok)
# B1+B3 = ordinal sum
def osum(P,Q):
    a,b=len(P),len(Q); full=(1<<a)-1
    nd=list(P)+[0]*b
    for j in range(b): nd[a+j]=(Q[j]<<a)|full
    return tuple(nd)
P=osum((0,),B3); print('B1+B3',P,tight(P,4))
P=osum(B3,(0,(1))); print('B3+chain2',P,len(P),tight(P,5))
