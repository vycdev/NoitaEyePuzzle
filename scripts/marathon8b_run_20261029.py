"""Bounded synthetic marathon, one single-thread child at a time."""
import collections, hashlib, json, math, subprocess, sys, time
from pathlib import Path
import marathon8b_card_20261029 as C

IDS=['B01','B02','T01','T02','G01','G02','J01','J02','S01','S02','C01','C02']
CONTEXT=['D_M08','D_M09','D_M01','D_U1']
def balanced(base,n):
 en,fi=[],[]
 while len(en)<n//2 or len(fi)<n//2:
  a=en if base%9<3 else fi
  if len(a)<n//2:a.append(base)
  base+=1
 return [x for pair in zip(en,fi) for x in pair]

def run(label,jobs,stage_start,stage_cap):
 C.checkpoint(label+'_before')
 src,dst=C.GEN/(label+'_jobs.json'),C.GEN/(label+'_packets.jsonl')
 src.write_text(json.dumps(jobs)+'\n')
 remaining=stage_cap-(time.monotonic()-stage_start)
 assert remaining>60,'stage time exhausted before generation'
 with (C.GEN/(label+'_worker.log')).open('w') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1','scripts/marathon8b_worker_20261029.cjs',str(src),str(dst)],cwd=C.ROOT,env=C.env(),stdout=log,stderr=log,check=True,timeout=remaining)
 groups=collections.defaultdict(list)
 with (C.GEN/(label+'_scores.jsonl')).open('w') as out,dst.open() as inp:
  for i,line in enumerate(inp):
   q=json.loads(line);assert q['roundtrip_characters']==1027
   s,detail=C.score(q);s.update(id=q['id'],trial=q['trial'],source=q.get('source','default'),language=q['language'],source_sha=q['source_sha'],key_hash=q['key_hash'])
   groups[q['id']].append(s);out.write(json.dumps(s)+'\n');out.flush()
   if i%32==0:
    C.checkpoint(label+'_score_'+str(i));assert time.monotonic()-stage_start<stage_cap,'stage cap'
 summary={k:C.summarize(v) for k,v in groups.items()}
 C.save(label.upper()+'.json',{'summary':summary,'packets':sum(map(len,groups.values())),'roundtrip_characters':sum(map(len,groups.values()))*1027,'counter_caps':sum(x['closure_status']=='UNKNOWN' for v in groups.values() for x in v)})
 C.checkpoint(label+'_after');return groups,summary

