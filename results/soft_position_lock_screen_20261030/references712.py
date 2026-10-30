import collections,datetime,hashlib,itertools,json,math,os,time
from pathlib import Path
from instrument712 import L,dense,sparse,score
from physical712 import verify
from report712 import make,render
D=Path(__file__).resolve().parent; G=D/'generated';P=Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main')
start=datetime.datetime.fromisoformat('2026-10-30T12:54:54+00:00');deadline=start.timestamp()+9600

def js_hash(v):return hashlib.sha256(json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def nullcheck(p,parent):
 perm=p['null_receipt']['P']; assert sorted(perm)==list(range(83))
 for i,(a,b) in enumerate(zip(p['S'],parent['S'])):
  assert collections.Counter(a)==collections.Counter(b)
  end=max((sum(1 for _ in itertools.takewhile(lambda z:z[0]==z[1],zip(b,c))) for j,c in enumerate(parent['S']) if i!=j),default=0)
  assert a[:end+1]==b[:end+1] and all(a[t]!=a[t-1] for t in range(1,len(a)))
 for h in parent['H']:
  for body,off in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert all(p['S'][body][t]==perm[parent['S'][body][t]] for t in range(off,off+h['length']))
def main():
 t=time.monotonic(); jobs=json.loads((P/'jobs.json').read_text());job={(q['trial'],q['id']):q for q in jobs if q['id'] in ('K0','R_6_3')};assert len(job)==8192
 rows={}
 with (P/'rows.jsonl').open() as f:
  for line in f:
   r=json.loads(line)
   if r['id'] in ('K0','R_6_3','R_6_3_NULL'):
    k=(r['trial'],r['id']);assert k not in rows;rows[k]=r
 assert len(rows)==12288
 parents={}; seen=set(); source={};counts=collections.Counter();out=[];pilot=json.loads((D/'PILOT.json').read_text());audit={q['trial'] for q in pilot['groups_values']}
 with (P/'packets.jsonl').open() as f, (G/'reference_values.jsonl').open('x') as dest:
  for line in f:
   q=json.loads(line);arm=q['id']
   if arm not in ('K0','R_6_3','R_6_3_NULL'):continue
   trial=q['trial']; key=(trial,arm);assert key not in seen and key in rows;seen.add(key);r=rows[key]
   assert all(q[x]==r[x] for x in ('id','trial','language','book','control'))
   jq=job[trial,'R_6_3' if q['control'] else arm]
   assert all(q[x]==jq[x] for x in ('trial','stage','null'))
   assert list(map(len,q['S']))==L and all(type(v)==int and 0<=v<83 for b in q['S'] for v in b)
   if q['control']:
    parent=parents.pop(trial);assert q['parent_id']=='R_6_3' and q['source_hash']==parent['source_hash'] and q['book']==parent['book'];nullcheck(q,parent)
   else:
    assert js_hash(q['pt'])==q['source_hash'] and js_hash(q['key'])==q['key_hash'];assert verify(q)==1027
    if arm=='R_6_3':parents[trial]=q
    if trial in source:assert source.pop(trial)==q['source_hash']
    else:source[trial]=q['source_hash']
   vals=[]
   for p in range(2,13):
    a=dense(q['S'],p);b=sparse(q['S'],p);assert a==b;vals.append(score(a))
   zs=[x[1] for x in vals];v={'id':arm,'trial':trial,'language':q['language'],'book':q['book']['id'],'X':[x[0] for x in vals],'Z':zs,'df':[x[2] for x in vals],'T':max(x for x in zs if x is not None)}
   v['max_periods']=[i+2 for i,x in enumerate(zs) if x==v['T']];out.append(v);dest.write(json.dumps(v,separators=(',',':'))+'\n');counts[arm,q['language']]+=1
   if len(out)%300==0:
    dest.flush();(D/'REFERENCE_PROGRESS.json').write_text(json.dumps({'groups':len(out),'seconds':time.monotonic()-t,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
    if time.time()>=deadline:raise TimeoutError('delivery reserve reached')
 assert len(out)==len(seen)==12288 and not parents and not source
 assert all(counts[a,l]==2048 for a in ('K0','R_6_3','R_6_3_NULL') for l in ('en','fi'))
 summary=make(out);(D/'REFERENCE_SUMMARY.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n');(D/'REFERENCE_TABLE.md').write_text(render(summary))
 (D/'REFERENCE_VALIDATION.json').write_text(json.dumps({'status':'PASS','groups':len(out),'counts':{str(k):v for k,v in counts.items()},'original_physical_roundtrips':8192,'protected_null_checks':4096,'independent_contingency_recounts':12288,'all_jobs_rows_source_hashes':'PASS','pilot_distinct_blocks':len(audit),'seconds':time.monotonic()-t},indent=2)+'\n')
 print('PASS reference validation',len(out),'seconds',time.monotonic()-t,flush=True)
if __name__=='__main__':main()
