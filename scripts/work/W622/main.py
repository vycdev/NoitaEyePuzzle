import json,subprocess,time
from common import OUT,TMP,LENGTHS,clean,data,rng,shuffle,wire

def update(h,x,a,b,f,p=83):
    return (h**3+a*x+b if f else (h+a*x+b)**3)%p

def solve(h,y,a,b,f):
    return ((y-h**3 if f else pow(y,55,83)-h)-b)*pow(a,-1,83)%83

def plant(i):
    arm=i%8
    payload,rev,f=arm//4,(arm//2)%2,arm%2
    r=rng('plant',i)
    a=r.randrange(1,83)
    b,h,y=[r.randrange(83) for _ in range(3)]
    packet=[]
    for n in LENGTHS:
        while True:
            s=[] if payload or rev else [66]
            last=int(rev and not payload)
            while len(s)<n-payload-1-last:
                x=r.randrange(83)
                if not s or x!=s[-1]:s.append(x)
            goal=y
            if last:
                goal=pow(y-a*66-b,55,83) if f else (pow(y,55,83)-a*66-b)%83
            k=h
            for x in s:k=update(k,x,a,b,f)
            s.append(solve(k,goal,a,b,f))
            k=update(k,s[-1],a,b,f)
            if last:s.append(solve(k,y,a,b,f))
            raw=[66]*payload+s[::(-1 if rev else 1)]
            assert raw[0]==66 and len(raw)==n
            if clean(raw):break
        # Corrupt an interior character, leaving the head and no-double rule intact.
        t=s.copy()
        t[2]=next(z for z in range(83) if z not in s[1:4])
        for seq,valid in [(s,True),(t,False)]:
            k=h
            for x in seq:k=update(k,x,a,b,f)
            assert (k==y)==valid
        packet.append(s)
    return (83,0,arm,a,b,h,y),packet

def invoke(binary,txt):
    start=time.monotonic()
    res=subprocess.run([TMP/binary],input=txt,text=True,capture_output=True)
    if res.returncode:raise RuntimeError(res.stderr)
    return [list(map(int,l.split())) for l in res.stdout.splitlines()],time.monotonic()-start

def run(jobs):
    rows,t=invoke('cubic',''.join(' '.join(map(str,h))+'\n'+wire(s) for h,s in jobs))
    assert len(rows)==len(jobs)
    return rows,t

def frames(s,mode):
    for arm in range(8):
        yield (83,mode,arm,0,0,0,0),[v[arm//4:][::(-1 if arm&2 else 1)] for v in s]

def tiny():
    jobs=[]
    for p in (5,11):
        for i in range(6):
            r=rng('tiny'+str(p),i)
            s=[[r.randrange(p) for _ in range(j+1)] for j in range(9)]
            if i==0:s=[s[0]]*9
            if i==1:s=[s[0]]*8+[[(s[0][0]+1)%p]]
            for f in range(2):jobs.append(((p,2,f,0,0,0,0),s))
    rows,t=run(jobs)
    count=0
    for ((p,_,f,*rest),s),row in zip(jobs,rows):
        expected=[]
        hist=[0]*9
        pref=[0]*9
        for a in range(1,p):
            for b in range(p):
                table=[[update(k,x,a,b,f,p) for k in range(p)] for x in range(p)]
                for h in range(p):
                    ys=[]
                    for seq in s:
                        k=h
                        for x in seq:k=table[x][k]
                        ys.append(k)
                    flags=[z==ys[0] for z in ys]
                    expected.extend([sum(v<<j for j,v in enumerate(flags)),ys[0]])
                    hist[sum(flags)-1]+=1
                    for j in range(9):pref[j]+=all(flags[:j+1])
                    count+=1
        assert row==expected+pref+hist+[0]
    return count

def main():
    start=time.monotonic()
    receipt={'tiny':tiny()}
    plants,t=run([plant(i) for i in range(24)])
    assert all(v[-1]==1 for v in plants)
    receipt.update(plant_seconds=t,plants=[v[:9] for v in plants])
    print('plants checked',t,flush=True)
    s=data()
    nulls,t=run([job for i in range(19) for job in frames(shuffle(s,'N',i),0)])
    receipt.update(N_seconds=t,N=[v[:9] for v in nulls])
    print('N done',t,flush=True)
    eyes,t=run(list(frames(s,1)))
    inv,u=invoke('inverse',''.join(str(arm)+'\n'+wire(s) for arm in range(8)))
    assert inv==[v[:-1] for v in eyes]
    assert all(v[0]==sum(v[9:])==82*83**2 for v in eyes)
    receipt.update(eyes_seconds=t,inverse_seconds=u,eyes=inv,total_seconds=time.monotonic()-start)
    print(inv,receipt['total_seconds'])
    (OUT/'primary.json').write_text(json.dumps(receipt,indent=1)+'\n')

if __name__=='__main__':main()
