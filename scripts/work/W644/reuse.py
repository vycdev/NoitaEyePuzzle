from punctuation import prefix,packet,BULK,OUT,physical,load_books,LENGTHS,palette
import subprocess, hashlib, random, json

def checks():
    rng=random.Random(int(hashlib.sha256(b'W644|reuse|1').hexdigest(),16))
    books=list(load_books().values())
    inputs=[]
    want=[]
    for j in range(120):
        h=j%2
        a,b=([rng.randrange(1,13) for _ in range(5)] for _ in range(2))
        a[-1]=a[0]
        b[-1]=b[0]
        s=rng.choice([-1,1])
        seed=[rng.randrange(83) for _ in range(12)]
        mask=[rng.randrange(83) for _ in range(136)]
        for fault in (-1,rng.randrange(97)):
            wires=[]
            for k,n in enumerate(LENGTHS):
                x=list(books[(k+j)%2][k+1][:n])
                for i in range(10,n,13):x[i]=rng.choice(palette[30:])
                if fault>=0:x[fault]=9*k
                seq=seed.copy()
                y=[]
                for t,z in enumerate(x):
                    y.append((z+mask[t]+seq[-a[t%5]]+s*seq[-b[t%5]])%83)
                    seq.append(z if h else y[-1])
                wires.append(y)
            want.append(fault)
            inputs.append(' '.join(map(str,[h,s,*a,*b]))+'\n'+packet(wires))
    resp=subprocess.check_output([BULK/'reuse','check'],text=True,
                                 input=prefix+str(len(inputs))+'\n'+''.join(inputs))
    assert list(map(int,resp.split()))==want
    return len(want)

def main():
    ctrl=checks()
    print(ctrl,flush=True)
    data=prefix+packet(physical()[0])
    path=OUT/'reuse.json'
    with subprocess.Popen([BULK/'reuse'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,text=True) as worker:
        worker.stdin.write(data)
        worker.stdin.close()
        ws=list(map(int,worker.stdout.readline().split()))
        assert len(ws)==5
        print(ws,flush=True)
        doc=dict(controls=ctrl,wire=ws,plain=[],state='running')
        for line in worker.stdout:
            origin,a,b,c,last,seconds=line.split()
            assert int(origin)==len(doc['plain'])
            print(line.strip(),flush=True)
            doc['plain'].append(dict(origin=int(origin),passed=list(map(int,[a,b,c])),
                                     latest=int(last),seconds=float(seconds)))
            path.write_text(json.dumps(doc,indent=2)+'\n')
        assert worker.wait()==0
        doc['state']=worker.stderr.read().strip() or 'complete'
        path.write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':main()
