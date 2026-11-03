"""Only Stage5 owns Eye array access; every geometry has a single no-rerun guard."""
from cwg956_campaign import *
import numpy as np

def freeze_eye():
 clock('stage5_freeze_before');gates=read(R/'GATE_RESULTS.json')['rows'];models=[m for m in IDS if any(x['model']==m and x['label']=='GATE_PASSES'for x in gates)]
 fr=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),models=models,domain={m:domain(m)for m in models},eye_calls_each=1,control_nulls_each=4,control_seed='956900000+4*j+i, j=frozen passing model index,i0..3',control_rule='Build and independently certify all4 before any Eye search for that geometry; search and independently recount all4; every null0keys or geometry NULL_ACCEPTS and no Eye search.',packet=read(R/'PINS.json')['packet_path'],packet_sha256=read(R/'PINS.json')['packet_sha256'],solver='Exact gate-frozen census, scorer, selection and caps; no partial/wrong opening/source lookup. Per-body depths from same census.',family=read(R/'FAMILY_DEPTH.json'),family_sha256=sha(R/'FAMILY_DEPTH.json'),files=files(),binaries={p.name:sha(p)for p in [G/'census956.dylib',G/'null956.dylib']},stop='Any legal Eye key, regardless of scorer, EYE_CANDIDATE; quote complete plaintext; stop all new research work.',gate_receipt_sha256=sha(R/'GATE_RESULTS.json'),prior_exposure='All-nine published geometry/opening/copy facts and prior953/955 depth used; no independent holdout claim.',before_eye_access=True)
 write(R/'EYE_FREEZE.json',fr);(R/'EYE_RUN956.md').write_text('# Step956 conditional single Eye runs\n\n'+json.dumps(fr,indent=2)+'\n\nThis file and FAMILY_DEPTH.json must be committed and pushed before reading the authenticated933 cache. No earlier Eye runner is executed.\n');clock('stage5_freeze_checkpoint')

def custody(fr):
 for p in [R/'EYE_RUN956.md',R/'FAMILY_DEPTH.json',R/'EYE_FREEZE.json']:
  rel=str(p.relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel])==p.read_bytes(),('FREEZE_NOT_PUSHED',rel)
 for path,h in fr['files'].items():assert sha(ROOT/path)==h,('FROZEN_SCRIPT_CHANGED',path)
 for name,h in fr['binaries'].items():assert sha(G/name)==h

def call(label,inp):
 p=G/'outputs'/f'{label}.json';assert not p.exists(),('NO_RERUN',label);write(G/'inputs'/f'{label}.json',inp);out=solve(inp);write(p,out);audit=compare(inp,out);return out,audit,dict(label=label,sha256=sha(p))

def eyes():
 clock('stage5_before_eye_access');fr=read(R/'EYE_FREEZE.json');custody(fr);assert not(R/'EYE_CACHE_READ.json').exists();data=(ROOT/fr['packet']).read_bytes();assert hashlib.sha256(data).hexdigest()==fr['packet_sha256'];obj=json.loads(data);parent=obj['ciphertext'];validate_framing(parent);write(G/'inputs/EYE_PARENT.json',dict(ciphertext=parent));write(R/'EYE_CACHE_READ.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),packet_sha256=hashlib.sha256(data).hexdigest(),source='Existing authenticated933 cache; no new raw read.'))
 rows=[]
 for j,m in enumerate(fr['models']):
  clock('eye_before_geometry',model=m);assert not(R/f'EYE_{m}_STARTED.json').exists();write(R/f'EYE_{m}_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),one_call_only=True));certs=[];nullinputs=[];seals=[]
  for i in range(4):
   null,cert=null904(parent,956900000+4*j+i);assert null is not None;spans=certcheck(parent,null,cert);certs.append(dict(case=i,certificate=cert,independent_spans=spans));nullinputs.append(dict(model=m,ciphertext=null))
  write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs,all4_built_certified_before_any_eye_search=True));nullrows=[]
  for i,inp in enumerate(nullinputs):
   no,na,seal=call(f'EYE_{m}_NULL{i}',inp);seals.append(seal);nullrows.append(dict(case=i,legal=no['legal'],admitted=len(no['accepted_indices']),depths=no['depths'],audit=na))
  write(R/f'EYE_{m}_NULL_RESULTS.json',dict(rows=nullrows))
  if any(n['legal']for n in nullrows):
   rows.append(dict(model=m,label='NULL_ACCEPTS',eye_calls=0,nulls=nullrows));write(R/'EYE_RESULTS.json',dict(rows=rows));continue
  eo,ea,seal=call(f'EYE_{m}',dict(model=m,ciphertext=parent));seals.append(seal);write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(rows=seals));row=dict(model=m,label='EYE_CANDIDATE'if eo['legal']else'EYE_EMPTY',eye_calls=1,legal=eo['legal'],admitted=len(eo['accepted_indices']),depths=eo['depths'],sum_depth=sum(eo['depths']),audit=ea,nulls=nullrows);rows.append(row);write(R/'EYE_RESULTS.json',dict(rows=rows));write(R/f'EYE_{m}_RESULT.json',row)
  if eo['legal']:
   text='# EYE_CANDIDATE '+m+'\n\n'
   for c in eo['candidates']:text+='Key '+str(c['key'])+'\n\n'+'\n\n'.join(c['plaintext'])+'\n\n'
   (R/f'EYE_{m}_CANDIDATES.md').write_text(text);write(R/'STOP_CANDIDATE.json',dict(model=m,stop_new_work=True));return
  clock('eye_geometry_checkpoint',model=m,label=row['label'])

