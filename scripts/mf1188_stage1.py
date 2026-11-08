from mf1188_common import *
END=START+dt.timedelta(seconds=4500)
def produce(seed,book,tag,K=2):
 ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json';write(ip,dict(name='LP',seed=seed,book=book,tag=tag,K=K));m=child('scripts/mf1188_source.py',[ip,op],150,'source_'+tag);assert m['reason']=='EXIT',m;return read(op)
def make_null(parent,seed,tag):
 ip=G/f'inputs/nullbuild_{tag}.json';op=G/f'outputs/nullbuild_{tag}.json';write(ip,dict(parent=parent,seed=seed));m=child('scripts/mf1188_null.py',[ip,op],90,'null_'+tag);assert m['reason']=='EXIT',m;x=read(op);assert x['status']=='PASS',x;return pin(op)
def grade(row,answer):
 if row['status']!='SAT':return dict(success=False,correct=None,status=row['status'])
 o=read(ROOT/row['output']['path']);assert replay(answer['model'],o['plaintext'],o['sigma'],o['h'])==answer['ciphertext'];correct=sum(a==b for a,b in zip(sum(o['plaintext'],[]),sum(answer['plaintext'],[])))
 return dict(correct=correct,exact=correct==1027,success=correct>=1007,exact_reencryption=True,residual_equivalence_certified=True)
def spec_for(a,rung):
 x=dict(model=a['model'],ct=a['ciphertext'],lookahead=read(R/'LOOKAHEAD_FREEZE1188.json')['L'])
 if rung=='H':x['h']=a['h']
 if rung in ('NH24','C24','C12','C8'):x['crib']=[[v if t<({'C12':12,'C8':8}.get(rung,24)) else -1 for t,v in enumerate(row)] for row in a['plaintext']]
 return x

def admit(rows,cap,label,reserve=0,deadline=END):
 now=dt.datetime.now(dt.timezone.utc);remaining=(deadline-now).total_seconds();need=rows*cap+reserve+10
 entry=dict(utc=now.isoformat(),block=label,rows=rows,cap=cap,worst_case_seconds=rows*cap,reserve_seconds=reserve,remaining_stage_seconds=remaining,admitted=remaining>=need)
 with (R/'BUDGET1188.jsonl').open('a') as f:f.write(json.dumps(entry)+'\n')
 return entry['admitted']
