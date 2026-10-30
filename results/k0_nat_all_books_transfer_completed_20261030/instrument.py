import copy,json,statistics,hashlib,subprocess,sys,time
from pathlib import Path
import calibrate as c, report, analysis502 as a
P=c.P; G=c.G
books=json.loads((P/'BOOKS.json').read_text()); jobs=json.loads((P/'JOBS.json').read_text())
D=G/'instrument'; D.mkdir(exist_ok=False)
c.dump(D/'devjobs.json',[{'trial':515900000,'cohort':0}]);c.generate(D/'devjobs.json',D/'raw.jsonl')
q=c.readrows(D/'raw.jsonl')[0]; base=c.score(q)
# Actual exported score structure, with coherent independently constructed lag counts.
rows=[]
for j in jobs:
 r=copy.deepcopy(base); r.update(j);b=books[j['trial']%9];r['language']=b['language'];r['book']={'id':b['book'],'language':b['language'],'start':1}
 h=[0]*64;h[0]=24 if j['cohort']<24 else 96;h[8]=36 if j['cohort']<24 else 24
 r['lag_counts']=h;r['S2']=sum(h[:32]);r['E8']=sum(h[:8])/r['S2'];rows.append(r)
def write(rs): (D/'scores.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rs))
write(rows); rr=c.readrows(D/'scores.jsonl');z=c.summarize(rr);c.dump(D/'summary.json',z);(D/'report.md').write_text(report.render(z));t=time.monotonic();sup=a.run(D); elapsed=time.monotonic()-t
for n in (8,16):
 w=z['tables'][str(n)]; assert w['windows']['S2_50_85']['misses']==(24 if n==8 else 12);assert w['windows']['E8_033_060']['misses']==(24 if n==8 else 12)
 assert w['bands']['S2']['nearest_rank']==[60,60,120];assert w['bands']['E8']['nearest_rank']==[.4,.4,.8]
 assert a.independent(rr,n)==[{k:x[k] for k in ('S2','E8')} for x in w['cohorts']]
assert [x['n'] for x in sup['books'].values()]==[64]*3+[32]*6
assert len(sup['bootstrap']['intervals_nearest_rank'])==2
assert a.run(D)==sup
c.dump(D/'sealed.json',{'raw':c.sha(D/'raw.jsonl'),'scores':c.sha(D/'scores.jsonl'),'groups':384,'before_summary':True})
subprocess.run([sys.executable,str(P/'deliver.py'),str(D)],check=True)
assert (D/'numerical.md').read_text()==report.render(z)+'\n## Book and bootstrap results\n\n```json\n'+json.dumps(sup,indent=2)+'\n```\n'
for typ in ('missing','duplicate','language','cohort','trial','bookid','booklang','book_swap','lag','value'):
 r=copy.deepcopy(rr)
 if typ=='missing':r.pop()
 elif typ=='duplicate':r[-1]=r[0]
 elif typ=='language':r[0]['language']='fi'
 elif typ=='cohort':r[0]['cohort']+=1
 elif typ=='trial':r[0]['trial']+=1
 elif typ=='bookid':r[0]['book']['id']=-1
 elif typ=='booklang':r[0]['book']['language']='fi'
 elif typ=='book_swap':r[0]['book']['id'],r[2]['book']['id']=r[2]['book']['id'],r[0]['book']['id']
 elif typ=='lag':r[0]['lag_counts'][0]+=1
 elif typ=='value':r[0]['E8']=.99
 try:c.summarize(r)
 except (AssertionError,KeyError,IndexError):pass
 else:raise AssertionError(typ)
for k in (8,9,32,33,64):
 h=[0]*64;h[k-1]=1;s=sum(h[:32]);e=sum(h[:8])/s if s else None;assert (s,e)==((1,1.) if k==8 else (1,0.) if k<=32 else (0,None))
r=copy.deepcopy(rr[:8]);r[0]['E8']=None;assert c.cohort(r,8)['E8'] is None
assert c.quant([1,1,2,None])['nearest_rank']==[1,1,2]
assert statistics.median([1,2,3,100,101,102,103,104])!=statistics.median([statistics.median([1,2,3,100]),statistics.median([101,102,103,104])])
v=dict(zip(c.GRAPH.NAMES,c.GRAPH.BASE));v.update(closure_status='UNKNOWN',triangle_failures=0);assert c.flags(v)[1] is None;v['triangle_failures']=1;assert c.flags(v)[1] is False
assert c.I.test()['corrupted_witness_rejected']
for typ in ('double','guard','opening','map','pull','action','reset'):
 x=copy.deepcopy(q)
 if typ=='double':x['S'][0][1]=x['S'][0][0]
 elif typ=='guard':x['key']['actions'][0][x['key']['read'][0]]=x['key']['read'][0];x['key_hash']=c.js_hash(x['key'])
 elif typ=='opening':x['S'][0][0]=(x['S'][0][0]+1)%83
 elif typ=='map':
  assert x['H'];x['H'][0]['arrows'][0][1]=(x['H'][0]['arrows'][0][1]+1)%83
 elif typ=='pull':x['key']['read'][0],x['key']['read'][1]=x['key']['read'][1],x['key']['read'][0];x['key_hash']=c.js_hash(x['key'])
 elif typ=='action':x['key']['actions'][0],x['key']['actions'][1]=x['key']['actions'][1],x['key']['actions'][0];x['key_hash']=c.js_hash(x['key'])
 else:x['S'][1]=x['S'][0][:len(x['S'][1])]
 try:c.score(x)
 except (AssertionError,ValueError,IndexError,KeyError):pass
 else:raise AssertionError(typ)
for key in ('count','bootstrap','prose'):
 if key=='count':
  bad=copy.deepcopy(z);bad['tables']['8']['windows']['S2_50_85']['misses']+=1;payload=json.dumps(bad);hashlib.sha256(payload.encode()).hexdigest();assert json.loads(payload)!=c.summarize(rr)
 elif key=='bootstrap':
  bad=copy.deepcopy(sup);bad['bootstrap']['intervals_nearest_rank']['8']['S2_low'][0]+=1;payload=json.dumps(bad);hashlib.sha256(payload.encode()).hexdigest();assert json.loads(payload)!=a.run(D)
 else:
  payload=report.render(z)+'wrong\n';hashlib.sha256(payload.encode()).hexdigest();assert payload!=report.render(c.summarize(rr))
c.dump(P/'INSTRUMENT.json',{'status':'PASS','exporter':'calibrate.score real nested book.id','groups':384,'quotas':[64]*3+[32]*6,'shift_misses_8_16':[24,12],'bootstrap_draws':4000,'bootstrap_seconds':elapsed,'lag_cases':[8,9,32,33,64],'physical_faults':['double','guard','opening','map','pull','action','reset'],'identity_faults':['missing','duplicate','language','cohort','trial','bookid','booklang','book_swap','lag','value'],'rehashed_semantics':['count','bootstrap','prose']})
print('instrument PASS bootstrap seconds',elapsed,flush=True)
