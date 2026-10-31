print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
if(pathlib.Path(__file__).resolve().parent/'HOLD_FOR_S2_REPAIR').exists()and os.environ.get('RUN760_REPAIRED_CONTROLLER')!='1':
 print('DEFERRED_FOR_REPORT_ONLY_S2_REPAIR; no Eye read or scientific change',flush=True);sys.exit(0)
from common760 import *
def main():
 t=time.monotonic();clock('stage4_before');state=load(P/'CONTROL_LEDGER.json')
 if not(state['source_light']and state['power_pass']):checkpoint('stage4',t,status='NOT_READ_BY_FROZEN_GATE',open_attempts=0);return
 seal=load(P/'STAGE3_SEAL.json')
 for n,h in seal['code'].items():assert sha(P/n)==h,'postseal code change'
 assert sha(P/'MODEL.json')==seal['model_sha256'];assert state['eye_open_attempts']==0
 # Write-ahead attempts persist even if parsing fails; exactly one raw open.
 seal_state(eye_open_attempts=1);eye_path=ROOT/'data/derived/messages.json'
 with eye_path.open()as f:raw=json.load(f)
 # Format adapter is frozen and rehearsed on structural fixtures before seal.
 S=adapt_eye(raw)
 H=eye_passages()
 r=surface(S,H);legacy=legacy_adjacent(S)
 assert legacy['body_pair_count']==64 and legacy['opportunities']==6161 and legacy['far_count']==2634 and legacy['far_opportunities']==207842
 assert r['zero']['bins']==[4,9,13,30,17] and abs(r['b']-110.904)<.001
 model=load(P/'MODEL.json');tab=load(P/'SURFACE_TABLES.json')['groups'];score=score_row(r,model);placement={}
 rows=list(stream(G/'surface_rows.jsonl'))
 for s,arms in [('PROSE',['K0','K0_LOW','R_6_3']),('MAP',['K0','R_6_3','IRREG_R6_3'])]:
  for m in arms:
   for lang in ('all','en','fi'):
    vs=[v for v in rows if v['stream']==s and v['arm']==m and(lang=='all'or v['language']==lang)];xs=[score_row(v,model)for v in vs];placement[f'{s}/{m}/{lang}']=dict(n=len(vs),score_midrank=(sum(x<score for x in xs)+.5*sum(x==score for x in xs))/len(xs),primary_midrank={p:(sum(v['M']['primary'][p]['A']<r['M']['primary'][p]['A']for v in vs)+.5*sum(v['M']['primary'][p]['A']==r['M']['primary'][p]['A']for v in vs))/len(vs)for p in PR})
 lr={k:float(d['log2_LR'][int(np.searchsorted(d['bounds'],score,side='right'))])for k,d in model['densities'].items()}
 both=[]
 for p in model['primaries']:
  x=r['M']['primary'][p]['A'];ranges={k:tab[k]['primaries'][p]['M']['central99']for k in ['PROSE/K0_LOW/all','PROSE/R_6_3/all','MAP/K0/all','MAP/R_6_3/all']}
  if all(x<lo or x>hi for lo,hi in ranges.values()):both.append(p)
 e=dict(both_out=bool(both),both_out_primaries=both,prose_log2_LR=lr['prose'],map_log2_LR=lr['map'],all_log2_LR=lr,composite=score,placement=placement)
 # Persist counts/statistics only: no bodies, body hashes, plaintext or key data.
 save('EYE_CROSS.json',dict(open_attempts=1,raw=r['raw'],M=r['M'],p2=r['p2'],b=r['b'],evaluation=e,legacy_adjacent_relation=legacy,scope='Conditional saved-source likelihood bins; no cipher-family posterior, key fit, decoder or key-bit reduction.'))
 checkpoint('stage4',t,status='EVALUATED_ONCE',open_attempts=1)

def adapt_eye(raw):
 names=["east1","west1","east2","west2","east3","west3","east4","west4","east5"]
 assert isinstance(raw,dict) and isinstance(raw["messages"],dict)
 ans=[raw["messages"][n]["values"][1:]for n in names]
 assert list(map(len,ans))==L and all(isinstance(v,int)and 0<=v<83 for x in ans for v in x)
 return ans

def eye_passages():
 e=load(ROOT/"results/repeat_map_20261029/EYE_REPEAT_MAP.json");H=load(ROOT/"results/passage_map_group_structure_20261029/MAPS.json")
 u=V.graph(V.edges(H));actual=sorted(sorted(g)for g in u.groups()if len(g)>1)
 expected=sorted(sorted(OFF[v["body"]]+v["position"]for v in g)for g in e["passage_only"]["classes"])
 assert actual==expected and len(H)==e["passages"]==18
 return H

def legacy_adjacent(S):
 # Historical body-pair measure: both endpoints outside their own longest opening.
 out=[]
 for d in range(1,41):
  c=op=0
  for i,j in itertools.combinations(range(9),2):
   for sign in (-1,1):
    for t in range(OPEN[i],L[i]):
     u=t+sign*d
     if OPEN[j]<=u<L[j]:op+=1;c+=int(S[i][t]==S[j][u])
  out.append((c,op))
 c,op=out[0];cf=sum(x for x,n in out[1:]);nf=sum(n for x,n in out[1:])
 return dict(body_pair_count=c,opportunities=op,far_count=cf,far_opportunities=nf,D=(c/op)/(cf/nf)if cf else None,old_published_count=64,old_published_opportunities=6161,old_D=.819683716,note="Old64 counts cross-body d1 body-pair witnesses after each longest opening. New surface uses branch-fork masks, node deduplication and optional M; these sets are distinct. No within-body adjacent equalities enter either count.")
if __name__=='__main__':
 try:main()
 except Exception as exc:
  state=load(P/'CONTROL_LEDGER.json')
  if state.get('eye_open_attempts'):
   save('EYE_UNUSABLE.json',dict(status='UNUSABLE_POST_SEAL_FAULT',open_attempts=state['eye_open_attempts'],error=type(exc).__name__+': '+str(exc),changes_after_seal=0,rule='No repair/re-read; failed control takes precedence.'));seal_state(controls_pass=False,eye_unusable=True)
   print('EYE_UNUSABLE_POST_SEAL_FAULT',flush=True)
  else:raise

