#!/usr/bin/env python3
"""Independent pairwise-equality and interval audit of the sealed export."""
import hashlib,json,pathlib
P=pathlib.Path(__file__).resolve().parent
raw=(P/'generated/source_cache.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
d=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];body=[d[n]['values'][1:] for n in names]
cat=json.loads((P/'CATALOGUE_273.json').read_bytes());cuts=[0,24,24,2,5,5,9,20,20];fixed=[24,24,24,5,9,5,20,20,20];o=json.loads((P/'generated/atlas_sealed.json').read_bytes());assert len(o['rows'])==len(cat)==18
# This oracle uses all position pairs, without the constructor's map/signature code.
def equal(a,b):return len(a)==len(b) and all((a[i]==a[j])==(b[i]==b[j]) for i in range(len(a)) for j in range(i))
def signature(a):return [next(j for j in range(i+1) if a[j]==x) for i,x in enumerate(a)]
def canonical(a):
 order=[]
 for x in a:
  if x not in order:order.append(x)
 return [order.index(x) for x in a]
def obstruction(a,b,base,ob):
 f=dict(base);rev={v:k for k,v in base};found=None
 for x,y in zip(a,b):
  if x in f and f[x]!=y or y in rev and rev[y]!=x:
   found={'source':x,'target':y,'source_expected':f.get(x),'target_expected_source':rev.get(y)};break
  f[x]=y;rev[y]=x
 assert found==ob
counts={'cores':0,'core_maximality':0,'reset_maximality':0,'flank_rows':0,'literal_contexts':0}
for p,r in zip(cat,o['rows']):
 i,j=p['i'],p['j'];a,b=body[i],body[j];s,t=p['start'],p['other_start'];e,u=p['end'],p['other_end'];x,y=a[s:e],b[t:u]
 assert s>=cuts[i] and t>=cuts[j] and len(x)>=24 and sum(v==w for v,w in zip(x,y))*4<=len(x) and len(x)-len(set(x))>=3
 assert r['fixed_opening_cuts']==[fixed[i],fixed[j]] and r['detector_cuts']==[cuts[i],cuts[j]] and r['start_minus_fixed_cuts']==[s-fixed[i],t-fixed[j]] and r['start_minus_detector_cuts']==[s-cuts[i],t-cuts[j]]
 assert r['id']==p['id'] and r['coordinates']==[[s,e],[t,u]] and r['offset']==t-s==p['offset'] and len(x)==len(y)==p['length']
 assert equal(x,y) and canonical(x)==r['core_signature']==canonical(y)
 assert sorted(set(zip(x,y)))==[tuple(z) for z in p['arrows']]==[tuple(z) for z in r['forward_map']]
 assert sorted(set(zip(y,x)))==[tuple(z) for z in r['inverse_map']]
 assert r['distinct']==len(set(x))==p['distinct'] and r['repeat_constraints']==len(x)-len(set(x)) and r['literal_equalities']==sum(v==w for v,w in zip(x,y))==p['literal_equalities'];counts['cores']+=1
 prefix=0
 while prefix<min(len(a),len(b)) and a[prefix]==b[prefix]:prefix+=1
 pr=r['common_reset_prefix'];assert pr['index']==prefix and pr['kind']==('boundary' if prefix==min(len(a),len(b)) else 'mismatch')
 if pr['kind']=='mismatch':assert (pr['source'],pr['target'])==(a[prefix],b[prefix])
 else:assert pr['source_end']==(prefix==len(a)) and pr['target_end']==(prefix==len(b))
 lit=0
 while lit<min(s,t) and a[s-lit-1]==b[t-lit-1]:lit+=1
 assert r['literal_aligned_preceding_suffix']==lit
 end=r['preceding_termination'];assert end['kind']==('boundary' if lit==min(s,t) else 'mismatch')
 if end['kind']=='boundary':assert end['source_end']==(lit==s) and end['target_end']==(lit==t)
 else:assert (end['source'],end['target'],end['source_index'],end['target_index'])==(a[s-lit-1],b[t-lit-1],s-lit-1,t-lit-1)
 counts['literal_contexts']+=1
 for side in ['left','right']:
  aa=a[:s][::-1] if side=='left' else a[e:];bb=b[:t][::-1] if side=='left' else b[u:];avail=min(len(aa),len(bb))
  def flank(z,k):return z[:k][::-1] if side=='left' else z[:k]
  def full(k):return (flank(aa,k)+x,flank(bb,k)+y) if side=='left' else (x+flank(aa,k),y+flank(bb,k))
  c=r[side]['core'];k=c['length'];assert k<=avail and equal(*full(k)) and (k==avail or not equal(*full(k+1)))
  term=c['termination'];assert (term['kind']=='boundary')==(k==avail)
  if k==avail:assert term['source_end']==(k==len(aa)) and term['target_end']==(k==len(bb))
  else:
   f=dict(p['arrows']);rev={v:k for k,v in p['arrows']}
   for z,w in zip(aa[:k],bb[:k]):f[z]=w;rev[w]=z
   v,w=aa[k],bb[k];assert term=={'kind':'conflict','source':v,'target':w,'source_expected':f.get(v),'target_expected_source':rev.get(w)} and (v in f and f[v]!=w or w in rev and rev[w]!=v)
  counts['core_maximality']+=1
  z=r[side]['reset'];k=z['length'];fa,fb=flank(aa,k),flank(bb,k);assert equal(fa,fb) and (k==avail or not equal(flank(aa,k+1),flank(bb,k+1)))
  assert z['source_signature']==canonical(fa) and z['target_signature']==canonical(fb)
  assert z['compatible_with_core']==equal(*full(k));obstruction(fa,fb,p['arrows'],z['concatenation_obstruction'])
  term=z['termination'];assert (term['kind']=='boundary')==(k==avail)
  if k==avail:assert term['source_end']==(k==len(aa)) and term['target_end']==(k==len(bb))
  else:assert (term['next_source'],term['next_target'])==(aa[k],bb[k])
  counts['reset_maximality']+=1
  for q in r[side]['table']:
   k=min(q['requested'],avail);fa,fb=flank(aa,k),flank(bb,k)
   assert q['available_source']==len(aa) and q['available_target']==len(bb) and q['used']==k and q['clipped']==(k<q['requested'])
   assert q['source_signature']==canonical(fa) and q['target_signature']==canonical(fb) and q['reset_equal']==equal(fa,fb) and q['core_compatible']==equal(*full(k))
   obstruction(fa,fb,p['arrows'],q['obstruction']);counts['flank_rows']+=1
print(json.dumps(counts,sort_keys=True));(P/'INDEPENDENT_AUDIT.json').write_text(json.dumps({'status':'PASS','counts':counts,'oracle':'pairwise equality kernels, independently implemented literal slices, conflict replay and boundaries','source_original_reads':0},indent=2,sort_keys=True)+'\n')
