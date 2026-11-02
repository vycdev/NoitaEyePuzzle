from readability917 import *
from adversaries917 import packet
checkpoint('stage1_calibration_before');t=time.monotonic();assert sha(R/'DESIGN_V3.md');rows=[];K=['NATURAL','NONE','WORD_SALAD','DICTIONARY','REFRAIN','NUMBERS']
with (G/'calibration.jsonl').open('w') as out:
 for A in [27,30]:
  for kind in K:
   for i in range(384):
    pt,seed=packet(A,kind,i,'C');f=features_v3(pt,A);r=dict(A=A,kind=kind,index=i,seed=seed,plaintext_hash=digest(pt),features=f);rows.append(r);out.write(canon(dict(**r,plaintext=pt))+'\n')
   print('C',A,kind,round(time.monotonic()-t,2),flush=True)
opts={};rules={}
for A in [27,30]:
 natural=[r['features'] for r in rows if r['A']==A and r['kind']=='NATURAL'];aa=[r for r in rows if r['A']==A];tr=max(f['repeat_trigram_fraction'] for f in natural)+.05;asc=min(1.,max(f['ascending_pair_fraction'] for f in natural)+.10);rr=[]
 for alpha in ALPHAS:
  for margin in [0.,.1,.25,.5]:
   rule=dict(alpha=alpha,llr_floor=min(f['llr'][str(alpha)] for f in natural)-margin,repeat_ceiling=tr,ascending_ceiling=asc,safety_margin=margin)
   counts={k:sum(accepts_v3(r['features'],rule,A) for r in aa if r['kind']==k) for k in K};rr.append(dict(rule=rule,accepted=counts))
 chosen=min(rr,key=lambda r:(sum(r['accepted'][k] for k in K if k!='NATURAL'),384-r['accepted']['NATURAL'],-r['rule']['safety_margin'],ALPHAS.index(r['rule']['alpha'])));rules[str(A)]=chosen['rule'];opts[str(A)]=rr
write(R/'CALIBRATION.json',dict(rules=rules,candidates=opts,rows=rows,seconds=time.monotonic()-t,design_sha256=sha(R/'DESIGN_V3.md')))
text='# Frozen READABILITY_V3 — step917\n\n'+(R/'DESIGN_V3.md').read_text()+'\n## Frozen calibrated rules\n\n'+json.dumps(dict(base904=BASE,word_order=rules),indent=2,sort_keys=True)+'\n\nFinal acceptance only; unchanged904 pruning. No H/P scored at this freeze.\n'
(R/'READABILITY_V3.md').write_text(text)
write(R/'READABILITY_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),rules=rules,rule_sha256=sha(R/'READABILITY_V3.md'),source_pins={n:sha(R/n) for n in ['DESIGN_V3.md','readability917.py','adversaries917.py','calibrate917.py','source917.py','salad917.py','filler917.py','CALIBRATION.json']},heldout_and_validation_scored=False))
charge('stage1_calibration',time.monotonic()-t);checkpoint('stage1_calibration_complete',rules=rules)
