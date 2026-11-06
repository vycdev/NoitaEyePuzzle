"""Unsubmitted, resumable one-worker tick census; gate before any Eye selection.

This entry point never submits a scheduler request or inspects another job.
The owner/orchestrator must separately choose to run the frozen draft.
"""
from lt1105_science import *
from lt1105_independent import physical_word
J=G/'longjob'
_RUN_DEADLINE=None

def load_plan():
 p=R/'REQUEST_DRAFT_1105_READY.json';d=read(p);assert d['status']=='REQUEST_DRAFT_1105_READY' and not d['submitted']
 for x in d['execution_pins']:assert sha(ROOT/x['path'])==x['sha256'],x['path']
 return d

def selector():
 # Restore the exact1076table from any allowed clone, or deterministically
 # reconstruct it from its six public source books and pinned equations.
 meta=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json');dest=G/'selector27.bin'
 if not dest.exists():
  try:src=locate(meta['table']['path']);assert sha(src)==TABLE_SHA;dest.write_bytes(src.read_bytes())
  except FileNotFoundError:
   sg=J/'selector';sr=sg/'metadata';(sg/'books').mkdir(parents=True,exist_ok=True);sr.mkdir(parents=True,exist_ok=True)
   for row in meta['books']:
    b=row['book'];np_=sg/f'books/A27_{b}.txt'
    try:np_.write_bytes(locate(row['normalized']['path']).read_bytes())
    except FileNotFoundError:
     url=row.get('url',f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt');raw=urllib.request.urlopen(url,timeout=30).read().decode('utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end;normal=''.join(c for c in unicodedata.normalize('NFKD',raw[start.end():end.start()].lower()) if not unicodedata.combining(c));np_.write_text(' '.join(re.sub('[^a-z]+',' ',normal).split()))
    assert sha(np_)==row['normalized']['sha256'],'Public selector source differs from frozen normalization'
   write(sr/'SOURCES1076.json',dict(allocation=dict(training=meta['training_ids'])))
   ns=dict(globals(),G=sg,R=sr,ORDER=5,MASS=10.0,checkpoint=lambda *a,**k:None,clock=lambda *a,**k:None)
   defs(ROOT/'scripts/fs1076_selector.py',{'train'},ns);ns['train']();dest.write_bytes((sg/'selector27.bin').read_bytes())
 assert sha(dest)==TABLE_SHA
 binary=G/'score'
 if not binary.exists():subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(binary)],check=True)
 return dest

def source_books(plan):
 p=J/'SOURCE.json'
 if p.exists():return read(p)['books']
 ns=dict(globals());defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},ns);fetch=ns['fetch'];inv=read(G/'freshness_1105_inventory.json');old=set(inv['hashes']);selected=[];rejected=[]
 for bid in plan['reserved_source_ids']:
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Previously disclosed source hash';selected.append(b)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)))
 write(p,dict(books=selected,used_ids=[b['book'] for b in selected],rejected=rejected,before_plants=True));assert len(selected)==4,'Public source qualification exhausted frozen reservation pool'
 return selected

def prepare(plan):
 p=J/'INPUT_SEAL.json'
 if p.exists():return read(p)
 books=source_books(plan);members=read(ROOT/plan['open_members']['path']);assert members;selector();checkpoint('longjob seal four reserved public sources before fresh plants')
 ns=dict(globals());defs(ROOT/'scripts/m87_1091_source.py',{'base_source','source_join'},ns);source_join=ns['source_join'];build_detectors();rng=random.Random(plan['gate_member_seed']);chosen=[members[rng.randrange(len(members))] for _ in range(4)];cases=[]
 for i,(book,m) in enumerate(zip(books,chosen)):
  seed=plan['gate_source_seed']+i;pt,provenance,copies=source_join(seed,(ROOT/book['normalized']['path']).read_text());sig=list(range(83));random.Random(seed+3000).shuffle(sig);ct=encode(m,pt,sig);child,cert=make_null(m,ct,plan['gate_null_seeds'][i]);checks=invariant_facts(ct,0);ms,_=measures(ct,copies);transport=transport_facts(ms)
  ip=J/f'inputs/plant{i}.json';ap=J/f'answers/plant{i}.json';np_=J/f'inputs/null{i}.json';cp=J/f'inputs/null{i}_certificate.json';write(ip,dict(ciphertext=ct));write(ap,dict(text=pt,naming=sig,member=m,provenance=provenance,book=book['book']));write(np_,dict(ciphertext=child));write(cp,cert);cases.append(dict(i=i,plant=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),source_facts_pass=checks['pass'] and all(transport.values()),metrics=ms))
 write(p,dict(cases=cases,before_solving=True,freeze=pin(R/'REQUEST_DRAFT_1105_READY.json'),member_hidden=True));write(R/'LONGJOB_INPUT_SEAL1105.json',dict(input=pin(p),before_solving=True));checkpoint('longjob seal four fresh member-hidden inputs and strict nulls before solving');return read(p)

