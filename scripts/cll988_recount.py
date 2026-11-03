"""Separate-code call census, input parsing, witness paths and result recount.

The CL checker is unchanged981 independent literal physical code. Fallback
witnesses are replayed in their original coordinate chart, not the981 chart.
"""
from cll988_common import *
from lfn981_independent import replay as cl_replay

def parse_input(path,original):
 values=list(map(float,Path(path).read_text().split()));at=0
 def get():
  nonlocal at
  x=int(values[at]);at+=1;return x
 N,A,B,base=get(),get(),get(),get();cap=values[at];at+=1
 lim,mode,fault,skip=get(),get(),get(),get();retain=0
 if not original:flags,horizon,budget,retain=get(),get(),get(),get()
 domains=[]
 for _ in range(4):n=get();domains.append([get()for _ in range(n)])
 fixed=[get()for _ in range(N)]
 if retain:truth=[get()for _ in range(N)]
 ct=[];crib=[]
 for _ in range(B):
  n,c=get(),get();ct.append([get()for _ in range(n)]);crib.append([get()for _ in range(c)])
 assert at==len(values)
 return dict(N=N,A=A,B=B,base=base,cap=cap,limit=lim,mode=mode,fault=fault,skip=skip,domains=domains,fixed=fixed,ct=ct,crib=crib)

