import sys, time, json
sys.path.insert(0,'.')
import deskL_verify as V, deskL_lib as D
t0=time.time()
r = V.V5(7)
print("V5_7", {k:v for k,v in r.items() if k!='witness'}, round(time.time()-t0,1), flush=True)
for w in r['witness']: print(w, flush=True)
D.save("deskL_v5_7.json", r)
print("DONE", flush=True)
