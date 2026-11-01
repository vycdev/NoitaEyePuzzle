import sys,copy,resource
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from support import *
from engines import composition,equivalence,physical_a,physical_b
from consumer import parse_entire,consume,observe,oracle,check_claimed_no
resource.setrlimit(resource.RLIMIT_CPU,(50,51))
STREAMS=('physical.jsonl','certificates.jsonl','decisions.jsonl','report.md','parsed.json','consumer.json')

def render(certs,rows,status):
 summary=observe(rows,certs,status)
 lines=['# Complete finite transducer audit v1','META '+js(dict(schema='851-v1',status=status,models=len(certs),rows=len(rows)))]
 lines+=['MODEL '+js(c) for c in certs]
 lines+=['TRACE '+js(r) for r in rows]
 lines+=['VERDICT '+js(summary)]
 return '\n'.join(lines)+'\n'

def verify(report,models,override=None,cap=None,faulty_diagonal=False):
 parsed=parse_entire(report);result=consume(parsed,models,override,cap);extra=check_claimed_no(parsed,models)
 result['errors']+=extra;result['accepted']=not result['errors']
 if faulty_diagonal:
  # Intentional checker fault exercised after the ENTIRE parser and all physical
  # checks. It discards precisely the full-graph certificate failure and consults
  # diagonal local equations only, accepting an honest later BAD source failure.
  diag=[e for c in parsed['certs'] for n in c['nodes'] if n['pair'][0]==n['pair'][1] for e in n['edges']]
  if result['errors'] and all(e.startswith('certificate:') for e in result['errors']) and result['physical_field_errors']==0 and all(x==z for x,y,z,v in diag):
   result['fault_ignored_errors']=result['errors'];result['errors']=[];result['accepted']=True
  result['deliberate_checker_fault']='diagonal_only'
 if globals().get('MODE')=='controls':
  root=D/'generated/controls';root.mkdir(exist_ok=True);dest=root/str(len(list(root.iterdir()))).zfill(3);dest.mkdir()
  for name,objects in (('physical.jsonl',parsed['rows']),('certificates.jsonl',parsed['certs']),('decisions.jsonl',[parsed.get('summary')])):
   data=''.join(js(x)+'\n' for x in objects);(dest/name).write_text(data);pay('bytes',len(data.encode()))
  (dest/'report.md').write_text(report);pay('bytes',len(report.encode()));put(dest/'parsed.json',parsed);put(dest/'consumer.json',result)
  put(dest/'SEAL.json',{f:dict(bytes=(dest/f).stat().st_size,sha256=digest(dest/f)) for f in STREAMS})
 return parsed,result

def construct(models,engine='A',mutant=None,override=None,cap=None):
 classify=composition if engine=='A' else equivalence;physical=physical_a if engine=='A' else physical_b
 certs=[classify(m,cap) for m in models];rows=[]
 for m,c in zip(models,certs):
  ww=list(m['words'] if override is None else override[m['id']])
  if override is None and not m['native'] and c['witness'] is not None and c['witness'] not in ww:pay('constructions');pay('labels',len(c['witness']));ww.append(c['witness'])
  rows.extend(physical(m,w,mutant) for w in ww)
 status='COMPLETE' if all(c['complete'] for c in certs) else 'INCOMPLETE'
 return certs,rows,render(certs,rows,status)

def save_route(name,engine='A',mutant=None):
 dest=D/'generated'/name
 if dest.exists():raise RuntimeError('STORAGE_NOT_ABSENT:'+name)
 dest.mkdir();before=Counter(M);start=time.process_time()
 models=specs() if engine=='A' else literal_specs();certs,rows,report=construct(models,engine,mutant)
 assert len(rows)<=1324
 for fname,values in (('physical.jsonl',rows),('certificates.jsonl',certs),('decisions.jsonl',[observe(rows,certs,'COMPLETE')])):
  data=''.join(js(v)+'\n' for v in values);(dest/fname).write_text(data);pay('bytes',len(data.encode()))
 (dest/'report.md').write_text(report);pay('bytes',len(report.encode()))
 parsed,result=verify(report,literal_specs());put(dest/'parsed.json',parsed);put(dest/'consumer.json',result)
 seal={f:dict(bytes=(dest/f).stat().st_size,sha256=digest(dest/f)) for f in STREAMS};put(dest/'SEAL.json',seal)
 # Seals precede judgments/comparison; B neither reads nor mentions A directories.
 delta=dict(M-before);cpu=time.process_time()-start
 bounds=dict(constructions=11000,labels=850000,transitions=100000,pairs=10000,graphs=10000,certificates=100000,parser=250000,bytes=4000000)
 for k,limit in bounds.items():assert delta.get(k,0)<=limit,(name,k,delta.get(k),limit)
 empty=sum(not r['word'] for r in rows)
 if mutant:
  assert not result['accepted'] and result['certificate_errors']==0
  assert result['expected_rows']==len(rows) and result['field_checks']==len(rows)*len(rows[0])
  assert result['empty_unchanged']==empty and result['unchanged']>0
  if mutant=='second_original':assert result['physical_path_fail']>0 and result['mismatch_keys'].get('second',0)>0
  else:assert result['inverse_source_fail']>0 and sum(r['recovered']!=r['word'] for r in rows)>0
 else:assert result['accepted'],result
 decisions=Counter(c['decision'] for c in certs);native={c['id']:c['decision'] for m,c in zip(models,certs) if m['native']}
 assert all(v==('NO' if k.startswith('BAD') else 'YES') for k,v in native.items())
 receipt=dict(route=name,engine=engine,mutant=mutant,models=len(models),rows=len(rows),empty=empty,decisions=dict(decisions),witnesses={c['id']:c['witness'] for c in certs if c['decision']=='NO'},native=native,consumer=result,accounting=delta,cpu=cpu,seal=seal,status='PASS')
 put(D/(name.upper()+'.json'),receipt);return receipt

