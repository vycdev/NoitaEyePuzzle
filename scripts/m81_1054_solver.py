"""Serial solver calls and an independent literal puzzle replay."""
import sys;sys.dont_write_bytecode=True
from m81_1054_model import *
def physical(model,key,plain,n=83):
    # Independent direct arithmetic implementation, without model state helpers.
    k,u,v,q=key;ans=[]
    for text in plain:
        last=0;value=q;out=[]
        for ch in text:
            if model=='QROW':h=(u*last+v*last*last)%(n-1)
            elif model=='TRIROW':h=(u*(last*(last+1)//2)+v*(last%3))%(n-1)
            else:raise ValueError(model)
            step=(ch+h)%(n-1)+1;value=(value+k*step)%n
            out.append(value);last=ch
        ans.append(out)
    return ans
def solve(model,cipher,label,n=83,a=27,fault=0,key=None,cap=600):
    packet=str(len(cipher))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r)) for r in cipher)+'\n'
    args=[str(G/'engine'),str(['QROW','TRIROW'].index(model)),str(n),str(a),str(fault)]
    if key is not None:args+=list(map(str,key))
    inp=G/f'inputs/call_{label}.txt';inp.write_text(packet)
    start=time.monotonic();r=subprocess.run(args,input=packet,text=True,capture_output=True,timeout=cap)
    assert r.returncode==0,(label,r.returncode,r.stderr)
    out=G/f'outputs/call_{label}.json';out.write_text(r.stdout);obj=json.loads(r.stdout)
    receipt=dict(label=label,model=model,n=n,a=a,fault=fault,supplied_key=key is not None,wall_seconds=time.monotonic()-start,input=pin(inp),output=pin(out),starts=obj['starts'],decoded_events=obj['decoded_events'],finalizer_calls=obj['finalizer_calls'],keys=len(obj['keys']),selected_characters=sum(map(len,obj['plaintext'])))
    with (G/'calls.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
    return obj,receipt
