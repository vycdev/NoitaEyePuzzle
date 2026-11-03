"""Frozen cohorts, procedural sealing, admission and owner-gate grading."""
from m65_common import *
from m65_models import *
from m65_source import packet
from m65_search import solve,compare,independent_encrypt
from m65_nulls import null904
from m65_verify import certcheck,provenance

def files():return{str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m65_*'))if p.is_file()and p.name not in ['m65_close.py','m65_ledger.py','m65_delivery.py']}
def freeze(kind,models,books,base,pilot):
 clock(kind.lower()+'_before_freeze');fr=dict(kind=kind,models=models,books=books,pilot=pilot,source_seed=base,key_seed=base+10000,null_seed=base+20000,seed_rule='base+100*model index in frozen phase list+case; no resampling',files=files(),binary_sha256=sha(G/'census963.dylib'),null_binary_sha256=sha(G/'null956.dylib'),source_sha256=sha(R/'SOURCES.json'),domain={m:domain(m)for m in models},framing=dict(lengths=L,opening_forks=TREE,copies='18 shifted34-character pairs'),solver='Exhaustive full finite domain; independent reversed forward-deck enumeration shares frozen model tables.900 seconds per production/recount call,10000 legal key cap means INCOMPLETE. Unchanged917/953 A27v3 and T-only books11/84, descending4gram then numeric key; no crib, source lookup or prefix language pruning.',lm_sha256=sha(G/'lm27.npy'),readability_sha256=sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md'),success='2/2 pilot or >=3/4 gate plants >=98% positional plaintext; every difference certified by a complete alternative legal key reencrypting all ciphertext exactly. Every recovered key reencrypts exactly; unique plaintext requires exact recovery. Every null zero legal keys. No caps. Pilot every null depth vector must have at least one shortened component (953 fresh-cohort correction).',null_law='Unchanged904/759 block-preserving null with detector spans and additional18 synthetic planted pairs/borders. Histograms,exact opening forks,no doubles,common block relabelling,nonidentity independently certified before search. Eye law uses detector only.',seal='All outputs across phase sealed before answer grading. Separate input and answer paths; same-executor procedural separation, no OS/human blinding claim.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_generation=True)
 write(R/f'{kind}_FREEZE.json',fr)
 if not pilot:
  for m in models:(R/f'GATE963_{m}.md').write_text('# Marathon65 '+m+' owner gate\n\n'+json.dumps(fr,indent=2)+'\n')
 return fr

def admission(phase,models,calls):
 costs={r['model']:r['seconds']for r in read(R/'COST.json')['rows']};rows=[];reserved=0;h3reserve=0
 for m in models:
  per=max(.1,costs[m])*2;forecast=per*calls;h3=ROOT/'results/h3_a27_963_20261103';h3reserve=0 if any((h3/n).exists()for n in ['SUMMARY.json','DEFERRED_H3.json','CONTROLLER_ERROR.json'])else max(0,5400-(sum(json.loads(s)['seconds']for s in (h3/'MACHINE.jsonl').read_text().splitlines())if(h3/'MACHINE.jsonl').exists()else 0));ok=used()+reserved+forecast+1200+h3reserve<14400
  rows.append(dict(model=m,admitted=ok,label='ADMITTED'if ok else'TOO_BIG',seconds_per_call_forecast=per,reserved_seconds=forecast if ok else 0));reserved+=forecast if ok else 0
 previous=read(R/'ADMISSION963.json')if(R/'ADMISSION963.json').exists()else dict(history=[])
 previous['history'].append(dict(phase=phase,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cells=rows,spent=used(),reserved_seconds=reserved,remaining_seconds=14400-used()-reserved,close_reserve=1200,h3_future_reserve=h3reserve));previous.update(budget_seconds=14400,rolling=True,released_previous_reservations=True,planning_rule='An INCOMPLETE with more than half of budget unused is a planning error.');write(R/'ADMISSION963.json',previous)
 return[r['model']for r in rows if r['admitted']]
def release(phase):
 a=read(R/'ADMISSION963.json');a['history'].append(dict(phase=phase+'_RELEASE',spent=used(),released=True,remaining_seconds=14400-used()));write(R/'ADMISSION963.json',a)
def prepare(kind,fr):
 labels=[];commit=[];certs=[]
 for mi,m in enumerate(fr['models']):
  for i,bid in enumerate(fr['books']):
   name=f'{kind}_{m}_{i}';off=100*mi+i;key=drawkey(m,fr['key_seed']+off);src=packet(m,bid,fr['source_seed']+off,key);ct=encode(m,key,src['plaintext']);validate_framing(ct);assert independent_encrypt(m,key,src['plaintext'])==ct;assert provenance(src)==1027
   null,cert=null904(ct,fr['null_seed']+off,src['pairs']);assert null is not None,('NULL_BUILD_BLOCKED',name,cert);nsp=certcheck(ct,null,cert,src['pairs']);write(G/'answers'/f'{name}.json',dict(key=key,source=src))
   for suffix,cipher in[('',ct),('_NULL',null)]:
    label=name+suffix;write(G/'inputs'/f'{label}.json',dict(model=m,ciphertext=cipher));labels.append(label)
   certs.append(dict(label=name,certificate=cert,independent_spans=nsp));commit.append(dict(label=name,input_sha256=sha(G/'inputs'/f'{name}.json'),null_sha256=sha(G/'inputs'/f'{name}_NULL.json'),answer_sha256=sha(G/'answers'/f'{name}.json')))
 write(R/f'{kind}_INPUT_COMMITMENT.json',dict(rows=commit,before_search=True));write(R/f'{kind}_NULL_CERTIFICATES.json',dict(rows=certs,before_search=True));return labels
def calls(kind,labels):
 seals=[]
 for name in labels:
  path=G/'outputs'/f'{name}.json';assert not path.exists();out=solve(read(G/'inputs'/f'{name}.json'));write(path,out);seals.append(dict(label=name,sha256=sha(path)));clock(kind.lower()+'_call_checkpoint',label=name,legal=out['legal'])
 write(R/f'{kind}_OUTPUT_SEAL.json',dict(rows=seals,all_outputs_before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
def grade(kind,fr):
 for r in read(R/f'{kind}_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{r["label"]}.json')==r['sha256']
 rows=[];audits=[];equiv=[]
 for m in fr['models']:
  cases=[]
  for i,bid in enumerate(fr['books']):
   name=f'{kind}_{m}_{i}';inp=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json');no=read(G/'outputs'/f'{name}_NULL.json');ans=read(G/'answers'/f'{name}.json')
   for suffix,o in[('',out),('_NULL',no)]:audits.append(dict(input_label=name+suffix,**compare(read(G/'inputs'/f'{name+suffix}.json'),o)))
   sel=out['candidates'][out['selected']]if out['selected']is not None else None;correct=0;residual=[];cert=False;den=1027
   if sel:
    for b,(a,z)in enumerate(zip(ans['source']['plaintext'],sel['plaintext'])):
     for j in range(max(len(a),len(z))):
      x=a[j]if j<len(a)else None;y=z[j]if j<len(z)else None
      if x==y:correct+=1
      else:residual.append([b,j,x,y])
    assert independent_encrypt(m,ans['key'],ans['source']['plaintext'])==inp['ciphertext'];assert independent_encrypt(m,sel['key'],sel['plaintext'])==inp['ciphertext'];cert=True
    equiv.append(dict(label=name,planted_key=ans['key'],selected_key=sel['key'],correct=correct,denominator=den,residual=residual,full_legal_alternative_reencrypts=True,ciphertext_sha256=digest(inp['ciphertext'])))
   unique=len({digest(c['plaintext'])for c in out['candidates']})==1;qual=bool(sel and correct/den>=.98 and cert and(not unique or not residual)and out['status']=='EXHAUSTIVE');discr=any(x<n for x,n in zip(no['depths'],L));null_ok=no['status']=='EXHAUSTIVE'and no['legal']==0
   cases.append(dict(case=i,book=bid,correct=correct,denominator=den,fraction=correct/den,qualifies=qual,exact=bool(sel and not residual),residual_count=len(residual),unique_plaintext=unique,legal=out['legal'],admitted=len(out['accepted_indices']),null_legal=no['legal'],null_ok=null_ok,plant_depths=out['depths'],null_depths=no['depths'],discriminates=discr,caps=int(out['status']!='EXHAUSTIVE')+int(no['status']!='EXHAUSTIVE')))
  count=sum(c['qualifies']for c in cases);ok=count>=(2 if fr['pilot']else 3)and all(c['null_ok']and not c['caps']for c in cases)and(not fr['pilot']or all(c['discriminates']for c in cases));label=('PILOT_RECOVERS'if ok else'PILOT_FAILS')if fr['pilot']else('GATE_PASSES'if ok else'GATE_FAILS');rows.append(dict(model=m,label=label,plant_passes=count,cases=cases));clock(kind.lower()+'_model_checkpoint',model=m,label=label)
 write(R/f'{kind}_RESULTS.json',dict(rows=rows));write(R/f'{kind}_RECOUNTS.json',dict(rows=audits));write(R/f'{kind}_EQUIVALENCE_CERTIFICATES.json',dict(rows=equiv));return rows
def pilot():
 clock('pilot_before');models=[r['model']for r in read(R/'COST.json')['rows']if r['label']=='COST_READY'];models=admission('PILOT',models,75);fr=freeze('PILOT',models,read(R/'SOURCES.json')['stages']['pilot'],963400000,True);labels=prepare('PILOT',fr);calls('PILOT',labels);grade('PILOT',fr);release('PILOT');clock('stage2_pilot_checkpoint')
def gates():
 clock('stage3_before');models=read(R/'INEQUIVALENCE.json')['eligible'];power={r['model']for r in read(R/'PILOT_RESULTS.json')['rows']if r['label']=='PILOT_RECOVERS'};cost={r['model']:r['seconds']for r in read(R/'COST.json')['rows']};models=sorted([m for m in models if m in power],key=lambda m:(cost[m],IDS.index(m)));models=admission('GATE',models,50);fr=freeze('GATE',models,read(R/'SOURCES.json')['stages']['gate'],963200000,False);labels=prepare('GATE',fr);calls('GATE',labels);grade('GATE',fr);release('GATE');clock('stage3_checkpoint')
if __name__=='__main__':
 t=time.monotonic();before=used()
 try:globals()[sys.argv[1]]()
 finally:charge(sys.argv[1]+'_overhead',max(0,time.monotonic()-t-(used()-before)))
