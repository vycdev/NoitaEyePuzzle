"""Supply exact full-book coordinates and parity controls to the two traversals."""
from collections import Counter
import subprocess
from shared import *

def supply():
    data=eyes()
    base=[]
    for Y in data.values():
        base.append(' '.join(str((v-w)%82) for v,w in zip(Y[0][:64],Y[6][:64])))
    rng=random.Random(733)
    plants=[]
    for tag in ('FI','EN'):
        text,alpha,idx=sources()[tag]
        s=text.translate(str.maketrans(alpha,''.join(chr(65+j) for j in range(len(alpha)))))
        groups=Counter(s[i:i+64] for i in idx.tolist())
        base.append(f'{tag} {len(groups)}')
        base.extend(f'{n} {q}' for q,n in groups.items())
        for _ in range(24):
            table=rng.sample(range(82),len(alpha))
            x,y=[[ord(c)-65 for c in s[t:t+64]] for t in rng.sample(idx.tolist(),2)]
            x[-1],y[-1]=x[0],y[0]
            z=[(table[u]-table[v])%82 for u,v in zip(x,y)]
            plants.append(' '.join(map(str,x+y+z)))
    controls='\n'.join([str(len(plants)),*plants])+'\n'
    return controls,'\n'.join(base)+'\n'

def run(which):
    start=limit()
    controls,data=supply()
    exe=TMP/'scatter'
    r=subprocess.run([exe,'C'],text=True,input=controls,check=True,capture_output=True)
    print(r.stdout,flush=True)
    cmd=[str(exe),which]+sys.argv[2:]
    log=TMP/('scatter'+which+'.log')
    with log.open('w') as f:
        proc=subprocess.run(cmd,text=True,input=data,stdout=f)
    out=log.read_text()
    print(out.splitlines()[-1],flush=True)
    assert proc.returncode in (0,2)
    if len(cmd)>2:
        print(out)
        return
    summaries={}
    for line in out.splitlines()[1:]:
        lang,*values,cpu=line.split()
        record=dict(zip(['done','windows','pairs','equal_sets','equal_cells','parity_sets',
            'parity_cells','consistent','injective','compatible','check'],map(int,values),strict=True))
        summaries[lang]=record
    save('scatter'+which,dict(controls=r.stdout.strip(),coverage=summaries,menu=out.splitlines()[0],
                cpu_cpp=float(cpu),rc=proc.returncode,input_hash=sha(data.encode())),start)

if __name__=='__main__': run(sys.argv[1])
