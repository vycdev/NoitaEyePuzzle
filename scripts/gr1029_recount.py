"""Independent saved-call census, score audit and physical-position prefix replay."""
from gr1029_common import *
import collections,math,mmap,struct
clock('recount_start')
def parse_packets(path):
 tok=iter(Path(path).read_text().split());packets=[]
 while True:
  try:n=int(next(tok))
  except StopIteration:break
  a,m=int(next(tok)),int(next(tok));cc=float(next(tok));width,depth,kind=[int(next(tok))for _ in range(3)];ct=[];crib=[]
  for _ in range(m):
   ll,cl=int(next(tok)),int(next(tok));ct.append([int(next(tok))for _ in range(ll)]);crib.append([int(next(tok))for _ in range(cl)])
  codes=[]
  if kind==3:
   count=int(next(tok));codes=[next(tok)for _ in range(count)];codes=[''if c=='-'else c for c in codes]
  packets.append(dict(n=n,a=a,m=m,cap=cc,width=width,depth=depth,kind=kind,ct=ct,cr=crib,codes=codes))
 return packets

def plan(ct,depth):
 ev=[];lengths=[[0]*len(ct)]
 for p in range(depth):
  groups={}
  for j,row in enumerate(ct):groups.setdefault(tuple(row[:p+1]),[]).append(j)
  for body in groups.values():
   ev.append(dict(position=p,bodies=body));last=lengths[-1][:]
   for j in body:last[j]+=1
   lengths.append(last)
 return ev,lengths

def seal(p):assert sha(p['path'])==p['sha256'],('seal mismatch',p['path'])
models={};mf=[]
for a in[27,30]:
 f=(H13/f'generated/models/A{a}_order5.bin').open('rb');mf.append(f);models[a]=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
replay_groups={};summaries=[];occurrences=0;score_checks=0;full_set_members=0
calls=[json.loads(s)for s in(G/'CALLS1029.jsonl').read_text().splitlines()]
assert len({c['name']for c in calls})==len(calls)
selected_prefixes=0
for call in calls:
 for k in ['input','output','binary']:seal(call[k])
 if call['model']:seal(call['model'])
 rows=[json.loads(s)for s in Path(call['output']['path']).read_text().splitlines()];packet_list=parse_packets(call['input']['path'])
 ss=[r for r in rows if r['type']=='summary'];assert ss and ss[-1]==call['summary'];assert all(s['keys']==0 for s in ss)
 name=call['name'];primary=name.startswith(('price_final_','v6_','lds_complete_','arm_'))
 fault=any(x in name for x in['fault_injected','stale_injected']);development=not primary
 summaries.append(dict(name=name,packets=len(packet_list),statuses=[s['status']for s in ss],rows=len(rows),primary=primary,expected_fault=fault,development=development,seals=True,keys=0))
 if development or fault:continue
 offset=0
 for packet in packet_list:
  end=next(i for i in range(offset,len(rows))if rows[i]['type']=='summary');part=rows[offset:end+1];offset=end+1;summary=part[-1]
  ev,lengths=plan(packet['ct'],packet['depth']);a=packet['a'];hist=[[]for _ in packet['ct']];contexts=[]
  for index,e in enumerate(ev):
   contexts.append([v[-4:]for v in hist])
   for j in e['bodies']:hist[j].append(index)
  scores={'':0.0}
  def score(code):
   if code in scores:return scores[code]
   previous=score(code[:-1]);step=len(code)-1;e=ev[step];letter=ord(code[-1])-97;assert 0<=letter<a
   value=previous
   for j in e['bodies']:
    n=min(5,e['position']+1)
    if a not in models:value-=math.log(a)
    else:
     indices=contexts[step][j][-(n-1):]if n>1 else[];idx=0
     for k in indices:idx=idx*a+ord(code[k])-97
     idx=idx*a+letter;base=sum(a**k for k in range(1,n));value+=struct.unpack_from('<f',models[a],4*(base+idx))[0]
   scores[code]=value;return value
  packet_id=hashlib.sha256(json.dumps([packet['n'],a,packet['ct']],separators=(',',':')).encode()).hexdigest()
  group=replay_groups.setdefault(packet_id,dict(packet=packet,witnesses=set(),occurrences=0,calls=set()))
  group['calls'].add(name)
  def witness(code,word):
   global occurrences
   assert len(code)<=len(ev)and 0<=word<a*a
   group['witnesses'].add((code,word));group['occurrences']+=1;occurrences+=1
  frontier=[r for r in part if r['type']=='frontier'];visits=[r for r in part if r['type']=='visit'];queries=[r for r in part if r['type']=='query']
  for row in frontier:
   k=row['step']+1;assert row['retained']==len(row['prefixes']);assert row['complete_depth']==min(lengths[k])
   assert row['bodies']==ev[k-1]['bodies']and row['position']==ev[k-1]['position']
   actual={}
   for prefix in row['prefixes']:
    code,reported,nwords=prefix[:3];assert len(code)==k and nwords>0;expected=score(code);assert abs(expected-reported)<1e-7,(name,code,expected,reported)
    actual[code]=expected;score_checks+=1
    words=prefix[3]if isinstance(prefix[3],list)else[prefix[3]]
    if isinstance(prefix[3],list):assert len(words)==nwords;full_set_members+=len(words)
    for w in words:witness(code,w)
   assert [p[0]for p in row['prefixes']]==sorted(actual,key=lambda c:(-actual[c],c));selected_prefixes+=len(row['prefixes'])
  for row in visits:
   code=row['code'];assert abs(score(code)-row['score'])<1e-7;score_checks+=1;assert row['words']>0
   witness(code,row['first_word']);selected_prefixes+=1
  if visits:assert summary['visits']==len(visits)
  for row in queries:
   code=row['code'];assert code==packet['codes'][row['query']];assert row['legal_words']==sorted(set(row['legal_words']))
   for w in row['legal_words']:witness(code,w);full_set_members+=1
  if frontier:
   assert summary['steps']==len(frontier)and summary['retained']==frontier[-1]['retained']
   assert summary['complete_depth']==frontier[-1]['complete_depth']
  if summary['status']=='EMPTY':assert summary.get('retained')==0
