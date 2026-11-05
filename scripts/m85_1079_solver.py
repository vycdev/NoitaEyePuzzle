from m85_1079_models import *
def packet(ct):return str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
def solve(m,ct,label,mode='free',cap=300,n=83,A=27,limit=65536,binary=None,extra=None):
 clock('before_call',machine=m,label=label,mode=mode,cap=cap);ip=G/'inputs'/f'{label}.txt';op=G/'outputs'/f'{label}.json';ip.write_text(packet(ct));args=[str(binary or G/'graph'),m,mode,str(cap),str(limit),str(n),str(A)]if m!='FOLDMOB'else[str(binary or G/'fold'),'FOLDMOB','531360',str(cap),str(limit),*(extra or [])]
 tick=time.monotonic()
 try:p=subprocess.run(args,input=packet(ct),text=True,capture_output=True,timeout=cap+8,check=True);obj=json.loads(p.stdout)
 except subprocess.TimeoutExpired:obj=dict(status='UNRESOLVED_EXTERNAL_CAP',witnesses=[])
 write(op,obj);call=dict(machine=m,label=label,mode=mode,cap=cap,n=n,A=A,seconds=time.monotonic()-tick,status=obj['status'],witnesses=len(obj['witnesses']),input=pin(ip),output=pin(op),binary=pin(args[0]))
 with(G/'CALLS1079.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 print('CALL',label,obj['status'],len(obj['witnesses']),round(call['seconds'],3),flush=True);return obj,call

def naming(w,n=83):return w.get('naming',[(w['affine'][0]*j+w['affine'][1])%n for j in range(n)])if 'naming'not in w else w['naming']
def score(w):
 from m85_1079_readability import model
 lp=model()['lp'];return math.fsum(float(lp[((a*27+b)*27+c)*27+d])for r in w['text']for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))
def select(obj):
 if not obj['witnesses']:return None,None
 ss=[(score(w),w)for w in obj['witnesses']];s,w=min(ss,key=lambda x:(-x[0],x[1]['key'],naming(x[1]),x[1]['text']));return w,s
