#!/usr/bin/env python3
import collections,hashlib,json,pathlib,random
R=pathlib.Path(__file__).resolve().parent; G=R/'generated'
d=json.loads((G/'design.json').read_text()); packets={p['trial']:p for p in map(json.loads,(G/'baseline.jsonl').read_text().splitlines())}
def sig(x):
 seen={}; return tuple(seen.setdefault(a,len(seen)) for a in x)
def valid(S,h):
 return sig(S[h['i']][h['start']:h['end']])==sig(S[h['j']][h['other_start']:h['other_end']])
def common(a,b):
 n=0
 for x,y in zip(a,b):
  if x!=y: break
  n+=1
 return n
summ=collections.defaultdict(lambda:collections.Counter()); rows=[]
for row in d['rows']:
 trial=row['trial']; p=packets[trial]; o=p['S']; S=[x[:] for x in o]; H=d['original'][str(trial)]; n,den=row['quota']; M=len(H)
 assert all(valid(o,h) for h in H)
 order=list(range(M)); seed=int.from_bytes(hashlib.sha256(json.dumps([282000000,'passages',trial],separators=(',',':')).encode()).digest(),'big'); random.Random(seed).shuffle(order)
 assert row['order']==order[:n*M//den]
 assert [a['id'] for a in row['actions']]==row['order']
 protect=[max((common(o[i],o[j]) for j in range(len(o)) if j!=i),default=0) for i in range(len(o))]
 edits=0; previously=[]; actions=[]
 for action in row['actions']:
  h=H[action['id']]; before=valid(S,h)
  for body,pos,old,new in action['edits']:
   assert 0<=body<len(S) and protect[body]<=pos<len(S[body]) and S[body][pos]==old and 0<=new<83 and new!=old
   assert body==h['j'] and h['other_start']<=pos<h['other_end']
   S[body][pos]=new; edits+=1
  after=valid(S,h); previously.append((action['id'],not after)); actions.append({'id':action['id'],'action_broken':not after,'was_already_broken':not before,'edits':len(action['edits'])}); assert before or not action['edits']
  assert not action['edits'] or not after
 broken=[i for i,h in enumerate(H) if not valid(S,h)]; selected=row['order']; restored=sum(was and valid(S,H[i]) for i,was in previously)
 doubles=sum(a==b for body in S for a,b in zip(body,body[1:])); assert not doubles
 if n==0: assert S==o and edits==0
 out={'trial':trial,'language':p['language'],'quota':row['quota'],'original_count':M,'selected':len(selected),'broken_original':len(broken),'broken_selected':sum(i in broken for i in selected),'restored':restored,'edit_count':edits,'doubles':doubles,'incidentally_broken':sum(i not in selected for i in broken),'broken_ids':broken,'actions':[{**a,'final_broken':a['id'] in broken} for a in actions]}
 rows.append(out); c=summ[str(row['quota'])]; c['observations']+=1;c['original_broken']+=len(broken); c['selected']+=len(selected);c['restored']+=restored;c['edits']+=edits
(G/'design_audit.jsonl').write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
(R/'DESIGN_AUDIT.json').write_text(json.dumps({'scope':'partial independent edit reconstruction and original first-occurrence signatures; no redetection, lexicographic policy audit or graph measurements','groups':summ},indent=2,sort_keys=True)+'\n')
print('PASS',len(rows),json.dumps(summ))
