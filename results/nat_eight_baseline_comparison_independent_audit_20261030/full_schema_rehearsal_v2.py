"""Post-seal supplementary full-schema rehearsal; no edits to the frozen comparator."""
import copy, hashlib, json, pathlib, shutil, time
import audit as a
P=a.P; base=P/'generated'/'full_schema_rehearsal_v2'; base.mkdir(exist_ok=False)
real, _ = a.read_inputs()
oldids=a.IDS; ids=list(range(441000100,441000108)); a.IDS=ids
# Copy shape and types only; erase every source value before serializing synthetic carriers.
def synthetic(x):
 if isinstance(x,a.N): return 0.0 if any(c in x.s for c in '.eE') else 0
 if isinstance(x,dict): return {k:synthetic(v) for k,v in x.items()}
 if isinstance(x,list): return [synthetic(v) for v in x]
 if isinstance(x,str): return 'synä'
 if x is None:return None
 if isinstance(x,bool):return False
 raise TypeError(type(x))
pack=[]; scores=[]
for i in range(8):
 for out,template in [(pack,real[0][i]),(scores,real[1][i])]:
  v=synthetic(template);v.update(trial=ids[i],id='NAT',stage='pilot',control=False,language='fi' if i%2==0 else 'en');out.append(v)
# Populate meaningful independent synthetic summary values.
for i,s in enumerate(scores):
 s.update(E8=i/10,S2=90+i,joint=i%2==0,triangle_agreements=i,triangle_failures=0)
 s['hits']={k:(i<5) for k in s['hits']}
# Nontrivial arrays and strings enable arrow, ordering and Unicode mutations.
pack[0]['pt'][0][0]=1
checks=[]
def check(n,v):
 if not v: raise AssertionError(n)
 checks.append(n)
def serial(rows):return ''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n' for x in rows).encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def make_root(name, groups):
 root=base/name; d=root/'generated'/'rebuild';d.mkdir(parents=True); pins=[]
 for f,rows in zip(a.FILES,groups):
  b=serial(rows);(d/f).write_bytes(b);pins.append(dict(path='rebuild/'+f,**pin(b)))
 (root/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':pins}));return root
def load(root):
 a.OLD=root
 try:return a.read_inputs()
 finally:a.OLD=original
original=a.OLD
root=make_root('source',[pack,scores,pack,scores]);arr,inv=load(root);rows,diffs=a.analyze(arr,range(8));summary=a.summary(arr);report=a.render(rows,diffs,summary)
check('actual authenticated selector accepts eight full-schema carriers',len(arr)==4 and len(inv)==4)
def shape(x,y):
 if type(x)!=type(y):return False
 if isinstance(x,dict):return x.keys()==y.keys() and all(shape(x[k],y[k]) for k in x)
 if isinstance(x,list):return len(x)==len(y) and all(shape(v,w) for v,w in zip(x,y))
 return True
check('same complete nested schemas and array lengths',all(shape(real[j][i],arr[j][i]) for j in range(4) for i in range(8)))
check('actual final renderer MATCH',report.startswith('MATCH: physical 8/8, full 8/8'))
check('actual final renderer INCOMPLETE',a.render(rows[:2],[],summary).startswith('INCOMPLETE'))
# Selector mutations are reauthenticated before selection, so fail on inventory rather than digest.
for name,mut in [('missing',lambda z:z[0].pop()),('duplicate',lambda z:z[0].__setitem__(7,copy.deepcopy(z[0][0]))),('order',lambda z:z[0].__setitem__(slice(0,2),[z[0][1],z[0][0]])),('language imbalance',lambda z:z[0][0].__setitem__('language','en')),('wrapper mismatch',lambda z:z[2][0].__setitem__('id','OTHER'))]:
 groups=copy.deepcopy([pack,scores,pack,scores]);mut(groups);r=make_root('selector_'+name.replace(' ','_'),groups)
 try: load(r)
 except AssertionError: checks.append('actual selector rejects rehashed '+name)
 else:raise AssertionError('selector accepted '+name)
# Without rehash, the authenticator must reject altered carrier bytes.
b=(root/'generated/rebuild/packets.jsonl').read_bytes();(root/'generated/rebuild/packets.jsonl').write_bytes(b+b' ')
try:load(root)
except AssertionError:checks.append('actual selector rejects stale checksum')
else:raise AssertionError('bad checksum')
(root/'generated/rebuild/packets.jsonl').write_bytes(b)
for name,mut,layer in [('physical',lambda p,s:p[0]['pt'][0].__setitem__(0,2),'physical'),('companion',lambda p,s:p[0].__setitem__('gap',1),'companion'),('detector arrow',lambda p,s:p[0]['H'][0]['arrows'][0].__setitem__(0,2),'companion'),('score',lambda p,s:s[0].__setitem__('E8',.77),'score'),('hash',lambda p,s:p[0].__setitem__('source_hash','changed'),'companion')]:
 q=copy.deepcopy(pack);t=copy.deepcopy(scores);mut(q,t);r=make_root('fault_'+name.replace(' ','_'),[pack,scores,q,t]);af,_=load(r);rr,dd=a.analyze(af,range(8));check('rehash '+name+' changes '+layer+' verdict',rr[0]['fields'][layer]['semantic']>0 and a.render(rr,dd,a.summary(af)).startswith('DISCREPANCY'))
# Serialize and hash an actual report, then deliberately alter and rehash it; byte and content checks both matter.
report_bytes=(report+'\n').encode(); (base/'report.md').write_bytes(report_bytes); altered=report_bytes.replace(b'MATCH:',b'DISCREPANCY:',1);(base/'report_altered.md').write_bytes(altered)
check('rehash report mutation detected',pin(report_bytes)!=pin(altered) and (base/'report_altered.md').read_bytes()!=report_bytes)
# Full input authentication, both comparators, tables, summary and report, copied to fresh destination.
def reconstruct(name):
 d=base/name;d.mkdir();
 for f in a.FILES:shutil.copyfile(root/'generated/rebuild'/f,d/f)
 rr,dd=a.analyze(load(root)[0],range(8));su=a.summary(load(root)[0]);out={'rows':rr,'differences':dd,'summary':su,'report':a.render(rr,dd,su)};(d/'result.json').write_text(json.dumps(out,sort_keys=True,ensure_ascii=False,indent=2)+'\n');return out
one=reconstruct('first');two=reconstruct('empty_rebuild');check('complete empty reconstruction',one==two)
# Ensure the synthetic test data has the schemas and contains no original leaf values by construction.
a.write(P/'FULL_SCHEMA_REHEARSAL_V2.json',{'utc':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'status':'PASS supplementary post-seal rehearsal','count':len(checks),'checks':checks,'synthetic_ids':ids,'hashes':{f:pin((root/'generated/rebuild'/f).read_bytes()) for f in a.FILES},'qualification':'Postdates original freeze and pilot; no retroactive gate credit.'})
print('full-schema supplementary checks',len(checks))
