import json,pathlib,collections,random,hashlib
import numpy as np
D=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon35_20261030/generated/main')
jobs=json.loads((P/'jobs.json').read_text()); trials=sorted(q['trial'] for q in jobs if q['id']=='K0'); assert len(trials)==len(set(trials))==8192
selected=set(trials[:128]); groups={}; ticks=np.zeros((9,136,3,5),dtype=np.int64); bybody=np.zeros((9,3,5),dtype=np.int64); total=np.zeros((3,5),dtype=np.int64); ref=np.zeros((3,5),dtype=np.int64); original128=np.zeros((3,5),dtype=np.int64); audit=[]; seen=set(); balance=collections.Counter(); splits=collections.Counter(); examples=[]
def counts(a):
 x=np.asarray(a,dtype=np.int64); return np.array([np.bincount(x//25,minlength=5),np.bincount(x//5%5,minlength=5),np.bincount(x%5,minlength=5)])
def addgroup(k,c):
 if k not in groups:groups[k]=np.zeros((3,5),dtype=np.int64)
 groups[k][:]+=c
# Mutation exercises the actual allocation/consumer.
test=counts([0,1,2]); changed=counts([25,1,2]); assert not np.array_equal(test,changed) and (changed-test).tolist()==[[-1,1,0,0,0],[0]*5,[0]*5]
with (P/'packets.jsonl').open() as f,(P/'rows.jsonl').open() as r:
 for ln,(a,b) in enumerate(zip(f,r),1):
  p=json.loads(a); row=json.loads(b)
  assert (p['id'],p['trial'],p['stage'],p['control'])==(row['id'],row['trial'],row['stage'],row['control']),ln
  if p['id']!='K0':continue
  t=p['trial']; assert t in trials and t not in seen;seen.add(t)
  assert p['book']==row['book'] and p['language']==row['language']; S=p['S']; pt=p['pt']; assert len(S)==len(pt)==9
  lang=p['language']; book=str(p['book']['id']); balance[(lang,book)]+=1
  perm=list(range(83));random.Random(728000000+t).shuffle(perm)
  third=[[0]*5 for _ in range(3)]
  for i,(s,plain) in enumerate(zip(S,pt)):
   assert len(s)==len(plain)==[98,102,117,101,136,123,118,119,113][i]
   assert all(type(x)==int and 0<=x<83 for x in s)
   split=max(next((k for k,(x,y) in enumerate(zip(plain,other)) if x!=y), min(len(plain),len(other))) for j,other in enumerate(pt) if i!=j)
   splits[(i,split)]+=1; c=counts(s);total[:]+=c;bybody[i]+=c
   addgroup('language:'+lang,c);addgroup('book:'+lang+':'+book,c);addgroup('body:'+str(i),c)
   addgroup('shared_opening',counts(s[:split]));addgroup('after_last_split',counts(s[split:]));addgroup('body:'+str(i)+':shared_opening',counts(s[:split]));addgroup('body:'+str(i)+':after_last_split',counts(s[split:]))
   for tick,x in enumerate(s):
    for d,v in enumerate((x//25,x//5%5,x%5)):ticks[i,tick,d,v]+=1;third[d][v]+=1
   if t in selected: original128[:]+=c;ref[:]+=counts([perm[x] for x in s])
  if len([x for x in audit if x['language']==lang])<8:
   assert third==sum((counts(s) for s in S),np.zeros((3,5),dtype='int64')).tolist()
   audit.append({'trial':t,'language':lang,'book':book,'third_literal_recount':third})
 # verify no trailing lines
 assert f.readline()=='' and r.readline()==''
assert seen==set(trials) and len(audit)==16
U=counts(list(range(83))).tolist()
out={'packets':len(seen),'joined':len(seen),'characters':int(total[0].sum()),'all':total.tolist(),'uniform_S_numerators_over_83':U,'uniform_cube_each_digit': '1/5','groups':{k:v.tolist() for k,v in sorted(groups.items())},'ticks':ticks.tolist(),'opening_split_counts':{f'{i}:{s}':n for (i,s),n in sorted(splits.items())},'balance':{f'{a}:{b}':n for (a,b),n in sorted(balance.items())},'renaming':{'selection':'128 lowest K0 trial IDs','seed':'Python random.Random(728000000 + trial), shuffle 0..82 once per packet shared across all bodies','original':original128.tolist(),'renamed':ref.tolist()},'third_recounts':audit,'mutation_detected':True}
(D/'CENSUS.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
print('done',len(seen),out['characters'],out['all'],U,flush=True)