verification_calls=[json.loads(line)for line in(G/'VERIFICATIONS1029.jsonl').read_text().splitlines()]
for item in verification_calls:
 seal(item['input']);seal(item['output'])
 rows_v=[json.loads(line)for line in Path(item['output']['path']).read_text().splitlines()]
 assert len(rows_v)==item['queries']
 for row_v in rows_v:assert row_v['legal_words']==sorted(set(row_v['legal_words']))
for item in verification_calls:
 if item['name'].endswith('_old'):
  peer=next(x for x in verification_calls if x['name']==item['name'][:-4]+'_oracle')
  assert Path(item['output']['path']).read_text()==Path(peer['output']['path']).read_text()
seal(read(R/'PROFILE1029.json')['output'])
write(G/'RECOUNT_CENSUS1029.json',summaries)
clock('recount_census_complete',calls=len(calls),reported_prefix_occurrences=selected_prefixes,witness_occurrences=occurrences)
# Every distinct surviving prefix/keyword witness is replayed by an independent
# physical origin-to-site consumer. Full keyword-set comparisons are separately
# authenticated in CONTROLS1029 (both unchanged1025 and independent consumers).
verification=[];total_replays=0
for packet_id,group in replay_groups.items():
 d=group['packet'];items=sorted(group['witnesses']);total_replays+=len(items)
 for start in range(0,len(items),25000):
  subset=items[start:start+25000];stem=f'replay_{packet_id[:12]}_{start:07}'
  inp=G/f'inputs/{stem}.in';out=G/f'outputs/{stem}.jsonl';assert not out.exists()
  z=[d['n'],d['a'],d['m'],180,d['width'],d['depth'],5]
  for ct,cr in zip(d['ct'],d['cr']):z.extend([len(ct),len(cr),*ct,*cr])
  inp.write_text(' '.join(map(str,z))+'\n'+str(len(subset))+'\n'+'\n'.join((c or '-')+' '+str(w)for c,w in subset)+'\n')
  starttime=time.monotonic()
  with inp.open()as f,out.open('w')as o:p=subprocess.run([str(G/'replay')],stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=180)
  got=[json.loads(s)for s in out.read_text().splitlines()];assert p.returncode==0 and got[-1]==dict(queries=len(subset),failures=0),(stem,p.returncode,got[-3:])
  verification.append(dict(packet=packet_id,start=start,queries=len(subset),input=pin(inp),output=pin(out),seconds=time.monotonic()-starttime,failures=0))
 clock('recount_packet_complete',packet=packet_id,unique_witnesses=len(items))