def call(m,ct,label,plan):
 if _RUN_DEADLINE is not None:assert time.monotonic()<_RUN_DEADLINE,'Frozen long-job40hbudget exhausted'
 p=J/f'calls/{label}_{m["name"]}.json'
 if p.exists():
  o=read(p);assert o['model']==m and o['packet_sha256']==hashlib.sha256(canon(ct).encode()).hexdigest();return o
 obj=census(m,ct,plan['census_cap_seconds'],plan['class_cap']);o=dict(model=m,packet_sha256=hashlib.sha256(canon(ct).encode()).hexdigest(),result=obj);write(p,o);return o

def sweep(ct,label,plan):
 members=read(ROOT/plan['open_members']['path']);union={};rows=[]
 for m in members:
  o=call(m,ct,label,plan)['result'];rows.append(dict(member=m['name'],status=o['status'],classes=o['classes'],seconds=o['seconds']))
  if o['status']=='COMPLETE':
   for w in o['witnesses']:
    v=dict(w,member=m);key=canon(w['text'])
    if key not in union or (v['naming'],m['name'])<(union[key]['naming'],union[key]['member']['name']):union[key]=v
 status='COMPLETE' if all(r['status']=='COMPLETE' for r in rows) else 'UNRESOLVED';obj=dict(status=status,witnesses=sorted(union.values(),key=lambda w:(w['text'],w['naming'],w['member']['name'])),classes=len(union));up=J/f'outputs/{label}_union.json';write(up,obj)
 ns=dict(globals(),TABLE=G/'selector27.bin');defs(ROOT/'scripts/bs1094_select.py',{'scores','ranked'},ns);sel,order=ns['ranked'](obj,label)
 out=dict(status=status,rows=rows,union=pin(up),selection=sel);write(J/f'outputs/{label}_sweep.json',out);return out

def outputs(plan,inputs):
 rows=[]
 for c in inputs['cases']:
  for kind in ['plant','null']:
   ct=read(ROOT/c[kind]['path'])['ciphertext'];rows.append(dict(i=c['i'],kind=kind,sweep=sweep(ct,f'gate_{kind}{c["i"]}',plan)))
 p=J/'OUTPUT_SEAL.json';write(p,dict(rows=rows,before_answers=True));write(R/'LONGJOB_OUTPUT_SEAL1105.json',dict(output=pin(p),before_answers=True));checkpoint('longjob seal all global top1 outputs before opening answers');return read(p)

def grade(plan,inputs,outs):
 rows=[]
 for c in inputs['cases']:
  plant=next(r['sweep'] for r in outs['rows'] if r['i']==c['i'] and r['kind']=='plant');null=next(r['sweep'] for r in outs['rows'] if r['i']==c['i'] and r['kind']=='null');ans=read(ROOT/c['answer']['path']);ct=read(ROOT/c['plant']['path'])['ciphertext'];sel=plant['selection'];w=read(ROOT/sel['selected']['path'])['selected'] if sel['status']=='SELECTED' else None;truth=ans['text'];correct=sum(a==b for aa,bb in zip(w['text'],truth) for a,b in zip(aa,bb)) if w else 0;equiv=False
  if w:
   physical,_=physical_word(w['member'],w['text']);equiv=[[w['naming'][x] for x in r] for r in physical]==ct and encode(ans['member'],truth,ans['naming'])==ct
  union=read(ROOT/plant['union']['path']);unique=union['classes']==1;silent=null['status']=='COMPLETE' and all(r['classes']==0 for r in null['rows']);passed=plant['status']=='COMPLETE' and correct>=1007 and equiv and (not unique or correct==1027) and c['source_facts_pass'];rows.append(dict(i=c['i'],correct=correct,legal_equivalence=equiv,exact_reencryption=equiv,unique_plaintext=unique,pass_=passed,null_silent=silent,source_facts_pass=c['source_facts_pass']))
 passed=sum(r['pass_'] for r in rows)>=3 and all(r['null_silent'] for r in rows);write(R/'LONGJOB_GATE1105.json',dict(passed=passed,recoveries=sum(r['pass_'] for r in rows),rows=rows));checkpoint('longjob fresh owner gate '+('PASS' if passed else 'FAIL'));return passed

