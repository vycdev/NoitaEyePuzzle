import json, hashlib, os, time, collections, random, math, pathlib, statistics
P=pathlib.Path(__file__).resolve().parent
A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030')
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/wf_current_corner_map_screen_20261030')
G=range(2,13); E=[5,9,26,11,12,12,11,18,11,10,7]
def dump(name,x): (P/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def literal(ss): return [sum(s[i]==s[i+g] for s in ss for i in range(len(s)-g)) for g in G]
def distance(ss):
 out=[0]*11
 for s in ss:
  d=collections.defaultdict(list)
  for i,x in enumerate(s): d[x].append(i)
  for pp in d.values():
   for i,a in enumerate(pp):
    for b in pp[i+1:]:
     g=b-a
     if g>12: break
     if g>=2: out[g-2]+=1
 return out
def opening(ss):
 # Nodes are prefixes including current label; private occurrences have unique nodes.
 ids={}; nodes=[]; multiplicity=collections.Counter()
 for s in ss:
  path=[]; parent=0
  for x in s:
   k=(parent,x)
   if k not in ids: ids[k]=len(ids)+1
   parent=ids[k];path.append(parent);multiplicity[parent]+=1
  nodes.append(path)
 rem=[]; ded=[]; ro=[]; do=[]
 for g in G:
  rem_count=0; allpairs=set(); eqpairs=set(); ro_count=0
  for s,ns in zip(ss,nodes):
   for i in range(len(s)-g):
    duplicated=multiplicity[ns[i+g]]>1
    if not duplicated:
     ro_count+=1;rem_count+=s[i]==s[i+g]
    pair=(ns[i],ns[i+g]);allpairs.add(pair)
    if s[i]==s[i+g]: eqpairs.add(pair)
  rem.append(rem_count);ded.append(len(eqpairs));ro.append(ro_count);do.append(len(allpairs))
 return rem,ded,ro,do
def check(ss):
 assert literal(ss)==distance(ss)
 return literal(ss),opening(ss)
def rank(v,t): return (1+sum(x>=t for x in v))/(len(v)+1)
def summarize(v, target=E):
 n=len(v); counts=[r['raw'] for r in v]; mx=[max(x) for x in counts]
 return {'n':n,'resolution':1/(n+1),'gaps':{str(g):{'eye_count':target[i],'eye_rate':target[i]/(1027-9*g),'mean':sum(x[i] for x in counts)/n,'mean_rate':sum(x[i] for x in counts)/n/(1027-9*g),'upper_rank':rank([x[i] for x in counts],target[i])} for i,g in enumerate(G)},'max':{'eye':max(target),'upper_rank':rank(mx,max(target)),'mean':sum(mx)/n,'winning_gap_including_ties':{str(g):sum(x[i]==max(x) for x in counts) for i,g in enumerate(G)},'tied_maxima':sum(sum(y==max(x) for y in x)>1 for x in counts)},'adjusted_reference_means':{k:[sum(x[k][i] for x in v)/n for i in range(11)] for k in ['removed','dedup','removed_opp','dedup_opp']}}
def tests():
 s=[[0,1,0,1,0],[0,1,0,1,2],[3,4]]
 raw,o=check(s); assert raw[:4]==[5,0,1,0] and o[0][:4]==[1,0,1,0] and o[1][:4]==[3,0,1,0],(raw,o)
 assert literal([list(range(13))])==[0]*11
 q=list(range(13));q[12]=q[0];assert literal([q])[-1]==1
 assert sum(max(0,len(x)-2) for x in s)==6
 # Aggregation before max: maxima 4 and 9 can differ by body.
 assert max([4+0,0+4]) != max([4,0])+max([0,4])
 assert rank([26,26,27,1],26)==.8 and rank([5]*4,5)==1
 # Deliberate position, boundary, and cross-body mistakes must be caught.
 assert sum(s0[i]==s0[i+3] for s0 in s for i in range(len(s0)-3)) != raw[0]
 assert sum(x==y for x in s[0] for y in s[1]) != raw[0]
 # Synthetic planted count vectors pass actual max and rank pipeline; ties included.
 def fake(a): return {'raw':a,'removed':a,'dedup':a,'removed_opp':[1]*11,'dedup_opp':[1]*11}
 refs=[fake([0]*11) for _ in range(4)]
 for gap in (4,9):
  a=[0]*11;a[gap-2]=30; z=summarize(refs+[fake(a)]);assert z['gaps'][str(gap)]['upper_rank']==2/6 and z['max']['winning_gap_including_ties'][str(gap)]==5
 assert summarize([fake(E)]*4)['max']['upper_rank']==1
 return {'fixtures':'pass','expected_raw':raw,'opening_removed':o[0],'opening_unique':o[1],'deliberate_faults':'pass','planted_vectors':'pass'}
def auth():
 out=[]
 for base,files in [(A,['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl']),(B,['generated/main_packets.jobs.json','generated/main_packets.jsonl','generated/main_rows.jsonl'])]:
  manifest=json.loads((base/'GENERATED_MANIFEST.json').read_text()); entries=manifest['files']
  for f in files:
   match=[e for e in entries if e['path'].endswith(f)]
   assert len(match)==1,(f,len(match));p=base/f; actual=sha(p);assert actual==match[0]['sha256'];out.append({'file':str(p),'bytes':p.stat().st_size,'sha256':actual})
 return out
def nullcheck(parent,p):
 perm=p.get('null_receipt',p.get('receipt'))['P']; assert sorted(perm)==list(range(83))
 for i,(a,b) in enumerate(zip(parent['S'],p['S'])):
  assert collections.Counter(a)==collections.Counter(b)
  prefix=max(next((t for t,(x,y) in enumerate(zip(a,z)) if x!=y),min(len(a),len(z))) for j,z in enumerate(parent['S']) if j!=i)
  assert a[:prefix+1]==b[:prefix+1]
 for h in parent['H']:
  for i,at in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert p['S'][i][at:at+h['length']]==[perm[x] for x in parent['S'][i][at:at+h['length']]]

def run():
 t=time.monotonic(); dump('CONTROLS.json',tests());dump('AUTHENTICATION.json',auth()); print('auth controls',time.monotonic()-t,flush=True)
 allrows=[]; stats={}
 for name,base,pkt,rows,job in [('644',A,'generated/main/packets.jsonl','generated/main/rows.jsonl','generated/main/jobs.json'),('703',B,'generated/main_packets.jsonl','generated/main_rows.jsonl','generated/main_packets.jobs.json')]:
  start=time.monotonic(); jobs=json.loads((base/job).read_text()); jobids=collections.Counter((j['trial'],j.get('id'),j.get('null')) for j in jobs); seen=set(); role=collections.Counter();nullfail=0; pilot=[]; parents={}; lasttrial=None
  with open(base/pkt) as pf,open(base/rows) as rf:
   for pl,rl in zip(pf,rf,strict=True):
    p=json.loads(pl);r=json.loads(rl); assert (p['trial'],p['id'])==(r['trial'],r['id']); ident=(p['trial'],p['id']);assert ident not in seen;seen.add(ident)
    assert r.get('status','ok')=='ok';ss=p['S'];assert len(ss)==9 and sum(map(len,ss))==1027 and all(len(s)>12 and all(a!=b for a,b in zip(s,s[1:])) for s in ss)
    role[p['id']]+=1
    if p['id'].endswith('_NULL'):
     receipt=p.get('null_receipt',p.get('receipt',{}));assert receipt and p.get('status','ok')=='ok'; nullcheck(parents[(p['trial'],p['id'].removesuffix('_NULL'))],p)
    else: parents[(p['trial'],p['id'])]=p
    if p['id'] not in (['R_6_3','R_6_3_NULL','K0','K0_NULL'] if name=='644' else ['WF11','WF11_NULL','K0','K0_NULL']):continue
    raw,op=check(ss)
    row={'cohort':name,'trial':p['trial'],'role':p['id'],'language':p['language'],'book':str(p['book']['id']),'raw':raw,'removed':op[0],'dedup':op[1],'removed_opp':op[2],'dedup_opp':op[3]};allrows.append(row)
    if len(pilot)<18:pilot.append(row)
  stats[name]={'roles':dict(role),'unique_packets':len(seen),'jobs':len(jobs),'elapsed_seconds':time.monotonic()-start,'null_failures':nullfail,'job_keys_unique':len(jobids)}
  print(name,stats[name],flush=True)
 # enforce allocation and genuine missing-ID faults
 for name,expected in [('644',{'R_6_3':4096,'R_6_3_NULL':4096,'K0':4096}),('703',{'WF11':1024,'WF11_NULL':256,'K0':1024,'K0_NULL':256})]:
  for k,n in expected.items():assert stats[name]['roles'].get(k)==n,(name,k,stats[name]['roles'].get(k))
 groups=collections.defaultdict(list)
 for r in allrows:
  for split in ('all',r['language'],'book_'+r['book']):groups[(r['cohort'],r['role'],split)].append(r)
 tables={'/'.join(k):summarize(v) for k,v in sorted(groups.items())}
 # Stratify on book, resample whole blocks within each role and book.
 rng=random.Random(730);boots={}
 for key,vs in sorted(groups.items()):
  if key[2]!='all':continue
  by=collections.defaultdict(list)
  for x in vs:by[(x['language'],x['book'])].append(x)
  replicate=[]
  for _ in range(2000):
   chosen=[rng.choice(v) for v in by.values() for j in range(len(v))];n=len(chosen)
   replicate.append([sum(x['raw'][i]>=E[i] for x in chosen)/n for i in range(11)]+[sum(max(x['raw'])>=26 for x in chosen)/n])
  intervals=[]
  for i in range(12):
   a=sorted(x[i] for x in replicate); intervals.append([a[49],a[1949]])
  boots['/'.join(key)]={'replicates':2000,'book_strata':len(by),'inclusive_tail_fraction_95_interval':intervals,'seed':730}
 dump('ALLOCATION_AUDIT.json',stats);dump('TABLES.json',tables);dump('BOOTSTRAP.json',boots)
 with open(P/'generated/own_rows.jsonl','w') as f:
  for x in allrows:f.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
 print('total',time.monotonic()-t,flush=True)
if __name__=='__main__':run()
