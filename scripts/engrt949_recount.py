"""Separate saved-output recount; stdlib, no engine/search/model imports."""
import json,hashlib,itertools,math,time,datetime,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/engine_redteam_20261102'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def dig(x):return hashlib.sha256(canon(x).encode()).hexdigest()
ROUTES=list(itertools.permutations(range(6)))
def stable(w):return tuple(sorted(range(6),key=lambda j:(w[j],j)))
def routecount(A,route,fixed):
 desc=[0]
 for i in range(1,6):desc.append(desc[-1]+int(route[i-1]>route[i]))
 limit=A-desc[-1];anchors=[(-1,0)]
 for i,j in enumerate(route):
  if fixed[j]>=0:
   x=fixed[j]-desc[i]
   if not 0<=x<limit:return 0
   anchors.append((i,x))
 anchors.append((6,limit-1));count=1
 for (p,lo),(q,hi)in zip(anchors,anchors[1:]):
  if lo>hi:return 0
  free=q-p-1;count*=math.comb(hi-lo+free,free)
 return count

def rank(A,w):
 q=stable(w);des=[0]
 for i in range(1,6):des.append(des[-1]+int(q[i-1]>q[i]))
 y=[w[j]-d for j,d in zip(q,des)];N=A-des[-1];at=0;lo=0
 for i,v in enumerate(y):
  remaining=5-i
  for x in range(lo,v):at+=math.comb(N-x+remaining-1,remaining)
  lo=v
 return at

