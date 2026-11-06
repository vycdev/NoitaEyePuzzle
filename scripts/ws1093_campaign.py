"""Fresh, separately sealed Noita puzzle gates; unchanged source and null laws."""
from ws1093_select import *
import urllib.request, unicodedata, ctypes
import numpy as np
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/m87_1091_source.py',{'base_source','source_join','structural','measures','facts','build_detectors'},globals())
defs(ROOT/'scripts/m87_1091_campaign.py',{'exclusion'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
_kernel=make_null
def make_null(m,parent,seed,truth=None):
 child,cert=_kernel(m,parent,seed,truth);cert.pop('all83parent_resets_excluded',None)
 cert['parent_plaintext_all_namings_excluded']=truth is not None and cert['parent_plaintext_exclusion'] is not None
 return child,cert
def sources(name):
 clock('stage2_sources_before',recipe=name);eligible=read(R/'ADVANCE1093.json')['advancing'];slot=eligible.index(name);res=read(R/'RESERVATIONS1093.json');inv=read(G/'freshness_1093_inventory.json');old=set(inv['hashes']);selected=[];rejected=[]
 for bid in res['reserved_ids'][80*slot:80*slot+80]:
  assert bid not in inv['ids'] and bid not in res['selector_training_ids']
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Source hash collision'
   selected.append(b);print('SOURCE',name,bid,b['title'].replace('\n',' '),flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,repr(e),flush=True)
  write(R/f'{name}_SOURCE1093.json',dict(before_plants=True,slot=slot,books=selected,used_ids=[b['book'] for b in selected],rejected=rejected))
 assert len(selected)==4,'Frozen80candidate source pool exhausted'
 write(R/f'{name}_SOURCE1093.json',dict(before_plants=True,slot=slot,books=selected,used_ids=[b['book'] for b in selected],rejected=rejected))
 res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in selected});write(R/'RESERVATIONS1093.json',res)
 checkpoint(name+' reserve four disjoint prose sources before plants');return selected
def prepare(name):
 clock('stage2_prepare_before',recipe=name);pushed(R/'SELECT_FREEZE1093.json');f=read(R/'SELECT_FREEZE1093.json');m=recipe(name);books=sources(name);build_detectors();cases=[]
 prior_keys={c['naming_sha256'] for p in OLD.glob('*_INPUT_SEAL1091.json') for c in read(p).get('cases',[]) if 'naming_sha256' in c}
 for k,b in enumerate(books):
  seed=f['gate_seeds'][name]+k;pt,prov,copies=source_join(seed,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(seed+3000).shuffle(sig);kh=hashlib.sha256(canon(sig).encode()).hexdigest();assert kh not in prior_keys;prior_keys.add(kh)
  ct=encode(m,pt,sig);child,cert=make_null(m,ct,seed+1000,truth=pt);ms,hits=measures(ct,copies);checks=facts(ms)
  ip=G/f'inputs/{name}_plant{k}.json';ap=G/f'answers/{name}_{k}.json';np_=G/f'inputs/{name}_null{k}.json';cp=R/f'{name}_NULLCERT{k}_1093.json'
  write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,naming=sig,book=b['book'],provenance=prov));write(np_,dict(ciphertext=child));write(cp,cert)
  cases.append(dict(i=k,seed=seed,book=b['book'],naming_sha256=kh,plant=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=ms,fact_checks=checks,facts_pass=all(checks.values())))
 write(R/f'{name}_INPUT_SEAL1093.json',dict(recipe=name,cases=cases,before_solving=True,source=pin(R/f'{name}_SOURCE1093.json')))
 clock('stage2_inputs_complete',recipe=name,facts_pass=[r['facts_pass'] for r in cases]);checkpoint(name+' seal fresh gate inputs and strict nulls before solving')
def solve(m,ct,label):
 clock('call_before',label=label,recipe=m['name'],cap_seconds=120)
 ip=G/f'inputs/{label}_call.json';op=G/f'outputs/{label}.json';write(ip,dict(recipe=m,ciphertext=ct))
 obj=census(m,ct,120,65536);write(op,obj)
 call=dict(label=label,recipe=m['name'],status=obj['status'],classes=obj['classes'],seconds=obj['seconds'],cap_seconds=120,class_cap=65536,input=pin(ip),output=pin(op))
 with (G/'calls1093.jsonl').open('a') as f:f.write(canon(call)+'\n')
 print('CALL',label,obj['status'],obj['classes'],round(obj['seconds'],6),flush=True);return obj,call
