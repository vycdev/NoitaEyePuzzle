"""Exact tiny answer sets, baseline replay, physical witnesses and faults."""
from tp1057_run import *

def table(n,a):
 buf=bytearray()
 for x in range(a):
  for k in range(a):
   readers,H,moves=keyspace(n,a,x,k);invH={v:j for j,v in H.items()}
   for move in moves:
    inverse={v:j for j,v in enumerate(move)};buf.extend(invH[inverse[H[p]]]for p in range(n))
 p=G/f'tables/A{a}_N{n}.actions';p.write_bytes(buf);return p

def signature(w):return(tuple(w['keyword']),tuple(w['q']))
def main():
 clock('controls_before');rng=random.Random(1057300000);rows=[];act=table(11,3)
 for i in range(4):
  n,a=11,3;w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q);text=[[rng.randrange(a)for _ in range(12)],[rng.randrange(a)for _ in range(11)]];text[1][:2]=text[0][:2];text[1][5:8]=text[0][4:7];ct=encrypt(w,q,text,a,n);given=q[:]
  for y in rng.sample(range(n),3):given[y]=-1
  optional=[[4,17],[5,18],[6,19]];opens=opening_pairs(ct);p=dict(n=n,a=a,ct=ct,cr=[[],[]]if i%2 else[row[:3]for row in text],q=given,cap=30,limit=100000,enumerate_unused=1,seed=1057310000+i)
  free=[y for y,v in enumerate(given)if v<0];sites=[v for v in range(n)if v not in given]
  expected={0:set(),1:set(),2:set()}
  for x,k in itertools.product(range(a),repeat=2):
   for perm in itertools.permutations(sites):
    qq=given[:]
    for y,v in zip(free,perm):qq[y]=v
    ww=[x,k,0,0];pt=decode_legal(ww,qq,ct,p['cr'],a,n)
    if pt is None:continue
    key=(tuple(ww),tuple(qq));flat=sum(pt,[])
    for mode in [0,1,2]:
     if mode==1 and any(flat[u]!=flat[v]for u,v in optional):continue
     expected[mode].add(key)
  for mode in [0,1,2]:
   z,out=native(f'control_tiny{i}_mode{mode}',p,mode,optional,opens,[],arm=0,actions=act,model='-');got={signature(r)for r in out if r['type']=='witness'};assert z['summary']['status']in['EMPTY','EXHAUSTIVE']and got==expected[mode],('ANSWER_SET',i,mode,len(got),len(expected[mode]));rows.append(dict(case=i,mode=mode,keys=len(got),enumerated_tuples=54))
  z,out=native(f'control_legacy{i}',p,legacy=True,arm=0,actions=act,model='-');assert{signature(r)for r in out if r['type']=='witness'}==expected[0]
 # Complete full-size physical controls include hard and soft modes and no cribs.
 full=[]
 for i in range(4):
  c=read(R/'DEV_SEAL1057.json')['cases'][i%2];p=read(c['input']['path']);ans=read(c['answer']['path']);z=read(G/f'inputs/dev_m0_{i%2}_ties.json');p.update(q=ans['q'],dom=[[v]for v in ans['w']],cap=10,limit=1,seed=1057320000+i,cr=[[]for _ in p['ct']]);mode=1 if i<2 else 2
  r,out=native(f'control_full{i}',p,mode,z['pairs'],opening_pairs(p['ct']),[],arm=0);hs=[h for h in out if h['type']=='witness'];assert len(hs)==1
  h=hs[0];pt=decode_legal(h['keyword'],h['q'],p['ct'],p['cr'],27);assert pt==ans['text']and encrypt(h['keyword'],h['q'],pt,27)==p['ct'];full.append(dict(case=i,mode=mode,characters=1027))
 # Deliberate hard tie mismatch; duplicate name; physically corrupted supplied key.
 faults=[]
 for i in range(3):
  bad=dict(p);pairs=list(z['pairs']);flat=sum(ans['text'],[])
  if i==0:pairs.append([0,next(j for j,v in enumerate(flat)if v!=flat[0])])
  elif i==1:bad['q']=bad['q'][:];bad['q'][0]=bad['q'][1]
  else:bad['ct']=[row[:]for row in p['ct']];bad['ct'][0][1]=bad['ct'][0][0]
  try:r,out=native(f'control_fault{i}',bad,1,pairs,opening_pairs(bad['ct']),[],arm=0);assert not r['emissions']
  except subprocess.CalledProcessError as e:assert i==1 and e.returncode==3
  faults.append(dict(fault=i,caught=True))
 write(R/'CONTROLS1057.json',dict(status='PASS',tiny_complete_answer_sets=rows,baseline_legacy_replays=4,full_key_controls=full,faults=faults,decoder_calls=23,full_key_reencrypted_characters=4108))
 clock('controls_checkpoint',tiny_sets=12,baseline_replays=4,full_key_controls=4,faults=3)
if __name__=='__main__':main()
