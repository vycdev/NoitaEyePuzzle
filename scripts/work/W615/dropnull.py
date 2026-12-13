"""Upper-tail test for any two-panel embedding with two omissions."""
import json,sys,time,subprocess
import crib as c
from middle import batch


def packet(x,h,arm):
    y=c.shuffle(x,h) if arm=='N' else x
    a,bs=c.texts(h if arm=='text' else 0)
    return y,[''.join(z.lower() if f else z for z,f in a+b) for b in bs]


def run(proc,y,t,full):
    proc.stdin.write(str(int(full))+'\n'+''.join(' '.join(map(str,[len(v)]+v))+'\n' for v in y)+'\n'.join(t)+'\n')
    proc.stdin.flush()
    hits={}
    while True:
        line=proc.stdout.readline().strip()
        assert line
        if line.startswith('end'):
            count=int(line.split()[1])
            assert count==195048 or (not full and hits)
            return hits,count
        u,v,h,i,j,*w=map(int,line.split())
        z=y[u]+y[v]
        text=''.join(l for k,l in enumerate(t[h]) if k not in (i,j))
        assert u!=v and sorted(set(w))==w and len(w)==41
        assert c.conflict(text,[z[k] for k in w])[0]==41
        hits[f'{c.NAMES[u]}{c.NAMES[v]}_{h}_{i}_{j}']=w


def audit(proc,x):
    hits,n=run(proc,*packet(x,0,'E'),True)
    print('actual',len(hits),time.monotonic()-start,flush=True)
    reference=json.loads((c.OUT/'defect_index.json').read_text())['hits']
    assert hits.keys()<=reference.keys() and len(hits)==8
    for arm in ['N','text']:
        y,t=packet(x,1,arm)
        good,n=run(proc,y,t,True)
        jobs=[]
        for k in good:
            pair,h,i,j=k.split('_')
            u,v=c.NAMES.index(pair[:2]),c.NAMES.index(pair[2:])
            jobs.append((y[u]+y[v],[],''.join(z for l,z in enumerate(t[int(h)]) if l not in (int(i),int(j)))))
        r=c.rng('dropcheck'+arm,1)
        while len(jobs)<len(good)+50:
            u,v=r.sample(range(9),2)
            h=r.randrange(3)
            i,j=sorted(r.sample(range(43),2))
            if f'{c.NAMES[u]}{c.NAMES[v]}_{h}_{i}_{j}' in good:continue
            jobs.append((y[u]+y[v],[],''.join(z for l,z in enumerate(t[h]) if l not in (i,j))))
        assert [a==2 for a,w in batch(jobs)]==[True]*len(good)+[False]*50
        print(arm,len(good),time.monotonic()-start,flush=True)
        out[arm]=[len(good),50]
    out['actual']=list(hits)


if __name__=='__main__':
    start=time.monotonic()
    arm=sys.argv[1]
    x=c.eyes()
    out={}
    with subprocess.Popen(['generated/work_W615/dropnull'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        if arm=='audit': audit(proc,x)
        else:
            assert arm in ['N','text']
            hits=[]
            steps=0
            for i in range(1,1000):
                result,n=run(proc,*packet(x,i,arm),False)
                steps+=n
                if result:hits.append(i)
                elapsed=time.monotonic()-start
                if i%20==0 or i in (1,5):print(arm,i,len(hits),steps,elapsed,flush=True)
                if elapsed>=1770 or (len(hits)>=50 and elapsed*999/i>1750):break
            out.update(hits=hits,trials=i,steps=steps,lower=(1+len(hits))/1000)
        proc.stdin.close()
    out['seconds']=time.monotonic()-start
    (c.OUT/('dropnull_'+arm+'.json')).write_text(json.dumps(out,indent=1)+'\n')
