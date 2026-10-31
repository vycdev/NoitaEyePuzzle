print('776_FULL_SAVED_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
clock('late_full_saved_before');out=collections.defaultdict(lambda:dict(n=0,both4=0,first=collections.Counter()));paths=[('763',ROOT/'results/branch_key_card_20261031/generated/main/packets.jsonl'),('766',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl')),('771',ROOT/'results/tie_kernel_source_20261031/generated/main/packets.jsonl')];streams={}
for origin,path in paths:
 if not path.exists():streams[origin]='LATE_DESCRIPTIVE_MISSING';continue
 nn=0
 for q in rows(path):
  arm=q.get('machine',q['id'].split('__')[-1]);law=q['id'];control=bool(q.get('control'))
  if origin=='763'and arm not in ['K0','R_6_3']:continue
  if origin=='766'and not any(a in law for a in ['K0_W1','R_6_3_W2','TWIN41_W2']):continue
  S=q['S'];v=[]
  for i,j in itertools.combinations(range(9),2):
   f=next((t for t,(a,b)in enumerate(zip(S[i],S[j]))if a!=b),min(len(S[i]),len(S[j])));equal=[t-f for t in range(f+1,min(len(S[i]),len(S[j])))if S[i][t]==S[j][t]];v.append((sum(l<=32 for l in equal),i,j,equal[0]if equal else None))
  best=sorted(v,key=lambda x:(-x[0],x[1],x[2]))[:2];key=origin+'/'+law+('/NULL'if control else'/ORIGINAL');r=out[key];r['n']+=1;r['both4']+=all(x[3]==4 for x in best)
  for rank,x in enumerate(best):r['first'][str(rank+1)+':'+str(x[3])]+=1
  nn+=1
 streams[origin]=dict(status='DONE',packets=nn);clock('late_full_saved_progress',origin=origin,packets=nn)
old=load(P/'SAVED_FIRST_RETURNS.json')['groups']
for k,v in out.items():assert v['n']==old[k]['n']and v['both4']==old[k]['both4']
save('SAVED_FIRST_RETURNS_FULL.json',dict(status='LATE_DESCRIPTIVE',scope='Busiest pairs ranked by lag1..32 counts as in the frozen Stage1 table; first return now searched to the shorter body end rather than censored after32. None means no return anywhere in that remaining body. Both-at4 counts are identical to frozen rows.',streams=streams,groups={k:dict(n=v['n'],both4=v['both4'],both4_rate=v['both4']/v['n'],first=dict(v['first']))for k,v in out.items()},eyes_both4=True))
clock('late_full_saved_checkpoint')
