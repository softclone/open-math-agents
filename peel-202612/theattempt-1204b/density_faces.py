import json
from fractions import Fraction
A000112={3:5,4:16,5:63,6:318,7:2045,8:16999,9:183231,10:2567284,11:46749427,12:1104891746}
t={3:1,4:2,5:3,6:5,7:8,8:12,9:18,10:27,11:40,12:59}
c={0:1,1:1,2:1}
for n in range(3,13): c[n]=c[n-1]+c[n-3]
rows=[]
for n in range(3,13):
    rows.append(dict(n=n,t=t[n],c=c[n],all=A000112[n],
        density=float(Fraction(t[n],A000112[n])),
        tight_over_BC=float(Fraction(t[n],c[n])),
        growth=(t[n]/t[n-1]) if n>3 else None,
        excess_over_golden=None))
g=1.4655712318767682
for r in rows:
    if r['growth']: r['excess_over_golden']=r['growth']-g
# final faces
F=dict(
 del_BC12=171, del_deletions=708, del_max_idx=46749426, del_min_idx=43996526,
 file_rows=46749427, slice5_start=38957855, slice5_rows=7791572,
 del_span_rows=46749426-43996526+1,
 del_frac_of_file=(46749426-43996526+1)/46749427,
 slice5_frac=7791572/46749427,
 eligible=6402, tight_per_parent=59/46749427, tight_per_eligible=59/6402,
 tight_per_del=59/171,
 seed_s1_slice5_accepted=168131951, seed_s2_slice5_accepted=168488063,
 seed_delta=168488063-168131951,
 seed_delta_frac=(168488063-168131951)/168131951,
 rows=rows)
print(json.dumps({k:v for k,v in F.items() if k!='rows'},indent=1))
for r in rows: print(r)
json.dump(F,open('density_faces.json','w'),indent=1)
