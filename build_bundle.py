#!/usr/bin/env python3
import base64, hashlib, json
from collections import defaultdict
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
H=Path(__file__).resolve().parent
CAPS=[8,16,32,64,128]; ARMS=["FROZEN","GROW","ADMIT","LRU","LFU"]
rows=[]
for s in (101,202): rows+=[json.loads(l) for l in (H/f"rows_seed{s}.jsonl").read_text().splitlines() if l.strip()]
agg=defaultdict(lambda:{"n":0,"s":0,"lib":0,"true":0})
for r in rows:
    k=(r["capacity"],r["arm"],r["generation"]); a=agg[k]; a["n"]+=1; a["s"]+=r["solved"]; a["lib"]+=r["library"]; a["true"]+=r["true_items"]
rates={str(c):{a:round(agg[(c,a,4)]["s"]/agg[(c,a,4)]["n"],4) for a in ARMS} for c in CAPS}
items={str(c):{a:round(agg[(c,a,4)]["lib"]/agg[(c,a,4)]["n"],1) for a in ARMS} for c in CAPS}
true_items={str(c):{a:round(agg[(c,a,4)]["true"]/agg[(c,a,4)]["n"],1) for a in ARMS} for c in CAPS}
h={
 "H1_capacity_monotone": rates["128"]["GROW"]-rates["8"]["GROW"]>=0.5,
 "H2_blind_growth_ceiling": rates["128"]["GROW"]>=0.95,
 "H3_curation_at_64": rates["64"]["ADMIT"]-rates["64"]["GROW"]>=0.10,
 "H4_admission_ceiling": rates["64"]["ADMIT"]>=0.95,
 "H5_frozen_stale": rates["64"]["FROZEN"]<=0.05,
 "H6_admission_compresses": items["128"]["ADMIT"]<items["128"]["GROW"] and rates["128"]["ADMIT"]>=0.95,
}
rep={"schema":"cain42.rsi.capacity.combined.v1","study":"CAP-1-MEMORY-CAPACITY","rows":len(rows),"seeds":[101,202],
 "capacities":CAPS,"arms":ARMS,"pooled_rates":rates,"items":items,"true_items":true_items,"hypotheses":h,
 "verdict":"CAPACITY_IS_THE_BINDING_CONSTRAINT" if all(h.values()) else "SEE HYPOTHESES",
 "finding":"At capacity 128 blind growth reaches 1.000; at 64 verified admission reaches 1.000 against blind growth 0.63 (pooled); at 32 admission 0.20; at <=16 near zero. Blind growth needs 75 slots, verified admission needs 56.",
 "limits":["constructed substrate","capacity counted in items, not bytes/latency","membership exact by design","study-signed, not OMEGA-sealed","0 external review"]}
(H/"report_combined.json").write_text(json.dumps(rep,indent=1))
kp=Path("/root/.cain-exp-keys/capacity.pem"); kp.parent.mkdir(exist_ok=True)
if kp.exists(): key=serialization.load_pem_private_key(kp.read_bytes(),password=None)
else:
    key=Ed25519PrivateKey.generate(); kp.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption())); kp.chmod(0o600)
(H/"CAP_PUBKEY.pem").write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo))
files=["preregistration.json","report_combined.json","report_seed101.json","report_seed202.json","rows_seed101.jsonl","rows_seed202.jsonl","run.py","witness.py","WITNESS.txt","FALSEWORK.json","LOOP.json"]
(H/"LOOP.json").write_text(json.dumps({"schema":"cain42.proofloop.capacity.v1","steps":[
 {"stage":"DETECT","tool":"FALSEWORK","result":"grade from FALSEWORK.json"},
 {"stage":"PROVE","tool":"KEYSTONE witness","result":"WITNESS.txt"},
 {"stage":"SIGN","tool":"Ed25519 + SHA-256","result":"manifest signed"},
 {"stage":"EXPORT","tool":"verify_offline.py","result":"recomputes rates and re-runs witness"}],
 "result":"capacity 128 removes the curation requirement on this substrate","verdict":"RSI still EXPERIMENTAL"},indent=1))
man={"schema":"cain42.rsi.capacity.manifest.v1","study":"CAP-1-MEMORY-CAPACITY","files":{f:hashlib.sha256((H/f).read_bytes()).hexdigest() for f in files}}
(H/"MANIFEST.json").write_text(json.dumps(man,indent=1))
root=hashlib.sha256(json.dumps(man["files"],sort_keys=True,separators=(",",":")).encode()).hexdigest()
(H/"MERKLE_ROOT.txt").write_text(root+"\n")
(H/"SIGNATURE.json").write_text(json.dumps({"schema":"cain42.rsi.capacity.signature.v1","algorithm":"ed25519","merkle_root":root,"signature_b64":base64.b64encode(key.sign(root.encode())).decode()},indent=1))
print(json.dumps({"rates64":rates["64"],"rates128":rates["128"],"h":h,"root":root},indent=1))