# Recompute every exposed truth rank from sealed streams with no search import.
selection=read(R/'ARM_SELECTION1029.json');outputseal=read(R/'ARM_OUTPUT_SEAL1029.json');rank_receipts=[];wins={'B':0,'D':0};counts={'B':0,'D':0}
for case in range(4):
 answer=read(ROOT/f'results/marathon76_1025_20261104/generated/answers/pilot_{case}.json');d=read(ROOT/f'results/marathon76_1025_20261104/generated/inputs/pilot_{case}_plant.json');ev,lengths=plan(d['ct'],32)
 truth=''.join(chr(97+answer['text'][e['bodies'][0]][e['position']])for e in ev);depths={}
 for arm in['B','D']:
  record=next(r for r in outputseal['records']if r['case']==case and r['arm']==arm and r['variant']=='plant');level={}
  for row in map(json.loads,Path(record['call']['output']['path']).read_text().splitlines()):
   if row['type']=='frontier':level[row['step']+1]={p[0]:p[1]for p in row['prefixes']}
   elif row['type']=='visit':level.setdefault(len(row['code']),{})[row['code']]=row['score']
  deepest=max((k for k,v in level.items()if truth[:k]in v),default=0);depth=min(lengths[deepest]);depths[arm]=depth;counts[arm]+=depth>8
  rank=sorted(level[deepest],key=lambda c:(-level[deepest][c],c)).index(truth[:deepest])+1 if deepest in level else None
  grade=next(g for g in selection['grades']if g['case']==case and g['arm']==arm)
  assert grade['true_events']==deepest and grade['true_uniform_depth']==depth and grade['true_body_depths']==lengths[deepest]and grade['true_rank']==rank
  for r in grade['per_event']:
   k=r['events'];order=sorted(level[k],key=lambda c:(-level[k][c],c));rr=order.index(truth[:k])+1 if truth[:k]in level[k]else None;assert rr==r['true_rank']and len(order)==r['frontier_size']
  rank_receipts.append(dict(case=case,arm=arm,true_events=deepest,body_depths=lengths[deepest],uniform_depth=depth,rank=rank,all_per_event_ranks_agree=True))
 if depths['B']>depths['D']:wins['B']+=1
 if depths['D']>depths['B']:wins['D']+=1
assert counts==selection['counts_past8']and wins==selection['wins']
assert selection['power_pilot_admitted']==any(n>=2 for n in counts.values())
nullchecks=[]
for case in range(4):
 root=ROOT/'results/marathon76_1025_20261104/generated';parent=read(root/f'inputs/pilot_{case}_plant.json')['ct'];child=read(root/f'inputs/pilot_{case}_null.json')['ct'];cert=read(root/f'pilot_{case}_null_certificate.json');flat=sum(parent,[]);cf=sum(child,[])
 def lcp(x,y):return next((k for k,(a,b)in enumerate(zip(x,y))if a!=b),min(len(x),len(y)))
 def pattern(v):
  seen={};return[seen.setdefault(x,len(seen))for x in v]
 assert all(cert['checks'].values())and[parent[0][p]==parent[1][p]for p in range(min(map(len,parent[:2])))]==[child[0][p]==child[1][p]for p in range(min(map(len,child[:2])))]
 assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,child))
 assert all(x!=y for row in child for x,y in zip(row,row[1:]))
 assert all(lcp(parent[i],parent[j])==lcp(child[i],child[j])for i in range(9)for j in range(i))
 assert all(not fixed or x==y for fixed,x,y in zip(cert['fixed'],flat,cf))
 assert all(not mask or y==cert['permutation'][x]for mask,x,y in zip(cert['mask'],flat,cf))
 for h in cert['blocks']:
  x=child[h['i']][h['s']:h['t']];y=child[h['j']][h['u']:h['v']];assert pattern(x)==pattern(y)and sum(a==b for a,b in zip(x,y))==h['literal']and len(x)-len(set(x))==h['rich']
 assert sum(x!=y for x,y in zip(flat,cf))>=30
 free=[i for i in range(len(flat))if not cert['mask'][i]and not cert['fixed'][i]];assert sum(flat[i]!=cf[i]for i in free)>=max(1,len(free)//10)
 nullchecks.append(dict(case=case,e1_w1_mask=True,histograms=True,forks=True,isomorphs=True,fixed_borders=True,no_doubles=True,change_floors=True))
pins=read(R/'PINS1029.json')['files']
for p in pins:seal(p)
write(G/'RECOUNT_VERIFICATION1029.json',verification)
write(R/'RECOUNT1029.json',dict(status='PASS',all_native_calls=len(calls),primary_calls=sum(r['primary']for r in summaries),consumer_verification_native_calls=len(verification_calls),profile_native_calls=1,expected_fault_calls=sum(r['primary']and r['expected_fault']for r in summaries),development_calls=sum(r['development']for r in summaries),census=pin(G/'RECOUNT_CENSUS1029.json'),surviving_prefix_occurrences_checked=selected_prefixes,score_checks=score_checks,full_set_members_authenticated=full_set_members,witness_occurrences=occurrences,distinct_physical_prefix_keyword_replays=total_replays,physical_replay_batches=len(verification),physical_replay_failures=0,verification=pin(G/'RECOUNT_VERIFICATION1029.json'),ranks=rank_receipts,null_certificates=nullchecks,pins_unchanged=True,counts_past8=counts,wins=wins,gate_calls=0,eye_calls=0,eye_null_calls=0,scope='All calls/seals/statuses independently recounted. Every distinct final-engine reported surviving prefix/keyword witness replayed by independent physical-position propagation. Full keyword sets at all reduced/true-path controls match both1025 and independent consumers. Expected corrupted fault outputs and rejected development versions are counted and sealed, not accepted as surviving prefixes. No complete key or readable nine-message output.'))
for model in models.values():model.close()
for f in mf:f.close()
clock('recount_complete',calls=len(calls),replays=total_replays)
