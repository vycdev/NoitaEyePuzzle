"""Finish the same physical-core proof with cached single-deletion witnesses.

Two exact oracles are used only for proof subsets, never for another Eye census
or language decode. SAT deletion witnesses survive subsequent fact deletion;
UNSAT results from a stale larger snapshot are never used to delete a fact.
"""
from wd1121_minimize import *
from concurrent.futures import ThreadPoolExecutor

def complete_facts(m,books,facts,n=83,B=9,seconds=3000,label='GRAY',prior_necessity=None):
 start=time.monotonic();live=list(range(len(facts)));known={};byid={f['id']:i for i,f in enumerate(facts)};checks=[];level=0;caps=[3,10,30,90,300];passes=0
 for w in prior_necessity or []:
  if w['deleted_id'] in byid:known[byid[w['deleted_id']]]=w
 servers=[CoreServer(m,books,facts,n,B) for _ in range(2)]
 try:
  o=servers[0].check(live,min(30,seconds));assert o['status']=='UNSAT','The supplied startingcore must be independently knownUNSAT.'
  with ThreadPoolExecutor(max_workers=2) as pool:
   while time.monotonic()-start<seconds and any(f not in known for f in live):
    passes+=1;removed=0;added=0;pending=[f for f in live if f not in known]
    for off in range(0,len(pending),2):
     todo=[f for f in pending[off:off+2] if f in live and f not in known]
     if not todo:continue
     left=seconds-(time.monotonic()-start)
     if left<=.05:break
     snapshot=live.copy();cap=min(caps[level],left)
     futures=[pool.submit(servers[i].check,[g for g in snapshot if g!=f],cap) for i,f in enumerate(todo)]
     results=[f.result() for f in futures]
     for f,o in zip(todo,results):
      checks.append(dict(deleted_id=facts[f]['id'],snapshot_facts=len(snapshot),status=o['status'],nodes=o['nodes'],seconds=o['seconds'],cap=cap))
      if o['status']=='SAT':
       w=dict(deleted_id=facts[f]['id'],hidden=o['hidden'],assignment=o['assignment']);assert literal_witness_d(m,[facts[g] for g in live if g!=f],w['assignment'],books[w['hidden']],n)
       if f in live:known[f]=w;added+=1
      elif o['status']=='UNSAT' and live==snapshot:
       live.remove(f);removed+=1
      # Another simultaneous deletion can make a stale UNSAT subset SAT.
      # Such results are retained in the log, but never applied to live.
     progress=dict(pass_index=passes,live_facts=len(live),certified_necessary=sum(f in known for f in live),cap_level=caps[level],seconds=time.monotonic()-start,queries=len(checks))
     write(G/f'outputs/CORE_PROGRESS_{label}_1121.json',progress)
    print('CORE_COMPLETE',label,'pass',passes,'facts',len(live),'necessary',sum(f in known for f in live),'removed',removed,'added',added,'seconds',round(time.monotonic()-start,3),flush=True)
    write(G/f'outputs/CORE_RESUME_{label}_1121.json',dict(facts=[facts[i] for i in live],necessity=[known[i] for i in live if i in known],checks=checks))
    if not removed and not added:
     if level<len(caps)-1:level+=1
     elif seconds-(time.monotonic()-start)<=.05:break
   selected=[facts[i] for i in live];necessity=[known[i] for i in live if i in known]
  for w in necessity:assert literal_witness_d(m,[f for f in selected if f['id']!=w['deleted_id']],w['assignment'],books[w['hidden']],n)
  return dict(facts=selected,necessity=necessity,checks=checks,seconds=time.monotonic()-start,passes=passes,minimality_certified=len(necessity)==len(selected))
 finally:
  for s in servers:s.close()

