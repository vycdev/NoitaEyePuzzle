"""Independent scalar profile counting and physical returned-key replay."""
from cd1186_common import *

def count(rows):
 bins=[(1,4),(5,8),(9,16),(17,24),(25,36),(37,48)];ks=[0]*6;ns=[0]*6;side={k:[0,0]for k in('same_side','cross_side')};sub={k:[0,0]for k in('A_A','B_B','A_B')};pairs={};per=[0]*49;den=[0]*49;eligible=[]
 for t in range(49):
  edges={b:set()for b in range(9)}
  for i,j,f in TREE:
   if t<f:edges[i].add(j);edges[j].add(i)
  if MASK[t]:edges[0].add(1);edges[1].add(0)
  for i in range(9):
   reachable={i};todo=[i]
   while todo:
    p=todo.pop()
    for q in edges[p]-reachable:reachable.add(q);todo.append(q)
   for j in range(i+1,9):
    f=next(f for x,y,f in TREE if(x,y)==(i,j))
    if t<=f or j in reachable:continue
    eligible.append([i,j,t]);eq=int(rows[i][t]==rows[j][t]);d=t-f;bi=next(k for k,(lo,hi)in enumerate(bins)if lo<=d<=hi);ks[bi]+=eq;ns[bi]+=1;per[t]+=eq;den[t]+=1
    key=NAMES[i]+'/'+NAMES[j];pairs.setdefault(key,[0,0]);pairs[key][0]+=eq;pairs[key][1]+=1
    s='same_side'if NAMES[i][0]==NAMES[j][0]else'cross_side';side[s][0]+=eq;side[s][1]+=1;s='A_A'if j<3 else'B_B'if i>=3 else'A_B';sub[s][0]+=eq;sub[s][1]+=1
 return dict(K=sum(ks),n=sum(ns),bins_K=ks,bins_n=ns,side=side,subtree=sub,body_pair=pairs,per_cell_K=per,per_cell_n=den),sorted(eligible)

def main():
 from cd1186_model import check,config,replay,result_key,draw
 from cd1186_profile import statistic,encode_profile
 from cd1186_sources import source_packet
 clock('independent_replay_before');tests=[]
 for k in range(24):
  lang='EN'if k%2==0 else'FI';pt,_=source_packet(lang,1186900000+k);ct=encode_profile(pt,['T0','M1-2','M1-3','M1-6','DK-1','DK-3','DK-10','RK'][k%8],1186910000+k);a,ep=count(ct);assert a==statistic(ct);tests.append(a['K'])
  family=['T0','M1-2','M1-3','M1-6','DK-1','DK-3','DK-10','RK'][k%8]
  if family.startswith('M1'):
   cfg=config(int(family.split('-')[1]));key,_=draw(1186910000+k,cfg);physical=replay(cfg,key,list(range(83)),pt);assert [row[:49]for row in ct]==[row[:49]for row in physical]

 digest=hashlib.sha256(json.dumps(ep,separators=(',',':')).encode()).hexdigest();assert digest=='a9d91bd835e8454d6d817c985e617eda78bb5f7ebdb55df13f7dd3b4812f7ab2'
 returned=[];cells=0
 for ip in sorted((G/'inputs').glob('*.json')):
  spec=read(ip)
  if not isinstance(spec,dict)or'config'not in spec or'ct'not in spec:continue
  op=G/'outputs'/ip.name
  if not op.exists():continue
  o=read(op);check(o,spec['config'],spec['ct'])
  for label,w in [('full',o if o.get('status')=='SAT'else None),('prefix',o.get('prefix_witness'))]:
   if w:
    n=sum(map(len,w['plaintext']));cells+=n;returned.append(dict(input=pin(ip),output=pin(op),kind=label,cells=n,independent_reencryption=True))
 eye=G/'inputs/eye_cached.json'
 if eye.exists():
  z=read(eye);a,_=count(z.get('ct',z.get('ciphertext')));assert a==read(R/'EYE_PROFILE1186.json')['statistic']
 write(R/'REPLAY1186.json',dict(status='PASS',independent_profile_cases=len(tests),profile_K=tests,eligible_digest=digest,Eye_independent=eye.exists(),returned_keys=len(returned),returned_cells=cells,rows=returned))
 clock('independent_replay_complete',keys=len(returned),cells=cells)
if __name__=='__main__':main()