def run(name):
 clock('stage2_run_before',recipe=name);ip=R/f'{name}_INPUT_SEAL1093.json';pushed(ip);calls=[];m=recipe(name)
 for row in read(ip)['cases']:
  for kind in ['plant','null']:
   label=f'{name}_gate_{kind}{row["i"]}';ct=read(ROOT/row[kind]['path'])['ciphertext'];obj,call=solve(m,ct,label);sel,_=ranked(obj,label);calls.append(dict(i=row['i'],kind=kind,call=call,selection=sel))
 write(R/f'{name}_OUTPUT_SEAL1093.json',dict(recipe=name,calls=calls,before_grading=True,answers_not_opened_by_solver=True))
 clock('stage2_outputs_complete',recipe=name);checkpoint(name+' seal complete gate outputs and English selections before answers')
def grade(name):
 clock('stage2_grade_before',recipe=name);p=R/f'{name}_OUTPUT_SEAL1093.json';pushed(p);outs=read(p)['calls'];rows=[];m=recipe(name)
 for case in read(R/f'{name}_INPUT_SEAL1093.json')['cases']:
  k=case['i'];pc=next(x for x in outs if x['i']==k and x['kind']=='plant');nc=next(x for x in outs if x['i']==k and x['kind']=='null');obj=read(ROOT/pc['call']['output']['path']);no=read(ROOT/nc['call']['output']['path']);ans=read(ROOT/case['answer']['path']);truth=ans['plaintext'];ct=read(ROOT/case['plant']['path'])['ciphertext'];T=physical(m,ct);replay_witness(m,ct,dict(text=truth,naming=ans['naming']),T)
  w=read(ROOT/pc['selection']['selected']['path'])['selected'] if pc['selection']['status']=='SELECTED' else None
  correct=sum(a==b for x,y in zip(truth,w['text']) for a,b in zip(x,y)) if w else 0
  complete=obj['status']=='COMPLETE';true_present=any(z['text']==truth for z in obj['witnesses']);certified=complete and true_present and w is not None
  if w:replay_witness(m,ct,w,T)
  silent=no['status']=='COMPLETE' and not no['witnesses'];success=certified and correct>=1007 and (obj['classes']!=1 or correct==1027) and case['facts_pass']
  rank=None;gap=None
  if complete and w:
   idx=next(i for i,z in enumerate(obj['witnesses']) if z['text']==truth);tr=next(z for z in read(ROOT/pc['selection']['ranks']['path']) if z['index']==idx);rank=tr['rank'];gap=pc['selection']['score']-tr['score']
  rows.append(dict(case=k,book=case['book'],classes=obj['classes'] if complete else None,emitted_classes=obj['classes'],complete=complete,correct=correct,total=1027,plant_rank=rank,gap_top_minus_plant=gap,residuals_certified=certified,exact9body_reencryption=bool(w),source_facts_pass=case['facts_pass'],success=bool(success),null_status=no['status'],null_classes=no['classes'],null_silent=silent,status='PASS' if success else 'FAIL' if complete else 'UNRESOLVED'))
 successes=sum(r['success'] for r in rows);nf=sum(not r['null_silent'] for r in rows);passed=successes>=3 and nf==0
 write(R/f'{name}_GRADE1093.json',dict(recipe=name,rows=rows,successes=successes,null_failures=nf,passed=passed,verdict='PASS' if passed else 'GATE_FAIL',output_seal=pin(p)))
 clock('stage2_recipe_complete',recipe=name,passed=passed,successes=successes,correct=[r['correct'] for r in rows]);checkpoint(name+f' fresh owner gate {successes}/4 and {nf} null failures')
def all_gates():
 clock('stage2_before');names=read(R/'ADVANCE1093.json')['advancing']
 for name in names:
  for action in ['prepare','run','grade']:subprocess.run([PY,'-B',str(Path(__file__)),action,name],cwd=ROOT,check=True)
 write(R/'GATES1093.json',dict(rows=[read(R/f'{n}_GRADE1093.json') for n in names],gated=[n for n in names if read(R/f'{n}_GRADE1093.json')['passed']],no_gate_credit_from_retro=True))
 clock('stage2_complete',gated=read(R/'GATES1093.json')['gated']);checkpoint('fresh owner gate stage complete')
if __name__=='__main__':
 if sys.argv[1]=='all':all_gates()
 else:globals()[sys.argv[1]](sys.argv[2])