def controls():
 clock('proof_completion_controls_before');m='CUBIC';books=[(1,),(2,)];facts=[dict(id=i,edge=[i,(i+1)%3,0,0],occurrences=[]) for i in range(3)]+[dict(id=3,edge=[0,1,0,0],occurrences=[])]
 obj=complete_facts(m,books,facts,n=5,B=3,seconds=30,label='tiny');assert obj['minimality_certified'] and len(obj['facts'])==3
 for D in books:assert core_check(m,obj['facts'],D,10,5,3,literal=True)['status']=='UNSAT'
 write(R/'PROOF_COMPLETION_CONTROLS1121.json',dict(status='PASS',test='Twohidden-single-step5-site triangle with a redundantedge; exactgreedyparallelproof returns3facts, everydeletionhasdirectSATwitness and both independentliteralcalls areUNSAT.',result=obj))
 clock('proof_completion_controls_complete',facts=len(obj['facts']));checkpoint('proof-completion cached-witness and stale-UNSAT controls')

def run():
 clock('stage4_proof_completion_before');pushed(R/'PROOF_COMPLETION_PROTOCOL1121.json');assert read(R/'PROOF_COMPLETION_CONTROLS1121.json')['status']=='PASS'
 fr=read(R/'FREEZE1121.json')
 for p in fr['pins']+fr['binaries']:assert sha(ROOT/p['path'])==p['sha256']
 prior=R/'CORE_ADD_GRAY_1121.json';old=read(prior);assert old['status']=='UNSAT_CORE_PARTIAL_CERTIFICATION' and len(old['independent_literal'])==16 and all(x['status']=='UNSAT' for x in old['independent_literal'])
 books=catalogue('GRAY','ADD')[:16];left=10800-(dt.datetime.now(dt.timezone.utc)-START).total_seconds();native_budget=min(3000,max(1,left-930));obj=complete_facts('GRAY',books,old['facts'],seconds=native_budget,label='GRAY',prior_necessity=old['necessity']);lit=[];started=time.monotonic()
 for h,D in enumerate(books):
  left=min(900-(time.monotonic()-started),10800-(dt.datetime.now(dt.timezone.utc)-START).total_seconds())
  if left<=0:break
  o=core_check('GRAY',obj['facts'],D,cap=left,literal=True);lit.append(dict(hidden=h,status=o['status'],nodes=o['nodes'],seconds=o['seconds']))
  assert o['status']!='SAT','Independent literal enumeration contradicted anUNSAT proof.'
  if o['status']=='CAPPED':break
 cert=obj['minimality_certified'] and len(lit)==16 and all(o['status']=='UNSAT' for o in lit)
 obj.update(status='DELETION_MINIMAL_CERTIFIED' if cert else 'UNSAT_CORE_PARTIAL_CERTIFICATION',model='GRAY',family='ADD',count=16,independent_literal=lit,prior_bounded_receipt=pin(prior),protocol=pin(R/'PROOF_COMPLETION_PROTOCOL1121.json'),independent_seconds=time.monotonic()-started,scope='Proofcompletiononly: same16hiddenoffsets, publiccharts, physicalfacts and frozenemptyEye census. SATwitnessescached; no staleUNSATdeletion. No newEye census or decode.')
 bulk=G/'outputs/CORE_FINAL_GRAY_checks1121.json';write(bulk,obj.pop('checks'));obj['query_log']=pin(bulk);dest=R/'CORE_FINAL_ADD_GRAY_1121.json';write(dest,obj)
 census=read(R/'EYE_CENSUS1121.json')
 for key in ['rows','DEAD']:
  for row in census[key]:
   if row['model']=='GRAY' and row['family']=='ADD':row['core']=dict(status=obj['status'],facts=len(obj['facts']),receipt=pin(dest),prior_receipt=pin(prior),seconds=obj['seconds']+obj['independent_seconds'],type='joint_hidden_step_chart_bijection')
 census['proof_completion']=pin(dest);write(R/'EYE_CENSUS1121.json',census)
 clock('stage4_proof_completion_complete',status=obj['status'],facts=len(obj['facts']),necessary=len(obj['necessity']));checkpoint('stage4 finish GRAY minimality proof without another Eye census')
if __name__=='__main__':globals()[sys.argv[1]]()
