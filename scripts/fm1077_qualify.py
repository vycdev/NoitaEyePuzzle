"""Exhaustive tiny naming oracles, semantic controls and identity replay."""
from fm1077_solver import *
def tiny_encode(pt,sig,N,A,fault=0):
 out=[];d=list(range(N))
 for bi,row in enumerate(pt):
  if fault!=2 or bi==0:d=list(range(N))
  ct=[]
  for a in row:
   act=list(range(N));
   if a%2:act[0],act[1]=1,0
   else:act=[(j+1)%N for j in range(N)]
   if fault==1:d=[d[x]for x in act]
   ct.append(sig[d[a]])
   if fault!=1:d=[d[x]for x in act]
  out.append(ct)
 return out

def tiny_oracle(ct,N,A):
 ans=set()
 for sig in itertools.permutations(range(N)):
  rows=[];ok=True
  for row in ct:
   d=list(sig);text=[]
   for y in row:
    pos=d.index(y)
    if pos>=A:ok=False;break
    text.append(pos)
    if pos%2:d[0],d[1]=d[1],d[0]
    else:d=d[1:]+d[:1]
   if not ok:break
   rows.append(text)
  if ok:
   seen={y for r in ct for y in r};canon=list(sig);unused=iter(sorted(set(range(N))-seen))
   for j,y in enumerate(canon):
    if y not in seen:canon[j]=next(unused)
   ans.add((tuple(canon),tuple(map(tuple,rows))))
 return ans

def main():
 clock('stage2_controls_start');tiny=[]
 for i,N in enumerate([7,7,8,8]):
  rng=random.Random(1077010000+i);A=3;pt=[[rng.randrange(A)for _ in range(20)]for _ in range(3)];sig=list(range(N));rng.shuffle(sig);ct=tiny_encode(pt,sig,N,A)
  obj,call=solve('TINY',ct,f'tiny{i}',n=N,a=A,cap=120,limit=100000);expected=tiny_oracle(ct,N,A);actual={(tuple(w['naming']),tuple(map(tuple,w['text'])))for w in obj['witnesses']};assert obj['status']=='COMPLETE'and actual==expected
  faults=[]
  for fault in [1,2,3]:
   wrong=tiny_encode(pt,sig,N,A,fault if fault<3 else 0)
   if fault==3:wrong=[r[:-1]for r in wrong]
   assert wrong!=ct;faults.append(dict(fault=fault,misses=True))
  tiny.append(dict(N=N,A=A,namings=math.factorial(N),complete_classes=len(actual),same_complete_set=True,call=call,faults=faults))
 write(R/'TINY_CONTROLS1077.json',dict(cases=tiny,all_passed=True,oracle='Independent literal forward/decode over every7! or8!naming; never calls engine recipe functions.'))
 # Historical replay of complete fixed-identity gate witness sets. Their already
 # passed old gates authorize these same-setting repetitions only as requested.
 replays=[]
 for m in MACHINES:
  prior=ROOT/('results/exact_census_1070_20261105'if m in ['WALL9','WALL82']else'results/exact_census2_1075_20261105');step=1070 if m in ['WALL9','WALL82']else 1075
  seal=read(prior/f'{m}_GATE_OUTPUT_SEAL{step}.json');ins=read(prior/f'{m}_GATE_INPUT_SEAL{step}.json')
  for c in seal['calls']:
   if c['kind']!='plant':continue
   old=read(ROOT/c['call']['output']['path'])
   if old['status']!='COMPLETE':
    replays.append(dict(machine=m,i=c['i'],skipped_historical_cap=True,credit=0));continue
   inp=next(x for x in ins['cases']if x['i']==c['i']);ct=read(ROOT/inp['plant']['path'])['ciphertext'];obj,call=solve(m,ct,f'identity_{m}_gate{c["i"]}',mode='identity',cap=300 if m=='FOLDA81'else 120)
   assert obj['status']=='COMPLETE'and obj['witnesses']==old['witnesses'],(m,c['i'],len(obj['witnesses']),len(old['witnesses']))
   replays.append(dict(machine=m,i=c['i'],equal_complete_witness_set=True,witnesses=len(obj['witnesses']),call=call,prior_output=c['call']['output']))
 # Three cheapest historical Eye emptiness calls: authorized independent replay,
 # identity only, no naming parameter is fitted or introduced here.
 eyes=[]
 for m in ['RAILRING','SD_TRIT','AQ82']:
  oldseal=read(ROOT/f'results/exact_census2_1075_20261105/{m}_EYE_KEY_SEAL1075.json');p=ROOT/oldseal['call']['input']['path'];tok=list(map(int,p.read_text().split()));at=1;ct=[]
  for _ in range(tok[0]):n=tok[at];at+=1;ct.append(tok[at:at+n]);at+=n
  obj,call=solve(m,ct,f'identity_{m}_old_eye',mode='identity');assert obj['status']=='COMPLETE'and not obj['witnesses'];eyes.append(dict(machine=m,keys=0,call=call,historical_replay_only=True))
 write(R/'IDENTITY_REPLAY1077.json',dict(gates=replays,eyes=eyes,independent_execution=True,independent_algorithm=False,new_naming_eye_calls=0,scientific_new_coverage=0))
 clock('stage2_identity_complete');checkpoint('complete reduced naming controls and historical identity replay')
if __name__=='__main__':main()