def run():
 start=time.monotonic();now=datetime.datetime.now(datetime.timezone.utc);origin=datetime.datetime.fromisoformat(os.environ.get('ENGRT949_START_UTC','2026-11-02T22:57:04+00:00'));assert(now-origin).total_seconds()<12600
 clock=R/'CLOCK.jsonl'
 with clock.open('a')as f:f.write(canon(dict(stage='stage6_recount_before',utc=now.isoformat(),awake_seconds=(now-origin).total_seconds()))+'\n')
 freeze=read(R/'PACKETS.json');compare=read(R/'COMPARE.json');depth=read(R/'DEPTH_COMPARE.json');mutants=read(R/'MUTANTS.json')
 if(R/'SUPPLEMENT_PACKETS.json').exists():
  extra=read(R/'SUPPLEMENT_PACKETS.json');assert extra['main_freeze_unchanged_sha256']==sha(R/'PACKETS.json');assert read(R/'VERDICT_SUPPLEMENT.json')['label']=='ENGINE_SOUND';freeze['rows']+=extra['rows'];freeze['domains']+=extra['domains'];compare['rows']+=read(R/'COMPARE_SUPPLEMENT.json')['rows'];depth['rows']+=read(R/'DEPTH_COMPARE_SUPPLEMENT.json')['rows']
 bydomain={x['id']:x for x in freeze['domains']};bydepth={x['id']:x for x in depth['rows']};outrows=[]
 lengths=[98,102,117,101,136,123,118,119,113];source_cache={}
 for p in freeze['rows']:
  assert sha(R/p['path'])==p['sha256'];packet=read(R/p['path']);A=packet['A'];assert list(map(len,packet['ciphertext']))==lengths and all(type(v)is int and 0<=v<83 for body in packet['ciphertext']for v in body)
  if 'provenance'in packet:
   alphabet='abcdefghijklmnopqrstuvwxyz'+('äöå'if A==30 else'')+' ';covered=set()
   for window in packet['provenance']:
    bid=window['book']
    if bid not in source_cache:source_cache[bid]=(R/f'generated/books/text{bid}.txt').read_text()
    text=source_cache[bid];s=window['source_start'];n=window['length'];b=window['body'];t=window['target_start'];actual=''.join(alphabet[v]for v in packet['plaintext'][b][t:t+n]);assert actual==text[s:s+n]and(s==0 or text[s-1]==' ')
    assert actual[-1]==' 'if t+n<lengths[b]else actual[-1]!=' 'and text[s+n]==' '
    covered.update((b,j)for j in range(t,t+n))
   assert len(covered)==1027
 assert len(compare['rows'])==len(freeze['domains']) and len(bydepth)==len(freeze['domains'])
 for row in compare['rows']:
  d=bydomain[row['id']];A=d['A'];keys=[tuple(x)for x in read(R/d['key_file'])];assert sha(R/d['key_file'])==d['key_sha256'];assert len(set(keys))==len(keys)==d['keys']==row['keys'];labelset={tuple(l)for l in d['labels']}
  for k in keys:
   assert (ROUTES.index(stable(k[:6])),k[6],k[7])in labelset
   assert all(v<0 or v==k[j]for j,v in enumerate(d['fixed']))and all(0<=v<d['domain']for v in k[:6])
  if d['kind']=='supplied2_full_alphabet_selected_labels':
   expected=sum(routecount(A,ROUTES[r],d['fixed'])for r,m,o in d['labels']);assert len(keys)==expected
  else:
   assert len(keys)==d['hi']-d['lo'] and sorted(rank(A,k[:6])for k in keys)==list(range(d['lo'],d['hi']))
  a=read(R/row['independent_output']);b=read(R/row['engine_output']);assert sha(R/row['independent_output'])==row['independent_sha256']and sha(R/row['engine_output'])==row['engine_sha256']
  aset={tuple(x)for x in a['key_text']};bset={tuple(x)for x in b['key_text']};assert len(aset)==len(a['key_text'])and len(bset)==len(b['key_text']);assert aset==bset and a['texts']==b['texts']
  for h,plain in a['texts'].items():assert dig(plain)==h and len(plain)==1027 and all(0<=x<A for x in plain)
  assert {tuple(x[:8])for x in a['key_text']}<=set(keys)
  dr=bydepth[row['id']];dd=read(R/dr['depth_output']);assert sha(R/dr['depth_output'])==dr['depth_sha256'];assert len(dd['depths'])==len(keys);assert all(len(x)==9 for x in dd['depths'])
  complete={tuple(k):v for lev,k,v in a['profiles']if lev==8};assert len(complete)==len(keys)and[complete[k]for k in keys]==dd['depths'];assert dig(a['profiles'])==dd['profiles_sha256']==dr['profile_sha256']
  assert len(aset)==row['independent_legal']==row['engine_legal']==row['physical_reencryptions'];assert b['stats'][0]==len(keys)and b['stats'][7]==0
  outrows.append(dict(id=row['id'],A=A,rule=row['rule'],packet=row['packet'],keys=len(keys),legal=len(aset),distinct_texts=len(a['texts']),zero_keys=not aset,full_width_shard=d['kind']=='full_width_shard',profile_records=len(a['profiles']),body_depth_cells=len(keys)*9))
 perA={str(A):dict(packets=len({x['packet']for x in outrows if x['A']==A}),domains=sum(x['A']==A for x in outrows),keys=sum(x['keys']for x in outrows if x['A']==A),legal_key_records=sum(x['legal']for x in outrows if x['A']==A),zero_domains=sum(x['zero_keys']for x in outrows if x['A']==A),shards=sum(x['full_width_shard']for x in outrows if x['A']==A),depth_cells=sum(x['body_depth_cells']for x in outrows if x['A']==A))for A in [27,30]}
 perrule={f'A{A}_{rule}':dict(keys=sum(x['keys']for x in outrows if x['A']==A and x['rule']==rule),legal=sum(x['legal']for x in outrows if x['A']==A and x['rule']==rule),domains=sum(x['A']==A and x['rule']==rule for x in outrows))for A in [27,30]for rule in ['T1','H2','H3','B3','L1','B2']}
 assert sum(x['caught']for x in mutants['rows'])==mutants['caught']>=10
 for p in read(R/'PINS.json')['pins']:assert sha(ROOT/p['path'])==p['sha256']
 for p in read(R/'INDEPENDENT_SOURCE_SEAL.json')['files']:assert sha(ROOT/p['path'])==p['sha256']
 labels=read(R/'LABEL_COMPARE.json');assert labels['label']=='PASS'and len(labels['rows'])==len(freeze['rows'])and all(x['labels_exact']for x in labels['rows'])
 for x in labels['rows']:
  data=read(R/x['output']);assert sha(R/x['output'])==x['sha256']and len(data)==x['labels']
  expected=sum(routecount(x['A'],ROUTES[r],[-1]*6)for r,m,o in data);assert expected==x['full_unknown_keyword_keys']
 seconds=time.monotonic()-start
 result=dict(label='PASS',verdict=read(R/'VERDICT.json')['label'],per_alphabet=perA,per_rule=perrule,packets=len(freeze['rows']),domains=len(outrows),keys=sum(x['keys']for x in outrows),legal_key_records=sum(x['legal']for x in outrows),prefix_records=sum(x['profile_records']for x in outrows),body_depth_cells=sum(x['body_depth_cells']for x in outrows),zero_domains=sum(x['zero_keys']for x in outrows),caught_mutants=mutants['caught'],mutants=len(mutants['rows']),source_pins_unchanged=True,sealed_independent_sources_unchanged=True,all_label_sets_equal=True,affine_route_tests=labels['all_nominal_affine_route_checks'],seconds=seconds)
 (R/'RECOUNT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 used=sum(json.loads(s)['seconds']for s in(R/'MACHINE.jsonl').read_text().splitlines());assert used+seconds<6000
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(stage='stage6_independent_saved_output_recount',seconds=seconds,total_seconds=used+seconds))+'\n')
 now=datetime.datetime.now(datetime.timezone.utc)
 with clock.open('a')as f:f.write(canon(dict(stage='stage6_recount_checkpoint',utc=now.isoformat(),awake_seconds=(now-origin).total_seconds(),machine_seconds=used+seconds))+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':run()
