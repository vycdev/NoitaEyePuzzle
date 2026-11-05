"""One numerical child at a time; inputs contain ciphertext only."""
from m84_1073_model import *
def solve(model,ct,label,n=83,a=27,key=None,independent=False,framed=True,cap=120):
 d=domain(model,n);framing_ok=True
 if framed:
  if list(map(len,ct))!=L:framing_ok=False
  elif any(lcp(ct[i],ct[j])!=k for i,j,k in TREE)or[a==b for a,b in zip(ct[0][:49],ct[1][:49])]!=MASK:framing_ok=False
 packet=str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
 inp=G/f'inputs/call_{label}.txt';inp.write_text(packet);out=G/f'outputs/call_{label}.json';tick=time.monotonic()
 binary=G/('independent'if independent else'engine')
 if not framing_ok:obj=dict(status='STRUCTURE_REJECTED',visits=0,events=0,keys=[],plaintext=[],whole_domain_pruned=d,seconds=0)
 else:
  args=[str(binary),str(MODELS.index(model)),str(n),str(a)]+([]if key is None else list(map(str,key)))
  p=subprocess.run(args,input=packet,text=True,capture_output=True,timeout=cap);assert p.returncode==0,(label,p.returncode,p.stderr);obj=json.loads(p.stdout)
  assert obj['status']=='COMPLETE'and obj['visits']==(d if key is None else 1)
 write(out,obj)
 call=dict(label=label,model=model,n=n,a=a,domain=d,key=key,independent=independent,framed=framed,structure_ok=framing_ok,cap_seconds=cap,input=pin(inp),output=pin(out),binary=pin(binary),wall_seconds=time.monotonic()-tick,visits=obj['visits'],keys=len(obj['keys']))
 with(G/'calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
 return obj,call