def conjugate(m):
 # Transport EVERY source label, state, transition and reset, not just output names.
 n=copy.deepcopy(m);a=m['A'];q=m['Q'];g=lambda x:a-1-x;h=lambda s:q-1-s
 n['pi']=[[None]*a for _ in range(q)];n['delta']=[[None]*a for _ in range(q)];n['reset']=h(m['reset'])
 for s in range(q):
  for x in range(a):n['pi'][h(s)][g(x)]=g(m['pi'][s][x]);n['delta'][h(s)][g(x)]=h(m['delta'][s][x]);pay('labels',4)
 n['words']=[[g(x) for x in w] for w in m['words']];pay('constructions',len(n['words']));pay('labels',sum(map(len,n['words'])))
 return n

def controls():
 before=Counter(M);models=literal_specs();byid={m['id']:m for m in models};law=[];faults=[];saved={}
 for ident in ('U2_0','U2_1','GOOD_A3','BAD_A3','U3_3','REDUNDANT_A3','B000'):
  m=byid[ident];cs,rr,report=construct([m]);p,c=verify(report,[m]);assert c['accepted'];law.append(dict(name=ident,decision=cs[0]['decision'],rows=len(rr)));saved[ident]=(cs,rr)
 assert [x['decision'] for x in law]==['YES','YES','YES','NO','NO','YES','YES']
 m=byid['U2_0'];override={m['id']:[[]]};cs,rr,report=construct([m],override=override);assert verify(report,[m],override)[1]['accepted'];law.append(dict(name='epsilon',rows=1))
 zero=dict(id='EMPTY_ALPHABET',family='CONTROL',A=0,Q=1,N=7,native=False,reset=0,pi=[[]],delta=[[]],words=[[]])
 cs,rr,report=construct([zero]);assert verify(report,[zero])[1]['accepted'];law.append(dict(name='empty-alphabet',rows=1,decision='YES'))
 m=byid['BAD_A3'];override={m['id']:[[],[1,0,0]]};cs,rr,report=construct([m],override=override,cap=0);p,c=verify(report,[m],override,0);assert c['accepted'] and c['status']=='INCOMPLETE';law.append(dict(name='capped-INCOMPLETE',rows=2))
 # Complete two-fixture source/state conjugacy, with independent physical report C.
 for ident in ('BAD_A3',):
  original=byid[ident];renamed=conjugate(original);cs,rr,report=construct([renamed]);p,c=verify(report,[renamed]);assert c['accepted']
  oldcs,oldrows=saved.get(ident,(None,None))
  if oldrows is None:oldcs,oldrows,_=construct([original])
  for old,new in zip(oldrows,rr):
   pay('labels',len(old['word'])*4);assert new['image']==[2-x for x in old['image']] and new['second']==[2-x for x in old['second']]
  assert cs[0]['decision']==oldcs[0]['decision'];law.append(dict(name='full-conjugacy-'+ident,rows=len(rr)))
 # Small fixed complete domain for every interface corruption; no selected words
 # derived from a pilot. Includes empty, later BAD disagreement and unreachable model.
 mm=[byid['BAD_A3'],byid['B000']];over={mm[0]['id']:[[],[1,0,0]],mm[1]['id']:[[]]};basecs,baserr,basereport=construct(mm,override=over)
 def reject(name,change=None,textchange=None):
  cc=copy.deepcopy(basecs);rr=copy.deepcopy(baserr)
  if change:change(cc,rr)
  text=render(cc,rr,'COMPLETE')
  if textchange:text=textchange(text)
  p,c=verify(text,mm,over);assert not c['accepted'],name;faults.append(dict(name=name,errors=c['errors'],physical=c['physical_field_errors'],certificates=c['certificate_errors']))
 reject('false-local-involution-sufficiency',lambda cc,rr:cc[0].update(decision='YES',witness=None))
 reject('diagonal-only-YES-claim',lambda cc,rr:cc[0].update(decision='YES',witness=None))
 reject('wrong-reset',lambda cc,rr:cc[0].update(root=[1,1]))
 reject('missing-closure-edge',lambda cc,rr:cc[0]['nodes'][0]['edges'].pop())
 reject('missing-witness',lambda cc,rr:cc[0].update(witness=None))
 reject('nonminimal-valid-NO-word',lambda cc,rr:cc[0].update(witness=[1,0,0,0]))
 reject('bad-parent',lambda cc,rr:cc[0]['nodes'][-1].update(parent=None))
 reject('bad-depth',lambda cc,rr:cc[0]['nodes'][-1].update(depth=19))
 reject('bad-reachable-node',lambda cc,rr:cc[0]['nodes'].pop())
 reject('omit-unreachable-model',lambda cc,rr:cc.pop())
 reject('omit-empty',lambda cc,rr:rr.pop(0))
 reject('omit-NO-case',lambda cc,rr:rr.pop(1))
 reject('physical-reset',lambda cc,rr:rr[1]['wire'].__setitem__(0,(rr[1]['wire'][0]+1)%7))
 reject('naming-error',lambda cc,rr:rr[1]['image'].__setitem__(0,2))
 reject('inverse-corruption',lambda cc,rr:rr[1]['recovered'].__setitem__(1,2))
 reject('final-line-corruption',textchange=lambda text:text[:-2]+'X\n')
 reject('verdict-corruption',textchange=lambda text:text.replace('"source_fail":1','"source_fail":999'))
 # False completion is checked against an actual cap0 partial closure.
 capcs,caprr,captext=construct([mm[0]],override={mm[0]['id']:over[mm[0]['id']]},cap=0)
 capcs[0].update(complete=True,decision='YES');p,c=verify(render(capcs,caprr,'COMPLETE'),[mm[0]],{mm[0]['id']:over[mm[0]['id']]},0);assert not c['accepted'];faults.append(dict(name='false-completion',errors=c['errors']))
 # FORK is affirmative with off-diagonal states and reachable 3-cycles.
 fm=byid['FORK_A3'];fcs,frr,ftext=construct([fm],override={fm['id']:[[],[0],[0,0]]})
 assert fcs[0]['decision']=='YES' and any(n['pair'][0]!=n['pair'][1] for n in fcs[0]['nodes'])
 fcs[0].update(decision='NO',witness=[0]);p,c=verify(render(fcs,frr,'COMPLETE'),[fm],{fm['id']:[[],[0],[0,0]]});assert not c['accepted'];faults.append(dict(name='false-raw-state-necessity',errors=c['errors']))
 # Deliberately faulty diagonal-only checker actually accepts BAD despite its
 # later100->110->101 disagreement. This diagnoses checker power, not physics.
 bad=basecs[0];diag=[e for n in bad['nodes'] if n['pair'][0]==n['pair'][1] for e in n['edges']]
 diagonal_yes=all(x==z for x,y,z,v in diag);assert diagonal_yes and bad['decision']=='NO'
 assert baserr[1]['second']!=baserr[1]['word'] and baserr[1]['word']==[1,0,0]
 wrong=copy.deepcopy(basecs);wrong[0].update(decision='YES',witness=None)
 faulty_parsed,faulty_result=verify(render(wrong,baserr,'COMPLETE'),mm,over,faulty_diagonal=True)
 assert faulty_result['accepted'] and faulty_result['physical_field_errors']==0
 delta=dict(M-before);assert delta.get('constructions',0)<=2500 and delta.get('labels',0)<=500000
 receipt=dict(status='PASS',lawful=law,faults=faults,diagonal_fault=dict(faulty_accepts=diagonal_yes,full_pipeline_fault_accepts=faulty_result['accepted'],complete_decision=bad['decision'],source=baserr[1]['word'],image=baserr[1]['image'],second=baserr[1]['second'],credit='algorithmic/interface sensitivity only'),accounting=delta)
 put(D/'CONTROLS.json',receipt)
 # Retain actual complete reports and parsed/consumer streams for all gate routes.
 # Saved control bundle is written below via the gate recording hook in verify.
 return receipt

MODE=sys.argv[1] if len(sys.argv)>1 else ''
if __name__=='__main__':
 mark(MODE);start=time.process_time()
 if MODE=='controls':result=controls()
 elif MODE=='oracle':
  before=Counter(M);rows=oracle(literal_specs());delta=dict(M-before);assert delta.get('constructions',0)<=5900
  result=dict(status='PASS',models=len(rows),words=sum(x['words'] for x in rows),rows=rows,accounting=delta);put(D/'ORACLE.json',result)
 elif MODE in ('cold_a','cold_b','main_a','main_b','mutant_second','mutant_inverse'):
  result=save_route(MODE,'B' if MODE.endswith('_b') else 'A','second_original' if MODE=='mutant_second' else 'inverse_transformed' if MODE=='mutant_inverse' else None)
 else:raise RuntimeError('unknown mode')
 pay('bytes',4096) # conservative self-account-file charge before its snapshot
 put(D/'generated'/(MODE+'_ACCOUNT.json'),dict(mode=MODE,accounting=dict(M),cpu=time.process_time()-start,status='PASS'))
 mark(MODE+'_COMPLETE')
