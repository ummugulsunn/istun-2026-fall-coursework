import subprocess, json, statistics as st, csv, sys
T=[1,2,4,8,16,32,64]; R=7
rows=[]
def run(exe,t,mode="barrier",ph="own"):
    out=subprocess.run([f"./{exe}",str(t),"100000000",mode,ph],capture_output=True,text=True).stdout
    line=[l for l in out.splitlines() if l.startswith("csv,")][0].split(",")
    keys=["tag","approach","threads","n","barrier","shift","wall","cpu","p1","wait_avg","wait_max","p2","sum","expected"]
    d=dict(zip(keys,line)); 
    for k in ["wall","cpu","p1","wait_avg","wait_max","p2"]: d[k]=float(d[k])
    d["threads"]=int(d["threads"]); d["correct"]=d["sum"]==d["expected"]; return d
summ={"busy":{},"cond":{}}
for rep in range(R):                      # interleave runs so both versions see the same conditions
    for t in T:
        for exe,ap in [("pthreads_1","busy"),("pthreads_2","cond")]:
            d=run(exe,t); rows.append(d)
for ap in ["busy","cond"]:
    for t in T:
        rs=[r for r in rows if r["approach"]==ap and r["threads"]==t]
        summ[ap][t]={k:st.median([r[k] for r in rs]) for k in ["wall","cpu","p1","wait_avg","wait_max","p2"]}
        summ[ap][t]["correct"]=all(r["correct"] for r in rs); summ[ap][t]["sum"]=rs[0]["sum"]
# no-barrier experiment
nb={}
for t in [8,16,32,64]:
    res=[run("pthreads_2",t,"nobarrier","shift") for _ in range(10)]
    ctrl=[run("pthreads_2",t,"barrier","shift") for _ in range(3)]+[run("pthreads_1",t,"barrier","shift") for _ in range(3)]
    own=[run("pthreads_2",t,"nobarrier","own") for _ in range(3)]
    nb[t]={"wrong":sum(not r["correct"] for r in res),"runs":10,"sums":sorted(set(int(r["sum"]) for r in res)),
           "ctrl_ok":all(r["correct"] for r in ctrl),"own_ok":all(r["correct"] for r in own)}
json.dump({"T":T,"R":R,"summary":summ,"nobarrier":nb,"expected":int(rows[0]["expected"])},open("results/summary.json","w"),indent=1)
with open("results/raw.csv","w") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for ap in ["busy","cond"]:
    print(ap); [print(t, {k:(round(v,4) if isinstance(v,float) else v) for k,v in summ[ap][t].items()}) for t in T]
print(json.dumps(nb,indent=0))
