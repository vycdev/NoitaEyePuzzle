"""Compile and run the independent subset projection check."""
import json, os, subprocess, time
from trial import OUT, inputs, Path
G=Path('generated/work_W630').resolve()
G.mkdir(exist_ok=True,parents=True)
os.environ['TMPDIR']=str(G)
subprocess.run(['clang++','-std=c++17','-O3','scripts/work/W630/overlap.cpp','-o',G/'overlap'],check=True)
base=json.loads((OUT/'palette.json').read_text())['rows']
data=''.join(' '.join(map(str,[len(row),*row]))+'\n' for row in inputs()[1])
results={}
for B in (12,16):
    batch=data
    pairs=[]
    for w,row in enumerate(base,1):
        for law in range(3):
            key=f'{w}/{law}'
            if B==16 and results[key]['bound']>30:
                continue
            batch+=f'{w} {law} '
            if B==12:
                batch+=' '.join(str(v[law]) for v in row['window'])
            batch+='\n'
            pairs.append(key)
    start=time.monotonic()
    run=subprocess.run([G/'overlap',str(B)],input=batch,capture_output=True,text=True,check=True)
    for k,line in zip(pairs,run.stdout.splitlines()):
        w,law,total,chain,seconds=line.split()
        assert k==w+'/'+law
        record=results.setdefault(k,dict(bound=0))
        record[str(B)]=[int(total),int(chain),float(seconds)]
        record['bound']=max(record['bound'],(int(total)+B-1)//B,int(chain))
    assert len(run.stdout.splitlines())==len(pairs)
    print(B,len(pairs),time.monotonic()-start,flush=True)
    for law in range(3):
        vec=[results[f'{w}/{law}']['bound'] for w in range(1,136)]
        print(law,min(vec),[w for w,a in enumerate(vec,1) if a<=30],sum(a>45 for a in vec),flush=True)
    (OUT/'overlap.json').write_text(json.dumps(results))