def main():
 clock('stage1_start');assert read(R/'CONTROLS1188.json')['status']=='PASS'
 priorcount=collections.Counter()
 for v in read(R/'SOURCES1188.json')['books']:
  priorcount.update((ROOT/v['normalized']['path']).read_text()[:16000])
 prior=sorted(range(27),key=lambda a:(-priorcount[ABC[a]],a));write(R/'DEVELOPMENT_FREEZE1188.json',dict(before_plants=True,solver=pin(ROOT/'scripts/mf1188_solver.cpp'),binary=pin(active_binary()),source=pin(ROOT/'scripts/mf1188_source.py'),null=pin(ROOT/'scripts/mf1188_null.py'),lookahead=read(R/'LOOKAHEAD_FREEZE1188.json'),prior=prior,prior_characters=''.join(ABC[a] for a in prior),caps=dict(dev=600,matched=120,hybrid=600),order=['NH24','C12','R','matched_R_H','hybrid_if_wall','H'],budget='Eight nominal600s rows need80min and cannot allcap inside75min including build/controls. Admit blocks against actual remaining time, preserve600s caps, drop H1 first, reserve480s for matched R/H and1200s for fallback if no C12/R is powered. Every omission is an explicit time-limit row.',powered='C12 orR >=1007/1027 with exact replay on either exposed plant. NH24 alone does not power this task.',no_language_score=True));checkpoint('stage1 reset-frontier complete controls and lookahead freeze before plants')
 assert child('scripts/mf1188_null.py',['build'],90,'build_null')['reason']=='EXIT'
 books=read(R/'SOURCES1188.json')['books'];pp=[]
 for i in range(2):
  p=produce(1188100000+i,books[i]['book'],f'dev_{i}');a=read(ROOT/p['answer']['path']);np=make_null(a['ciphertext'],1188150000+i,f'dev_{i}');pp.append(dict(case=i,packet=p,null=np))
 write(R/'DEV_INPUT_SEAL1188.json',dict(packets=pp,before_solving=True,procedural_separation='Same executor, separate exported solver input and evaluator answers; no independent evaluator or OS blinding claimed.'))
 rows=[];powered=False
 for rung in ('NH24','C12','R'):
  for p in pp:
   reserve=480+(1200 if not powered and rung=='R' else 0)
   if not admit(1,600,f'dev_{rung}_{p["case"]}',reserve):r=dict(status='NOT_RUN_TIME_LIMIT',reason='Full600s cap cannot fit Stage1 with matched/fallback reserve.')
   else:
    a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,rung),600,f'dev_{p["case"]}_{rung}');r['grade']=grade(r,a)
   rows.append(dict(case=p['case'],rung=rung,engine='LPFRONT',result=r));powered|=rung in ('C12','R') and r.get('grade',{}).get('success',False);write(R/'DEV_LADDER1188.json',dict(rows=rows,powered=powered))
 matched=[];a=read(ROOT/pp[0]['packet']['answer']['path'])
 for rung in ('R','H'):
  for engine in ('BINACT1184','LPFRONT'):
   if not admit(1,120,f'matched_{rung}_{engine}',1200 if not powered else 0):r=dict(status='NOT_RUN_TIME_LIMIT')
   else:r=call(spec_for(a,rung)|dict(binact=engine=='BINACT1184'),120,f'matched_{rung}_{engine}');r['grade']=grade(r,a)
   matched.append(dict(case=0,rung=rung,engine=engine,result=r));write(R/'MATCHED1184_1188.json',dict(rows=matched,equal_caps=120,same_packet=pp[0]['packet']['input'],old_binary=pin(ROOT/'generated/bk1184/bk1184_solver')))
 hybrid=[]
 if not powered:
  for p in pp:
   if not admit(1,600,f'hybrid_R_{p["case"]}'):r=dict(status='NOT_RUN_TIME_LIMIT',reason='No full600s hybrid cap fits before Stage1boundary.')
   else:
    a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,'R')|dict(hybrid=8,prior=prior),600,f'hybrid_R_{p["case"]}');r['grade']=grade(r,a)
   hybrid.append(dict(case=p['case'],rung='R',engine='H_FIRST_8',result=r));powered|=r.get('grade',{}).get('success',False)
  write(R/'HYBRID1188.json',dict(ran=True,rows=hybrid,bits=8,assignments=256,order=prior[:8],cap=600,unchanged_plants=True))
 else:write(R/'HYBRID1188.json',dict(ran=False,reason='Primary C12/R is POWERED; conditional fallback not triggered.'))
 for p in pp:
  if not admit(1,600,f'dev_H_{p["case"]}'):r=dict(status='NOT_RUN_TIME_LIMIT',reason='600s H row cannot fit Stage1 after primary, matched and conditional hybrid calls.')
  else:
   a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,'H'),600,f'dev_{p["case"]}_H');r['grade']=grade(r,a)
  rows.append(dict(case=p['case'],rung='H',engine='LPFRONT',result=r))
 strongest='H_FIRST_8' if any(p['result'].get('grade',{}).get('success') for p in hybrid) else 'LPFRONT'
 write(R/'DEV_LADDER1188.json',dict(rows=rows,powered=powered,verdict='POWERED' if powered else 'WALL',strongest_engine=strongest,hybrid=hybrid));clock('stage1_complete',powered=powered,strongest=strongest);checkpoint('stage1 exposed ladder matched BINACT and conditional h-first encoding')
if __name__=='__main__':main()
