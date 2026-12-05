import json, hashlib, time
from delib import *
A={9:183231,10:2567284,11:46749427,12:1104891746}
tc={n:len(tight_comps(n)) for n in range(3,13)}
ext=json.load(open('ext_enum.json'))
d10=json.load(open('analyze_census.json'))
d12=json.load(open('d12_verify.json'))
ed=json.load(open('census_elem_del.json'))
db=json.load(open('del_bc.json'))
checks=[]
checks.append(('t(n)=c(n)-1 n=3..12', [tc[n] for n in range(3,13)]==[1,2,3,5,8,12,18,27,40,59]))
checks.append(('extension tight counts reproduce t(n+1)', all(r['tight']==tc[r['n']+1] for r in ext)))
checks.append(('no unexplained tight extension', all(r['bad']==[] for r in ext)))
checks.append(('census distinct forms 10/11/12', [x['distinct'] for x in d10]+[d12['s1']]==[27,40,59]))
checks.append(('one good maximal deletion 10/11/12', [x['one_good'] for x in d10]+[d12['one_good']]==[27,40,59]))
checks.append(('zero/multi good = 0', all(x['zero']==0 and x['multi']==0 for x in d10) and d12['zero']==0 and d12['multi']==0))
checks.append(('element deletions 0 violations', all(r['violations']==0 for r in ed)))
checks.append(('s1 forms == s2 forms', d12['equal'] and d12['equal_blockmodels']))
checks.append(('Del(BC12) 171 forms, 708 pairs', db['deletions']==708 and db['distinct']==171))
checks.append(('all Del in slice 5', db['outside_slice5']==0))
h1=hashlib.sha256(open('d12-s1-forms.txt','rb').read()).hexdigest()
h2=hashlib.sha256(open('d12-s2-forms.txt','rb').read()).hexdigest()
checks.append(('form files byte-identical', h1==h2))
lines=[f"deskH receipt  generated {time.strftime('%Y-%m-%d %H:%M:%S')}",
       f"t(n) n=3..12: {[tc[n] for n in range(3,13)]}",
       f"A000112 gate: {A}",
       f"Del(BC12): pairs={db['deletions']} distinct={db['distinct']} idx=[{db['min_idx']},{db['max_idx']}] outside_slice5={db['outside_slice5']}",
       f"forms sha256 s1={h1}",
       f"forms sha256 s2={h2}",
       "checks:"]
for name,ok in checks: lines.append(f"  {'PASS' if ok else 'FAIL'}  {name}")
lines.append(f"ALL PASS = {all(ok for _,ok in checks)}")
txt='\n'.join(lines)+'\n'
open('FINAL-RECEIPT.txt','w').write(txt)
print(txt)