def eye(plan):
 assert read(R/'LONGJOB_GATE1105.json')['passed'];guard=R/'LONGJOB_EYE_ACCESS1105.json';assert not guard.exists();write(R/'LONGJOB_EYE_FREEZE1105.json',dict(before_recovery_sweep=True,plan=pin(R/'REQUEST_DRAFT_1105_READY.json'),gate=pin(R/'LONGJOB_GATE1105.json'),null_seeds=plan['eye_sweep_null_seeds'],sweeps=1,selector_TABLE_SHA256=TABLE_SHA));head=checkpoint('longjob freeze single gated Eye recovery sweep and four strict null sweeps');write(guard,dict(stage='NULLS_FIRST',parent_sweeps=0));ct=read(G/'inputs/eye.json')['ciphertext'];build_detectors();m=read(ROOT/plan['open_members']['path'])[0];nulls=[]
 for i,seed in enumerate(plan['eye_sweep_null_seeds']):
  child,cert=make_null(m,ct,seed);p=J/f'inputs/eye_null{i}.json';write(p,dict(ciphertext=child));write(J/f'inputs/eye_null{i}_certificate.json',cert);nulls.append(child)
 checkpoint('longjob seal four strict sweep null packets')
 results=[sweep(child,f'eye_null{i}',plan) for i,child in enumerate(nulls)];write(R/'LONGJOB_EYE_NULLS1105.json',dict(rows=results));checkpoint('longjob seal four strict null sweeps before parent')
 if not all(o['status']=='COMPLETE' and all(r['classes']==0 for r in o['rows']) for o in results):write(guard,dict(stage='NULL_BLOCKED',parent_sweeps=0));return
 write(guard,dict(stage='PARENT_STARTED',parent_sweeps=1));out=sweep(ct,'eye_parent',plan);write(R/'LONGJOB_EYE_CLASS_SEAL1105.json',out);head=checkpoint('longjob seal one gated Eye census before verbatim readout');cards=[]
 if out['status']=='COMPLETE' and out['selection']['status']=='SELECTED':
  z=read(ROOT/out['selection']['selected']['path'])
  for w in z['top5']:
   physical,ss=physical_word(w['member'],w['text']);assert [[w['naming'][x] for x in r] for r in physical]==ct;texts=[''.join(ABC[a] for a in row) for row in w['text']];cards.append(dict(text=texts,member=w['member'],tick_counts=ss,commit=head,exact_reencryption=True));print(canon(cards[-1]),flush=True)
 write(R/'LONGJOB_EYE_READOUT1105.json',dict(top5=cards,sweep_commit=head,readability='Verbatim candidate output only; no solved claim from a language score.',A27_v3='report only; never selection',status=out['status']));write(guard,dict(stage='SEALED',parent_sweeps=1));checkpoint('longjob complete gated Eye readout')

def selftest():
 # Exercise durable call receipts twice, checking no retry and exact output.
 plan=dict(census_cap_seconds=5,class_cap=65536);m=member((0,1),(0,),7,2);pt=[[0,1,0,1],[1,0,1,0]];ct=encode(m,pt,list(range(7)));o=call(m,ct,'SELFTEST',plan);p=J/f'calls/SELFTEST_{m["name"]}.json';before=p.stat().st_mtime_ns;o2=call(m,ct,'SELFTEST',plan);assert o==o2 and p.stat().st_mtime_ns==before and o['result']['status']=='COMPLETE' and any(w['text']==pt for w in o['result']['witnesses']);write(R/'LONGJOB_RESTART_CONTROL1105.json',dict(status='PASS',same_receipt=True,no_completed_or_capped_call_retry=True,classes=o['result']['classes'],input=ct))

def run():
 global _RUN_DEADLINE
 plan=load_plan();start=time.monotonic();_RUN_DEADLINE=start+plan['max_hours']*3600
 # A future job has its own admitted40h clock, never the executor's old3.5h cap.
 def future_clock(stage,**kw):
  elapsed=time.monotonic()-start;assert elapsed<plan['max_hours']*3600
  with (J/'CLOCK.jsonl').open('a') as f:f.write(canon(dict(stage=stage,seconds=elapsed,**kw))+'\n')
 globals()['clock']=future_clock;J.mkdir(parents=True,exist_ok=True);selftest();inputs=prepare(plan);outs=outputs(plan,inputs)
 if grade(plan,inputs,outs):eye(plan)
 write(R/'LONGJOB_RESULT1105.json',dict(status='FINISHED',seconds=time.monotonic()-start,gate=pin(R/'LONGJOB_GATE1105.json'),submitted_by_this_program=False));checkpoint('longjob final result')
if __name__=='__main__':
 if sys.argv[1:]==['--self-test']:selftest()
 elif sys.argv[1:]==['--run-frozen-draft']:run()
 else:raise SystemExit('Use --self-test or explicitly admitted --run-frozen-draft; no automatic submission.')
