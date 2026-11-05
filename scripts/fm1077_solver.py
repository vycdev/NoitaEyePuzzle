"""Ciphertext-only engine calls and deterministic frozen selection."""
from fm1077_audit import *
def solve(m,ct,label,mode='free',cap=120,limit=None,n=83,a=27,fault=0,hi=None):
 requested_cap=cap
 remaining=11700-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
 cap=max(0,min(cap,remaining))
 clock('before_call',machine=m,label=label,mode=mode,requested_cap=requested_cap,actual_cap=cap)
 limit=limit or(4096 if mode=='free'else 100000)
 ip=G/'inputs'/f'{label}.txt';op=G/'outputs'/f'{label}.json'
 packet=str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n';ip.write_text(packet)
 if mode=='free':args=[str(G/'free'),m,str(cap),str(limit),str(fault),str(n),str(a)]
 elif mode=='affine':
  fp=R/('FOLDMOB_AFFINE_CANON_IMPLEMENTATION1077.json'if(R/'FOLDMOB_AFFINE_CANON_IMPLEMENTATION1077.json').exists()else'FOLDMOB_AFFINE_IMPLEMENTATION1077.json');binary=ROOT/read(fp)['binary']['path']if m=='FOLDMOB'and fp.exists()else G/'affine'
  if m in ['WALL81','FOLDA81']and(R/'RESET_PREFIX_IMPLEMENTATION1077.json').exists():binary=ROOT/read(R/'RESET_PREFIX_IMPLEMENTATION1077.json')['binary']['path']
  args=[str(binary),m,str(DOMAINS[m]),str(cap),str(limit)]
 else:args=[str(G/'identity'),m,'0',str(hi or DOMAINS[m]),str(fault),str(int(m not in ['DTRI','S3C7C41']))]
 tick=time.monotonic()
 try:
  if cap<=0:raise subprocess.TimeoutExpired('global_budget_reserve',0)
  p=subprocess.run(args,input=packet,text=True,capture_output=True,timeout=cap+3,check=True);obj=json.loads(p.stdout)
 except subprocess.TimeoutExpired:obj=dict(status='UNRESOLVED_EXTERNAL_CAP',witnesses=[])
 write(op,obj);call=dict(machine=m,label=label,mode=mode,cap=cap,n=n,a=a,fault=fault,seconds=time.monotonic()-tick,status=obj['status'],witnesses=len(obj['witnesses']),input=pin(ip),output=pin(op),binary=pin(Path(args[0])))
 with(G/'CALLS1077.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 print('call',label,obj['status'],len(obj['witnesses']),round(call['seconds'],3),flush=True);return obj,call

def naming(w):
 if 'naming'in w:return w['naming']
 if 'affine'in w:return[(w['affine'][0]*y+w['affine'][1])%83 for y in range(83)]
 return list(range(83))
def select(obj):
 if not obj['witnesses']:return None,None
 from fm1077_readability import model
 lp=model()['lp'];scored=[]
 for w in obj['witnesses']:
  score=math.fsum(float(lp[((a*27+b)*27+c)*27+d])for r in w['text']for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))
  scored.append((score,w))
 score,w=min(scored,key=lambda x:(-x[0],x[1]['key'],naming(x[1]),x[1]['text']))
 return w,score
