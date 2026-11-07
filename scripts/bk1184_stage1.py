from bk1184_common import *
def produce(name,seed,book,tag):
 ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json';write(ip,dict(name=name,seed=seed,book=book,tag=tag));m=child('scripts/bk1184_source.py',[ip,op],150,'source_'+tag);assert m['reason']=='EXIT',m;return read(op)
def make_null(parent,seed,tag):
 ip=G/f'inputs/nullbuild_{tag}.json';op=G/f'outputs/nullbuild_{tag}.json';write(ip,dict(parent=parent,seed=seed));m=child('scripts/bk1184_null.py',[ip,op],90,'null_'+tag);assert m['reason']=='EXIT',m;x=read(op);assert x['status']=='PASS',x;return pin(op)
def grade(row,answer):
 if row['status']!='SAT':return dict(success=False,correct=None,status=row['status'])
 o=read(ROOT/row['output']['path']);assert replay(answer['model'],o['plaintext'],o['sigma'],o['h'])==answer['ciphertext'];correct=sum(a==b for a,b in zip(sum(o['plaintext'],[]),sum(answer['plaintext'],[])))
 return dict(correct=correct,exact=correct==1027,success=correct>=1007,exact_reencryption=True,residual_equivalence_certified=True)
def spec_for(a,rung):
 x=dict(model=a['model'],ct=a['ciphertext'],lookahead=read(R/'LOOKAHEAD_FREEZE1184.json')['L'])
 if rung=='H':x['h']=a['h']
 if rung=='N':x['sigma']=a['sigma']
 if rung in ('NH24','C24','C12'):x['crib']=[[v if t<(12 if rung=='C12' else 24) else -1 for t,v in enumerate(row)] for row in a['plaintext']]
 return x
def main():
 clock('stage1_plants_start');assert read(R/'CONTROLS1184.json')['status']=='PASS';look=read(R/'LOOKAHEAD_FREEZE1184.json')['L']
 write(R/'DEVELOPMENT_FREEZE1184.json',dict(before_plants=True,hosts=[host('LP'),host('TOPDECK')],L=look,solver=pin(ROOT/'scripts/bk1184_solver.cpp'),binary=pin(G/'bk1184_solver'),source=pin(ROOT/'scripts/bk1184_source.py'),null=pin(ROOT/'scripts/bk1184_null.py'),cap=600,order=['N','NH24','R','H'],reason='Supplied naming control first, then owner-gate-relevant probes, then h supplied. All requested rows attempted if stage clock permits; never reduce600s call caps. Stage1deadline70min takes precedence over fitting an all-cap16call grid into60min.',pilot='POWERED iff NH24 orR >=1007/1027 on any dev plant. All other outcomes WALL; UNKNOWN is not family exclusion.',source_rule='Shared natural4..7public window geometry, no ciphertext or outcome filter; source is an exposed development prior.',ladder_seeds=list(range(1184200000,1184200004)),gate_seeds=list(range(1184400000,1184400004)),stage_deadline=(START+dt.timedelta(seconds=4200)).isoformat(),no_language_score=True))
 checkpoint('stage1 controls and true lookahead freeze before fresh plants')
 assert child('scripts/bk1184_null.py',['build'],90,'build_null')['reason']=='EXIT'
 books=read(R/'SOURCES1184.json')['books'];packets=[]
 for i in range(4):
  name='LP' if i<2 else 'TOPDECK';p=produce(name,1184100000+i,books[i]['book'],f'dev_{name}_{i%2}');a=read(ROOT/p['answer']['path']);np=make_null(a['ciphertext'],1184150000+i,f'dev_{name}_{i%2}');packets.append(dict(host=name,case=i%2,packet=p,null=np));write(R/'DEV_INPUT_SEAL1184.json',dict(packets=packets,before_solving=True,procedural_separation='Inputs/answers separate. Same executor; no claim of independent evaluator or OS blinding.'))
 rows=[];deadline=START+dt.timedelta(seconds=4200)
 for rung in ('N','NH24','R','H'):
  for p in packets:
   clock('stage1_rung_before',host=p['host'],case=p['case'],rung=rung)
   if (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<625:
    rows.append(dict(host=p['host'],case=p['case'],rung=rung,result=dict(status='NOT_RUN_TIME_LIMIT',reason='Cannot admit a600s call before the Stage1 70min checkpoint.')));continue
   a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,rung),600,f'dev_{p["host"]}_{p["case"]}_{rung}');r['grade']=grade(r,a);rows.append(dict(host=p['host'],case=p['case'],rung=rung,result=r));write(R/'DEV_LADDER1184.json',dict(rows=rows))
 powered=[name for name in ('LP','TOPDECK') if any(v['host']==name and v['rung'] in ('NH24','R') and v['result'].get('grade',{}).get('success') for v in rows)]
 write(R/'DEV_LADDER1184.json',dict(rows=rows,powered_hosts=powered,verdict='POWERED' if powered else 'WALL',incomplete_rows=sum(v['result']['status']=='NOT_RUN_TIME_LIMIT' for v in rows),old_LP_120s=dict(NH24_nodes=691744768,R_nodes=762245120,status='CAPPED',scope='Historical1180 caps were120s, not matched600s; no normalized speed or power claim.')))
 clock('stage1_complete',powered=powered);checkpoint('stage1 exposed twohost ladder and pilot verdict')
if __name__=='__main__':main()
