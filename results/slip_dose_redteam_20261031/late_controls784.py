print('784_LATE_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
from decision784 import *
refresh_runtime();saved={};counts=Counter();checks=[]
for line in (OLD/'main/rows.jsonl').open():
    r=json.loads(line)
    if r['id'] in ['TWS_SB3L','R63_SB3L','K0_F1L'] and counts[r['id'],r['language']]<4:
        saved[r['trial'],r['id']]=r;counts[r['id'],r['language']]+=1
for line in (OLD/'main/packets.jsonl').open():
    p=json.loads(line);k=p['trial'],p['id']
    if k not in saved:continue
    r=measure(p);old=saved[k]
    fields=['S2','E8','bins','R','J','M','largest','n5','MF','CMm5','CMm','CM','CM5F','RUN5','FS5','Omega','gap_counts','closures_m','LATE4','LATE5']
    assert all(r[f]==old[f] for f in fields),(k,{f:(r[f],old[f]) for f in fields if r[f]!=old[f]})
    checks.append(dict(trial=k[0],id=k[1],language=p['language'],object_hash=digest(p),fields=fields))
write(D/'LATE_FULL_ADAPTER_CONTROL.json',{'utc':utc(),'status':'LATE_CONTROL_NO_VERDICT_RESCUE','all_pass':True,'blocks':checks,'repair':'Only io768 library locator changed; frozen 751/759/770 native bytes shared by original 780 and new run. Full integrated H.measure agrees on 24 balanced saved packets.'})
rec=read(D/'SAVED_RECOUNT.json');gs=rec['groups'];gap={}
for a in ['TWS_SB3L','TW_SB3L','R63_SB3L','K0_F1L','TWS_SB3L_NULL']:
    x=gs[a]['gap_placements'][0];gap[a]={'count_le5':x['le'],'n':x['n'],'lower_tail_add_one':x['lower_tail_add_one'],'Bonferroni11_lower':x['bonferroni11_lower'],'Bonferroni11_two_sided':min(1,2*x['bonferroni11_lower'])}
write(D/'GAP2_SELECTION_CORRECTION.json',{'utc':utc(),'target':5,'placements':gap,'interpretation':'Zero q6 blocks at or below5 is a finite conditional tail, not impossibility. The matched null does not reject chance after11-gap selection correction. K0 is also compatible. A q6-specific mismatch is not a universal chance anomaly.','historical_ledger':'735-eye already committed gap2=5 and all11 gap counts. 730 examined selected gap4 and its maximum, not a q6 bank that had not yet been built. The current q6 comparison is new conditional synthetic evidence, not new Eye data.','provenance':'notes/IDEAS.md rows735-eye and gap-four selection; notes/GAP_PARITY_SIGNATURE_20261030.md; no raw Eye read'})
checkpoint('late_adapter_and_gap',status='LATE_CONTROL',blocks=len(checks))
