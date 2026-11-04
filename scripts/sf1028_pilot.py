"""Exposed blank-field power pilot; frozen 600s full-keyword calls."""
from sf1028_common import *
from sf1028_menu import entries,skeleton,signature,input_file,accepts,RUNGS
from sf1028_constructor import make_return
from sf1028_plants import PAIRS
from sf1028_nulls import null904
from sf1028_null959 import certificate as null_certificate
from sf1028_controls import verify,parse
from sf1028_certificate import certificate,passes
def prepare():
 assert read(R/'CONTROLS1028.json')['passed'];clock('stage2_prepare_start');jobs=[];books=[]
 oldbooks=read(ROOT/'results/relation_forms_1017_20261104/GATE_FREEZE1017.json')['books']
 oldbooks=[b for b in oldbooks if b['A']==27][:2]+read(OLD/'RESERVATIONS1024.json')['fresh_books'][:2]
 # Two exposed books per alphabet, two seed-replayed plants per book: four
 # per alphabet resolves the task's explicit 3-of-4 pilot denominator.
 for A in[27,30]:
  es=entries(A);real=[e for e in es if e['kind']=='real'];bs=[b for b in oldbooks if b['A']==A]
  assert len(bs)==2
  for i in range(4):
   b=bs[i//2];src=ROOT/b['path']
   if not src.exists():src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/b['path']
   source=src.read_text();assert hashlib.sha256(source.encode()).hexdigest()==b['normalized_sha256'];rng=random.Random(1028100000+100*A+i);e=rng.choice(real)
   ans,ct=make_return(e,source,A,1028110000+100*A+i);ans.update(book=b['book'],original=e['id']);ap=G/'answers'/f'P_A{A}_{i}.json';write(ap,ans);books.append(dict(A=A,plant=i,book=b['book'],source=str(src),answer_sha256=sha(ap)))
   for rung in RUNGS:
    sk=skeleton(e,A,rung);menu=read(G/f'MENU_A{A}_{rung}.json');m=next(x for x in menu if signature(x)==signature(sk));assert accepts(ans['text'],sk)
    jobs.append(dict(name=f'P_A{A}_{rung}_p{i}',A=A,rung=rung,kind='positive',plant=i,index=m['rank'],entry=m,ct=ct))
   if i==0:
    nulls=[]
    for k in range(2):
     nul,cert=null904(ct,1028120000+100*A+k,PAIRS);assert nul is not None,cert
     cc=null_certificate(ct,nul,cert['permutation'],extra_pairs=PAIRS);assert all(v for key,v in cc['checks'].items()if key not in['labels','nontrivial_change']);nulls.append(nul);write(R/f'PILOT_NULL_A{A}_{k}_1028.json',dict(production=cert,independent=cc))
    for rung in RUNGS:
     sk=skeleton(e,A,rung);menu=read(G/f'MENU_A{A}_{rung}.json');wrong=[m for m in menu if signature(m)!=signature(sk)];chosen=random.Random(1028130000+A).sample(wrong,10)
     for k,m in enumerate(chosen):
      assert not accepts(ans['text'],m);jobs.append(dict(name=f'P_A{A}_{rung}_wrong{k}',A=A,rung=rung,kind='wrong',plant=0,index=m['rank'],entry=m,ct=ct))
     for k,nul in enumerate(nulls):jobs.append(dict(name=f'P_A{A}_{rung}_null{k}',A=A,rung=rung,kind='null',plant=0,index=-1,entry=sk,ct=nul))
 write(G/'PILOT_JOBS1028.json',jobs);write(R/'PILOT_INPUT_SEAL1028.json',dict(books=books,jobs_sha256=sha(G/'PILOT_JOBS1028.json'),jobs=len(jobs),plants_per_alphabet=4,exposed_books_per_alphabet=2,gate_credit=False))
 return jobs
def freeze():
 write(R/'PILOT_FREEZE1028.json',dict(C=600,domains='729/900 full keyword pairs; arbitrary legal83-card naming',positive_plants_per_alphabet=4,source_books_per_alphabet=2,seed_namespaces=['1028100000+100*A+i','1028110000+100*A+i','1028120000+100*A+k','1028130000+A'],qualification='atleast3of4 selected outputs >=1007/1027 and certified by1011checker;10wrong plus2structuralnull exhaustiveempty perrung/alphabet',selection='lexicographic(w,q) from emitted complete witnesses, incomplete positive census disclosed',order='F1 in both alphabets first;positive plants roundrobin;stop an arm after2no-witness positives;10wrong and2nulls roundrobin per admitted rung;F3/F3S only if smaller rung qualifies in that alphabet;seal all current rung outputs before answer comparison',deadline_awake_seconds=6600,stop_on_failed_soundness_control=True,menu_sha256=sha(ROOT/'results/skeleton_fields_1026_20261104/MENUS1026.json'),engine_sha256=sha(G/'engine'),no_gate_credit=True))
def grade(jobs,rows,halt,tag):
 seal=dict(outputs=[dict(name=r['name'],sha256=r['output_sha256'])for r in rows],sealed_before_answer_comparison=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat());write(R/f'PILOT_OUTPUT_SEAL_{tag}_1028.json',seal);arms=[]
 for A in [27,30]:
  for rung in RUNGS:
   rr=[r for r in rows if r['A']==A and r['rung']==rung];gr=[]
   for i in range(4):
    j=next(j for j in jobs if j['A']==A and j['rung']==rung and j['kind']=='positive'and j['plant']==i);r=next((r for r in rr if r['name']==j['name']),None);hs=[h for h in records(ROOT/r['output'])if 'q'in h]if r else[];hs.sort(key=lambda h:(h['w'],h['q']));c=None
    if r:
     ans=read(G/'answers'/f'P_A{A}_{i}.json');c=certificate(hs[0],ans,j['ct'],A)if hs else None
    gr.append(dict(plant=i,run=r is not None,keys=len(hs),correct=c['correct']if c else None,owner_pass=bool(c and passes(c)),exact=bool(c and c['correct']==1027),certificate=c,cap=bool(r and not r['exhaustive'])))
   neg=[r for r in rr if r['kind']!='positive'];ok=sum(g['owner_pass']for g in gr)>=3 and len(neg)==12 and all(r['exhaustive']and r['hits']==0 for r in neg)
   arms.append(dict(A=A,rung=rung,qualified=ok,grades=gr,recoveries=sum(g['owner_pass']for g in gr),positive_calls=sum(g['run']for g in gr),negative_calls=len(neg),negative_empty=sum(r['exhaustive']and not r['hits']for r in neg),negative_keys=sum(r['hits']for r in neg),negative_caps=sum(not r['exhaustive']for r in neg),keys_per_call=[dict(name=r['name'],kind=r['kind'],keys=r['hits'],cap=not r['exhaustive'])for r in rr],seconds=sum(r['wall_seconds']for r in rr),status='RUN'if rr else'NOT_RUN_SMALLER_NOT_QUALIFIED_OR_TIME_LIMIT'))
 write(R/'PILOT1028.json',dict(arms=arms,calls=len(rows),unrun_calls=len(jobs)-len(rows),halt=halt,gate_credit=False,sealed_before_comparison=True))
 selected={str(A):next((rung for rung in reversed(RUNGS)if any(a['A']==A and a['rung']==rung and a['qualified']for a in arms)),None)for A in [27,30]}
 write(R/'PRUNE1028.json',dict(selected=selected,C=600,menus_sha256=sha(ROOT/'results/skeleton_fields_1026_20261104/MENUS1026.json'),engine_sha256=sha(G/'engine'),source_sha256=sha(ROOT/'scripts/sf1026_relation.cpp'),pilot_sha256=sha(R/'PILOT1028.json'),ordering='pinned1024S/J numericMRV; no language fit',frozen_before_fresh_plants=True));return arms,selected
def main():
 clock('stage2_start');assert read(R/'CONTROLS1028.json')['passed'];assert read(R/'PILOT_FREEZE1028.json')['engine_sha256']==sha(G/'engine');jobs=prepare();rows=[];halt=None;empty=collections.Counter();disqualified=set();eligible=[27,30]
 for rung in RUNGS:
  if not eligible:break
  clock('stage2_rung_start',rung=rung,alphabets=eligible);queue=[]
  for i in range(4):
   for A in eligible:queue.append(next(j for j in jobs if j['A']==A and j['rung']==rung and j['kind']=='positive'and j['plant']==i))
  for kind,count in [('wrong',10),('null',2)]:
   for k in range(count):
    for A in eligible:queue.append(next(j for j in jobs if j['name']==f'P_A{A}_{rung}_{kind}{k}'))
  for j in queue:
   arm=(j['A'],j['rung'])
   if j['kind']=='positive'and arm in disqualified:continue
   if elapsed()+620>=6600:halt='110_MINUTE_STAGE2_DEADLINE';break
   clock('stage2_before_call',name=j['name'],kind=j['kind']);ip=input_file(j['name'],j['ct'],j['entry'],j['A'],cap=600);s,hs=execute(j['name'],ip,j['A'],cap=600);verify(hs,parse(ip));row=dict(kind=j['kind'],rung=j['rung'],plant=j['plant'],index=j['index'],**s);rows.append(row);write(G/'PILOT_ROWS1028.json',rows)
   if j['kind']=='positive'and not hs:
    empty[arm]+=1
    if empty[arm]>=2:disqualified.add(arm)
   clock('stage2_call_done',name=j['name'],keys=len(hs),cap=not s['exhaustive'])
  arms,selected=grade(jobs,rows,halt,rung);eligible=[A for A in eligible if any(a['A']==A and a['rung']==rung and a['qualified']for a in arms)]
  if halt:break
 clock('stage2_done',selected=selected,calls=len(rows),halt=halt)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
 else:main()