def stage_b():
 start=time.monotonic();C.checkpoint('B_before')
 catalog=json.loads((C.OUT/'CATALOG.json').read_text())['encoders']
 groups,summ=run('b_pilot',[{'id':i,'trial':t,'source':'default'} for t in balanced(87000000,32) for i in IDS],start,4800)
 controls=collections.defaultdict(list)
 for line in (C.ROOT/'results/marathon8_20261029/generated/controls_scores.jsonl').open():
  q=json.loads(line)
  if q['id'] in ['m8','full']:controls[q['id']].append(q)
 from scipy.stats import mannwhitneyu
 rows=[]
 for spec in catalog:
  ident=spec['id'];g=groups[ident];s=summ[ident];tests=[]
  for item in C.SCALARS:
   for law in ['m8','full']:
    p=float(mannwhitneyu([x[item] for x in g],[x[item] for x in controls[law]],alternative='two-sided',method='asymptotic').pvalue)
    tests.append({'item':item,'control':law,'raw_p':p,'corrected12_p':min(1,12*p)})
  power=any(x['corrected12_p']<.05 for x in tests) or all(x['pass'] is True for x in s['structure'].values())
  cheap=[]
  if s['doubles']:cheap.append('adjacent doubles')
  for item,lo,hi in [('flatness',-22.352482960077907,354.4206426484908),('T_bc',4676.4785676275515,10976.623139032094)]:
   if not lo<=s['scalars'][item]['median']<=hi:cheap.append(item+' median outside expanded reference envelope')
  rank=[min(x['hits'][0] for x in s['structure'].values()),s['joint'][0],-abs(s['scalars']['flatness']['median']-149.62804284323272)/111.36708860759495-abs(s['scalars']['T_bc']['median']-7096.419222903885)/1948.1682653858843]
  rows.append({'id':ident,'name':spec['name'],'scoped_new':spec['scoped_new'],'roundtrips':32,'pilot_power':power,'pilot_tests':tests,'pilot_card':s,'cheap_failed':cheap,'rank':rank,'verdict':'KILL' if cheap else 'UNTESTABLE' if not power else 'SURVIVOR'})
 survivors=sorted([x for x in rows if x['verdict']=='SURVIVOR'],key=lambda x:(x['rank'],x['id']),reverse=True)
 selected=[x['id'] for x in survivors[:6]]
 for x in survivors[6:]:x['verdict']='CUT';x['reason']='Six-main-arm cap; lower frozen pilot rank'
 C.save('B_SELECTION.json',{'selected':selected,'ranking':[{'id':x['id'],'rank':x['rank']} for x in survivors],'rows':rows})
 if selected:
  main,summary=run('b_main',[{'id':i,'trial':t,'source':'default'} for t in balanced(87100000,128) for i in selected],start,4800)
  for row in rows:
   if row['id'] in summary:
    s=summary[row['id']];row['main_card']=s;row['roundtrips']+=128;row['verdict']='KILL' if s['doubles'] else 'CANDIDATE' if s['pass'] else 'PARTIAL'
 C.save('ENCODERS.json',{'built':12,'new':sum(x['scoped_new'] for x in rows),'rows':rows,'counts':dict(collections.Counter(x['verdict'] for x in rows)),'stage_seconds':time.monotonic()-start})
 C.checkpoint('B_after');print(json.dumps({'B_counts':dict(collections.Counter(x['verdict'] for x in rows))}),flush=True)

def stage_c():
 start=time.monotonic();C.checkpoint('C_before');rows=[]
 for j,source in enumerate(['response','checksum']):
  pilot,ps=run('c_'+source+'_pilot',[{'id':i,'trial':t,'source':source} for t in balanced(87200000+j*10000,32) for i in ['m8','full']],start,2100)
  main,ms=run('c_'+source+'_main',[{'id':i,'trial':t,'source':source} for t in balanced(87300000+j*10000,128) for i in ['m8','full']],start,2100)
  rows.append({'source':source,'pilot':ps,'main':ms,'full_rescue':ms['full']['pass'],'structure_retained':all(x['pass'] is True for x in ms['full']['structure'].values())})
 C.save('SOURCE_LAWS.json',{'rows':rows,'any_full_rescue':any(x['full_rescue'] for x in rows),'stage_seconds':time.monotonic()-start})
 C.checkpoint('C_after')

def stage_d():
 start=time.monotonic();C.checkpoint('D_before')
 pilot,ps=run('d_pilot',[{'id':i,'trial':t,'source':'default'} for t in balanced(87400000,32) for i in CONTEXT],start,1800)
 main,ms=run('d_main',[{'id':i,'trial':t,'source':'default'} for t in balanced(87500000,128) for i in CONTEXT],start,1800)
 C.save('CONTEXT_DECKS.json',{'pilot':ps,'main':ms,'verdicts':{k:'KILL' if x['doubles'] else 'CANDIDATE' if x['pass'] else 'PARTIAL' for k,x in ms.items()},'stage_seconds':time.monotonic()-start,'scope':'M8/M9 interpreted as marathon6 M08/M09; M01 is its affine cocycle. Also scores the existing complete step60 U1 register1 context chart with previous-output exclusion. No historical cohort repeated.'})
 C.checkpoint('D_after')

if __name__=='__main__':globals()['stage_'+sys.argv[1]]()
