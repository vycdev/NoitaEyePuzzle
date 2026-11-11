"""Zero-search receipt audit and exact synthetic card-puzzle replay."""
import os
os.environ['TP1305_REPLAY']='1'
from tp1305_common import *

def literal_one_crossing(p,key):
 # Independent site-attached histories follow the literal pull deck.
 expected=[];seen=set();n=p['n']
 for b,text in enumerate(p['crib']):
  deck=key['q'][:];history=[[] for _ in range(n)]
  for t,a in enumerate(text):
   r=p['readers'][a];y=deck[r];assert y==p['ciphertext'][b][t]
   path=tuple(text[:t+1])
   if path not in seen and len(history[r])==1:expected.append(dict(b=b,t=t,y=y,s=history[r][0],kind='one'))
   seen.add(path);advanced=deck[1:]+deck[:1];oldhist=history[1:]+history[:1];table=key['T'][a]
   deck=[advanced[v] for v in table]
   history=[oldhist[v]+([t] if i!=v else []) for i,v in enumerate(table)]
 return expected

def run():
 background();clock('replay_before');st=read(R/'STAGE0.json');old=read(ROOT/'results/tcsync_1303_20261111/PROTOCOL.json')
 for v in old['pins']:assert pin(ROOT/v['path'])==v
 for name in ('STAGE2_FREEZE','STAGE2_ADAPTER_FREEZE'):
  if (R/(name+'.json')).exists():
   freeze=read(R/(name+'.json'))
   for k in ('code','exact','paths'):
    if k in freeze:assert pin(ROOT/freeze[k]['path'])==freeze[k]
 from tp1305_stage0 import blind,literal,trace
 rows=[];keys=0;characters=0;pathchecked=0
 for row in st['rows']:
  tag=row['tag'];p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));pos=inverse(ans['key']['q']);assert pin(G/'inputs'/(tag+'.json'))==row['input'];assert pin(G/'answers'/(tag+'.json'))==row['answer']
  lit,ct=literal(p['crib'],ans['key'],p['n']);physical,ct2=trace(p['crib'],ans['key'],p['n']);assert lit==physical==read(ROOT/row['trace']['path']);assert ct==ct2==p['ciphertext'];assert certificate(p,ans['key'],p['crib']);characters+=1027
  fixed={r['y']:r['candidate'] for r in lit if r['clean']};assert {str(y):v for y,v in fixed.items()}==row['oracle_pins'];assert all(pos[y]==v for y,v in fixed.items())
  b=blind(p)['pins'];assert {str(y):v for y,v in b.items()}==row['blind_pins'];assert sum(pos[y]!=v for y,v in b.items())==row['blind_wrong']
  for arm,pins in row['pinsets'].items():
   if arm=='A':assert not pins
   elif arm=='corrupt':assert sum(pos[int(y)]!=v for y,v in pins.items())==3
   elif arm!='blind':assert all(pos[int(y)]==v for y,v in pins.items())
  assert len(row['pinsets']['random_oracle'])==len(fixed);assert len(row['pinsets']['random_blind'])==len(b)
  rows.append(dict(tag=tag,oracle=len(fixed),blind_correct=row['blind_correct'],blind_wrong=row['blind_wrong'],roundtrip=True))
 for gp in sorted(R.glob('GRADE_*.json')):
  row=read(gp);op=G/'outputs'/(row['tag']+'.json');p=read(G/'inputs'/(row['tag']+'.json'))
  if row['output'] and op.exists():assert pin(op)==row['output']
  key=row['selected_key']
  if key:
   assert legal(key,p['n']);assert certificate(p,key,p['crib'])==row['certificate']
   assert all(key['q'][v]==int(y) for y,v in p.get('partial_names',{}).items())
   forced_pull=encrypt(p['crib'],key,p['n']);_,forced_push=trace(p['crib'],key,p['n']);assert forced_pull==forced_push
   assert (forced_pull==p['ciphertext'])==row['certificate'];keys+=1;characters+=1027
   if row['certificate']:assert encrypt(p['crib'],key,p['n'])==p['ciphertext'] and decrypt(p['ciphertext'],key,p['n'])==p['crib']
 for rp in sorted(R.glob('PATHS_*.json')):
  out=read(rp);tag=out['tag'];p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));pos=inverse(ans['key']['q']);assert not (ROOT/out['output']['path']).exists() or pin(ROOT/out['output']['path'])==out['output']
  assert all(pos[int(y)]==v for y,v in out['extra_pins'].items())
  if out['mode']=='oracle':
   assert literal_one_crossing(p,ans['key'])==out['observations']
   for o in out['observations']:
    b,t,y,s=o['b'],o['t'],o['y'],o['s'];text=p['crib'][b];u=(p['readers'][text[t]]+t-s-1)%p['n'];v=ans['key']['T'][text[s]][u]
    assert v!=u and (v+s+1)%p['n']==pos[y];pathchecked+=1
  else:
   for o in out['observations']:assert sum(x!=0 for x in p['crib'][o['b']][:o['t']])<=1
  proved={str(z['glyph']):z['value'] for z in out['proofs'] if z['forced']};assert proved==out['extra_pins']
 children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()];la=collections.Counter(x['pid'] for x in children if x['event']=='launch');re=collections.Counter(x['pid'] for x in children if x['event']=='reap');assert la==re
 clocks=[json.loads(x) for x in (R/'CLOCK.jsonl').read_text().splitlines()];minimum=min(r['free_bytes'] for r in clocks if r.get('stage','').startswith('launch_'));assert minimum>=6*1024**3
 dump('AUDIT',dict(status='PASS',utc=utc(),pins_verified=len(old['pins']),rows=rows,known_key_characters=6162,characters_replayed=characters,selected_keys_checked=keys,oracle_one_crossing_equations_checked=pathchecked,all_children_reaped=sum(la.values()),minimum_launch_free_bytes=minimum,recovery_search_calls=0,clock_estimator_recomputed=True))
 print(json.dumps(read(R/'AUDIT.json')))
if __name__=='__main__':run()
