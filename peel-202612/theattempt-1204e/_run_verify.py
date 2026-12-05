import sys, time, json
sys.path.insert(0,'.')
import deskL_verify as V, deskL_lib as D
lv = D.levels(9)
res = {}
t0=time.time()
res["V1"] = V.V1(lv, 7);            print("V1", res["V1"], round(time.time()-t0,1), flush=True)
res["V2"] = V.V2(lv, 7);            print("V2", res["V2"], round(time.time()-t0,1), flush=True)
res["V3_8"] = V.V3(lv, 8);          print("V3_8", res["V3_8"], round(time.time()-t0,1), flush=True)
res["V4"] = V.V4(lv, 9);            print("V4 cells", len(res["V4"]), round(time.time()-t0,1), flush=True)
res["V5_6"] = V.V5(6);              print("V5_6", {k:v for k,v in res["V5_6"].items() if k!='witness'}, round(time.time()-t0,1), flush=True)
res["V3_9"] = V.V3(lv, 9);          print("V3_9", res["V3_9"], round(time.time()-t0,1), flush=True)
res["V6"] = V.V6(lv, 9);            print("V6", res["V6"], round(time.time()-t0,1), flush=True)
D.save("deskL_verify.json", res)
print("DONE", round(time.time()-t0,1), flush=True)
