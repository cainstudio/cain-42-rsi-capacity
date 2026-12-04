#!/usr/bin/env python3
import argparse, json, random, time
from pathlib import Path
N=32
PRIMS=[tuple(((a*x+b)%N) for x in range(N)) for a,b in
       [(1,1),(3,1),(1,5),(5,7),(1,17),(7,3),(11,1),(1,9),(13,5),(9,2)]]
IDENT=tuple(range(N))
def comp(a,b): return tuple(a[b[x]] for x in range(N))
def uniq_pairs():
    seen={}; 
    for i in range(len(PRIMS)):
        for j in range(len(PRIMS)):
            if i==j: continue
            t=comp(PRIMS[j],PRIMS[i])
            if t==IDENT or t in seen: continue
            seen[t]={"table":t,"seq":(i,j),"uses":0,"age":0}
    return list(seen.values())
CAPS=[8,16,32,64,128]; ARMS=["FROZEN","GROW","ADMIT","LRU","LFU"]
def probe_slots(lib,probe):
    have={x["table"] for x in lib}
    return sum((t[0] in have)+(t[1] in have)+(t[2] in have) for t in probe)
def add(lib,item,cap,policy,clock):
    if any(x["table"]==item["table"] for x in lib): return
    item=dict(item); item["age"]=clock
    lib.append(item)
    if len(lib)>cap:
        if policy=="LRU": victim=min(lib,key=lambda x:(x["uses"],x["age"]))
        elif policy=="LFU": victim=min(lib,key=lambda x:(x["uses"],x["age"]))
        else: victim=lib[-1]
        lib.remove(victim)
def run_seed(seed,tasks_per_gen=300,out=None):
    rng=random.Random(seed); pool=uniq_pairs(); rng.shuffle(pool)
    universe=pool[:56]; base=[dict(x) for x in universe[:8]]
    new=universe[8:]; distract=[x for x in pool[56:]]
    probe=[(universe[rng.randrange(56)]["table"],universe[rng.randrange(56)]["table"],universe[rng.randrange(56)]["table"]) for _ in range(128)]
    rows=[]; t0=time.time(); libs={}; clocks={a:0 for a in ARMS}; used_new={a:0 for a in ARMS}
    for cap in CAPS:
        for arm in ARMS:
            libs[(cap,arm)]=[dict(x) for x in base]; clocks[(cap,arm)]=0; used_new[(cap,arm)]=0
            lib=libs[(cap,arm)]
            for gen in range(5):
                if gen>=1:
                    props=[]
                    for k in range(12):
                        if used_new[(cap,arm)] < len(new):
                            props.append(dict(new[used_new[(cap,arm)]])); used_new[(cap,arm)]+=1
                        else: props.append(dict(new[-1]))
                    for k in range(12):
                        props.append(dict(distract[rng.randrange(len(distract))]))
                    rng.shuffle(props)
                    for item in props:
                        clocks[(cap,arm)]+=1
                        if arm=="GROW" or arm in ("LRU","LFU"):
                            add(lib,item,cap,arm,clocks[(cap,arm)])
                        elif arm=="ADMIT":
                            before=probe_slots(lib,probe)
                            trial=lib+[dict(item)]
                            gain=probe_slots(trial,probe)-before
                            if gain>=2: add(lib,item,cap,arm,clocks[(cap,arm)])
                        # FROZEN: no adds
                # tasks
                for tid in range(tasks_per_gen):
                    if gen==0:
                        ch=[rng.choice(base)["table"]]
                    else:
                        ch=[universe[rng.randrange(56)]["table"] for _ in range(3)]
                    have={x["table"] for x in lib}
                    ok=all(c in have for c in ch)
                    rows.append({"seed":seed,"capacity":cap,"arm":arm,"generation":gen,"task_id":tid,"solved":ok,
                                 "library":len(lib),"true_items":sum(1 for x in lib if x["table"] in {u["table"] for u in universe})})
                    if ok:
                        for x in lib:
                            if x["table"] in ch: x["uses"]+=1
    rep=summarise(rows,seed,time.time()-t0)
    if out:
        Path(out).write_text("\n".join(json.dumps(r) for r in rows)+"\n")
        Path(out).with_name("report.json").write_text(json.dumps(rep,indent=1))
    return rows,rep
def summarise(rows,seed,secs):
    from collections import defaultdict
    agg=defaultdict(lambda:{"n":0,"s":0,"lib":0,"true":0})
    for r in rows:
        k=(r["capacity"],r["arm"],r["generation"]); a=agg[k]; a["n"]+=1; a["s"]+=r["solved"]
        a["lib"]+=r["library"]; a["true"]+=r["true_items"]
    rates={}
    for cap in CAPS:
        for arm in ARMS:
            rates.setdefault(str(cap),{})[arm]=round(agg[(cap,arm,4)]["s"]/agg[(cap,arm,4)]["n"],4)
    items={str(cap):{arm:round(agg[(cap,arm,4)]["lib"]/agg[(cap,arm,4)]["n"],1) for arm in ARMS} for cap in CAPS}
    true_items={str(cap):{arm:round(agg[(cap,arm,4)]["true"]/agg[(cap,arm,4)]["n"],1) for arm in ARMS} for cap in CAPS}
    h={
     "H1_capacity_monotone": rates["128"]["GROW"]-rates["8"]["GROW"]>=0.5,
     "H2_blind_growth_ceiling": rates["128"]["GROW"]>=0.95,
     "H3_curation_at_64": rates["64"]["ADMIT"]-rates["64"]["GROW"]>=0.10,
     "H4_admission_ceiling": rates["64"]["ADMIT"]>=0.95,
     "H5_frozen_stale": rates["64"]["FROZEN"]<=0.05,
     "H6_admission_compresses": items["128"]["ADMIT"]<items["128"]["GROW"] and rates["128"]["ADMIT"]>=0.95,
    }
    return {"schema":"cain42.rsi.capacity.report.v1","seed":seed,"seconds":round(secs,2),"rows":len(rows),
            "rates":rates,"items":items,"true_items":true_items,"hypotheses":h}
if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--seed",type=int,default=101); ap.add_argument("--tasks",type=int,default=300); ap.add_argument("--out",default=None)
    a=ap.parse_args(); rows,rep=run_seed(a.seed,a.tasks,a.out); print(json.dumps(rep,indent=1))
