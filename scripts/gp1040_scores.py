"""Post-seal descriptive increments using the frozen scoring model."""
from gp1040_common import *
import numpy as np
def increments(a,arm,parents,ev,step):
    e=ev[step];j=e['bodies'][0];indices=[k for k,z in enumerate(ev[:step])if j in z['bodies']];prefixes={p[0]:''.join(p[0][k]for k in indices)for p in parents};out={}
    if arm=='order5':
        m=np.memmap(H13/f'generated/models/A{a}_order5.bin',dtype=np.float32,mode='r');n=min(5,e['position']+1);offset=sum(a**k for k in range(1,n))
        for code,s in prefixes.items():
            idx=0
            for c in s[-(n-1):]if n>1 else'':idx=idx*a+ord(c)-97
            out[code]=[len(e['bodies'])*float(m[offset+idx*a+k])for k in range(a)]
    else:
        modelpath=next(z['model']['path']for z in read(R/'PRIORS1040.json')['models']if z['A']==a)
        unique=list(dict.fromkeys(prefixes.values()));proc=subprocess.run([str(G/'models/model_tool'),'dist',modelpath],input='\n'.join(unique)+'\n',text=True,capture_output=True,check=True)
        scores=dict(zip(unique,[json.loads(s)for s in proc.stdout.splitlines()]));choice=next(r['selected']for r in read(R/'PRIORS1040.json')['heldout']if r['A']==a);column=int(choice=='P_WORD')
        for code,s in prefixes.items():out[code]=[len(e['bodies'])*math.log(v[column])for v in scores[s]]
    return out