def main():
 clock('stage6_recount_before');rows=[json.loads(x)for x in(R/'CALLS988.jsonl').read_text().splitlines()];seen={};superseded=[];witnesses=0;chars=0;proofchars=0;proofs=set();intentional=0;current=[]
 repair=read(R/'CONTROL_ACCOUNTING_REPAIR988.json');duplicate_names=set(repair['duplicate_names'])
 for row in rows:
  name=row['name'];ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert sha(ip)==row['input_sha256']
  if sha(op)!=row['output_sha256']:
   assert name in duplicate_names
   superseded.append(row);continue
  if name in seen:
   # Two actual calls can have identical raw bytes; still count both calls but
   # parse/replay their common witness only once.
   assert row['output_sha256']==seen[name];continue
  seen[name]=row['output_sha256'];current.append(row)
  raw=[json.loads(x)for x in op.read_text().splitlines()];summary=raw[-1];hs=raw[:-1];assert summary['summary']and summary['hits']==len(hs)==row['hits']
  for key in ['words','nodes','branches','prefix_rejected','hits','legal_keywords','exhaustive','status','seconds']:assert summary[key]==row[key],(name,key)
  p=parse_input(ip,row.get('original',False));assert p['cap']==row['cap_seconds']
  if row['exhaustive']and p['fault']!=2:assert row['words']==math.prod(map(len,p['domains']))
  observed=sorted(set(flatten(p['ct'])))
  for h in hs:
   assert len(h['w'])==4 and all(v in d for v,d in zip(h['w'],p['domains']))
   if sorted(h['q'])!=list(range(p['N'])):
    assert p['fault']==1 and 'fault_naming_mutant'in name;intentional+=1;continue
   assert all(q<0 or q==h['q'][y]for y,q in enumerate(p['fixed']))
   assert list(map(len,h['text']))==list(map(len,p['ct']))
   assert all(b[:len(c)]==c for b,c in zip(h['text'],p['crib']))
   key=(row.get('model','CL'),p['N'],p['A'],digest(p['ct']),tuple(h['w']),tuple(h['q'][y]for y in observed),tuple(map(tuple,h['text'])))
   if key not in proofs:
    if row.get('model'):
     from cll988_fallback import independent_physical
     proofchars+=independent_physical(row['model'],h['w'],h['q'],h['text'],p['ct'])
    else:proofchars+=cl_replay(h['w'],h['q'],h['text'],p['ct'],p['N'],p['A'])
    proofs.add(key)
   witnesses+=1;chars+=sum(map(len,h['text']))
 # Reconstruct every final reduced complete key/text set from raw records.
 control=read(R/'CONTROLS988.json');sets=0
 for case in control['tiny']:
  for variant in case['variants']:
   name=f"controls_r2_tiny{case['case']}_{variant}";h=[json.loads(x)for x in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()][:-1]
   keys={(tuple(x['w']),tuple(x['q']),tuple(map(tuple,x['text'])))for x in h};fingerprint=hashlib.sha256(repr(sorted(keys)).encode()).hexdigest()
   assert fingerprint==case['set_sha256']and len(keys)==case['legal'];sets+=1
 dev=read(R/'DIAGNOSTIC988.json');dc=[r for r in rows if r['name'].startswith('dev_')];assert len(dc)==28
 completed=[]
 for i in range(4):
  a=next(x for x in dc if x['name']==f'dev_{i}_all');b=next(x for x in dc if x['name']==f'dev_{i}_baseline');completed.append(a['exhaustive']and a['wall_seconds']<60)
  published=next(x for x in dev['rows']if x['plant']==i)['variants']['all'];assert published['nodes']==a['nodes']and abs(published['main_node_ratio']-b['nodes']/max(1,a['nodes']))<1e-9
 gain=all(next(x for x in dev['rows']if x['plant']==i)['variants']['all']['main_node_ratio']>=10 for i in range(4));label='LOOKAHEAD_NO_GAIN'if not any(completed)or not gain else'SUBTREE_CUT'if all(completed)else'SUBTREE_PARTIAL';assert label==dev['label']
 fbrecount=None
 if(R/'FALLBACK988.json').exists():
  fb=read(R/'FALLBACK988.json');fc=[x for x in rows if x['name'].startswith('fb_')];assert len(fc)==fb['calls']==32
  for modelrow in fb['rows']:
   checks=[]
   for r in modelrow['results']:
    s=next(x for x in fc if x['name']==r['call']);h=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()][:-1]
    parent=r['call'].rsplit('_',2)[0];ans=read(G/'answers'/(parent+'.json'));chosen=min(h,key=lambda x:(x['w'],x['q']))if h else None;exact=bool(chosen and chosen['text']==ans['source']['plaintext']and s['exhaustive']);assert exact==r['exact'];checks.append(dict(rung=r['rung'],kind=r['kind'],exact=exact,status=s['status']))
   for rung,field,good,bad in [('whole','whole_label','W_TIGHT','W_SLOW'),('sw','sw_label','SW_RECOVERS','SW_SLOW')]:
    rr=[x for x in checks if x['rung']==rung];ok=all(x['exact']if x['kind']=='plant'else x['status']=='EMPTY'for x in rr);assert modelrow[field]==(good if ok else bad)
  # Independent scalar null/frame/provenance recount from retained packets.
  pp=read(G/'inputs'/'fallback_packets.json');certs=read(R/'FALLBACK_NULL_CERTIFICATES988.json');nullchecks=0;sourcechars=0
  for packet in pp:
   ans=read(G/'answers'/(packet['name']+'.json'));text=ans['source']['plaintext'];parent=packet['ct'];null=packet['null'];model=packet['model']
   assert [len(x)for x in parent]==L==[len(x)for x in null]
   for b in range(9):
    assert collections.Counter(parent[b])==collections.Counter(null[b]);assert parent[b][:OPEN[b]+1]==null[b][:OPEN[b]+1];assert all(x!=y for x,y in zip(null[b],null[b][1:]))
   for b,c,n in TREE:assert null[b][:n]==null[c][:n]and null[b][n]!=null[c][n]
   def iso(a,b):
    ab={};ba={}
    for x,y in zip(a,b):
     assert x not in ab or ab[x]==y;assert y not in ba or ba[y]==x;ab[x]=y;ba[y]=x
   for b,start,c,other,n in ans['source']['pairs']:iso(null[b][start:start+n],null[c][other:other+n])
   cert=next(x for x in certs if x['model']==model and x['plant']==packet['i']);assert digest(parent)==cert['parent_sha256']and digest(null)==cert['null_sha256']and parent!=null
   for witness in cert['witnesses']:
    b,c=witness['body_pair'];left,right=witness['starts'];n=witness['length'];iso(null[b][left:left+n],null[c][right:right+n])
   book=(G/'books'/f"A27_{ans['source']['book']}.txt").read_text();reconstructed=[[None]*n for n in L]
   for win in ans['source']['windows']:
    part=book[win['offset']:win['offset']+win['length']]
    for j,ch in enumerate(part):
     a=ABC.index(ch);b=win['body'];t=win['start']+j;assert reconstructed[b][t]in(None,a);reconstructed[b][t]=a
   assert reconstructed==text;sourcechars+=sum(map(len,text));nullchecks+=1
  fbrecount=dict(null_certificates_recounted=nullchecks,source_characters_reconstructed=sourcechars,calls=len(fc),models=len(fb['rows']),plant_calls=sum(x['name'].endswith('_plant')for x in fc),null_calls=sum(x['name'].endswith('_null')for x in fc),keys=sum(x['hits']for x in fc),caps=sum(not x['exhaustive']for x in fc))
 seals={}
 for path in sorted(R.glob('*SEAL988.json')):
  obj=read(path)
  for name,h in obj.get('outputs',{}).items():assert sha(G/'outputs'/(name+'.jsonl'))==h
  seals[path.name]=sha(path)
 # Authenticate historical pins without opening/parsing Eye values.
 pins=read(R/'PINS988.json');changed=[]
 for rel,row in pins['files'].items():
  if sha(row['path'])!=row['sha256']:changed.append(rel)
 assert not changed,changed
 bystatus=collections.Counter(r['status']for r in rows)
 result=dict(status='PASS',actual_call_rows=len(rows),distinct_raw_call_names=len(seen),superseded_raw_calls=len(superseded),superseded_summaries_preserved=True,statuses=dict(bystatus),intentional_invalid_mutant_witnesses=intentional,intentional_invalid_mutant_call_witnesses=sum(r['hits']for r in rows if 'fault_naming_mutant'in r['name']),valid_witnesses=witnesses,witness_characters=chars,distinct_physical_proofs=len(proofs),physical_proof_characters=proofchars,complete_reduced_sets=sets,development_calls=len(dc),development_label=label,fallback=fbrecount,seals=seals,historical_pins_unchanged=True,eye_values_parsed=False)
 write(R/'RECOUNT988.json',result);print(canon(result),flush=True);clock('stage6_recount_checkpoint',calls=len(rows),witnesses=witnesses)
if __name__=='__main__':main()
