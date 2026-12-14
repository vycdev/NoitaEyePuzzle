from screen import SIZE,OUT,time,json,random,hashlib
from subprocess import Popen,PIPE
start=time.monotonic()
palette=json.loads((OUT/'punctuation.json').read_text())['palettes'][0]
assert len(palette)==39
stream=list(palette)
attempts=[]
for i,a in enumerate((1,17,53,82),1):
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W650|positive|{i}'.encode()).digest(),'big'))
    shifts=[[rng.randrange(83) for _ in range(14)] for j in range(10)]
    stream.append(a)
    symbols=set()
    used=set()
    attempts.append([])
    for n in SIZE:
        order=rng.sample(range(10),10)
        for trial in range(1,10001):
            source=rng.choices(palette,k=n)
            wire=[(x+shifts[j][d])*pow(a,-1,83)%83 for j in order for d,x in enumerate(source[j::10])]
            if wire[0]!=66 and all(x!=y for x,y in zip(wire,wire[1:])):break
        else: raise RuntimeError('No valid panel in budget')
        attempts[-1].append(trial)
        stream.extend([n,*wire])
        symbols.update(wire)
        used.update(source)
    assert len(symbols)==83 and len(used)==39
proc=Popen(['generated/work_W650/positive'],stdin=PIPE,stdout=PIPE,text=True)
proc.stdin.write(' '.join(map(str,stream))+'\n');proc.stdin.close()
res=[]
for l in proc.stdout:
    row=list(map(int,l.split()))
    res.append(row)
    print(row,round(time.monotonic()-start,2),flush=True)
assert proc.wait()==0 and len(res)==8
obj=dict(rows=res,draws=attempts,seconds=time.monotonic()-start)
(OUT/'positive.json').write_text(json.dumps(obj)+'\n')