def placements():
 clock('family_placements_before');assert not(R/'STOP_CANDIDATE.json').exists();fr=read(R/'FAMILY_DEPTH.json');parent=read(G/'inputs/EYE_PARENT.json')['ciphertext'];eyes=read(R/'EYE_RESULTS.json')['rows'];rows=[];certs=[];seals=[]
 for er in eyes:
  if er['label']!='EYE_EMPTY':continue
  m=er['model'];gi=IDS.index(m);sets={}
  for kind,base in [('CAL',956800000),('HELD',956850000)]:
   vals=[]
   for i in range(32):
    clock('family_before_null',model=m,kind=kind,case=i);seed=base+100*gi+i;null,cert=null904(parent,seed);assert null is not None;spans=certcheck(parent,null,cert);label=f'FAMILY_{m}_{kind}{i}';certs.append(dict(label=label,certificate=cert,independent_spans=spans));out,audit,seal=call(label,dict(model=m,ciphertext=null));seals.append(seal);vals.append(dict(case=i,seed=seed,depths=out['depths'],primary=out['depths'][5],secondary=sum(out['depths']),legal=out['legal'],audit=audit))
   sets[kind]=vals;write(R/f'FAMILY_{m}_{kind}.json',dict(rows=vals));clock('family_set_checkpoint',model=m,kind=kind)
  primary=[v['primary']for v in sets['CAL']];secondary=[v['secondary']for v in sets['CAL']];p95=float(np.percentile(primary,95,method='linear'));s95=float(np.percentile(secondary,95,method='linear'));v=er['depths'][5];s=er['sum_depth'];rows.append(dict(model=m,early='KEEPS_G1_EARLY'if m=='BW'else'CHANGES_EARLY',depths=er['depths'],primary=v,secondary=s,null95=p95,null_max=max(primary),secondary_null95=s95,primary_upper=v>p95,secondary_upper=s>s95,primary_tail=(1+sum(x>=v for x in primary))/33,secondary_tail=(1+sum(x>=s for x in secondary))/33,calibration=sets['CAL'],heldout=sets['HELD']));write(R/'FAMILY_PLACEMENTS.json',dict(rows=rows))
 changed=[r for r in rows if r['early']=='CHANGES_EARLY'];upper=sum(r['primary_upper']for r in changed);t=max((r['primary']-r['null_max']for r in changed),default=None);ts=[max(r['heldout'][i]['primary']-r['null_max']for r in changed)for i in range(32)]if changed else[];p=(1+sum(x>=t for x in ts))/33 if t is not None else 1.;power=read(R/'POWER_RESULTS.json')['label']=='POWER_PASSES';label='FAMILY_TOO_WEAK'if not power else'FAMILY_DEEPER'if upper>=3 and p<=.05 else'FAMILY_LIKE_NULLS'
 write(R/'FAMILY_RESULT.json',dict(label=label,power_passes=power,changed_geometries=len(changed),primary_upper_count=upper,max_statistic=t,heldout_max_statistics=ts,max_stat_add_one_p=p,threshold=.05,placements_report_only=not power,rows=[{k:v for k,v in r.items()if k not in('calibration','heldout')}for r in rows]));write(R/'FAMILY_NULL_CERTIFICATES.json',dict(rows=certs));write(R/'FAMILY_OUTPUT_SEAL.json',dict(rows=seals));clock('family_placements_checkpoint',label=label)
if __name__=='__main__':account(sys.argv[1],globals()[sys.argv[1]])
