import sys, hashlib, random, json, time, subprocess
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W622'))
import common
from matched import masks
OUT=ROOT/'results/work/W643'
TMP=ROOT/'generated/work_W643'
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W643|{arm}|{i}'.encode()).digest(),'big'))
common.rng=rng

def frame(s,f):
    return [w[f//2:][::1-2*(f%2)] for w in s]

def advance(h,x,a,b):
    if h==0:return 83
    return (a*x+b+(0 if h==83 else pow(h,-1,83)))%83

def trace(w,h,a,b):
    t=[h]
    for x in w:t.append(advance(t[-1],x,a,b))
    return t

def plant(i):
    f=i%4
    r=rng('plant',i)
    a,b=r.randrange(1,83),r.randrange(83)
    h=[0,83,r.randrange(1,83)][(i//4)%3]
    target=r.randrange(83)
    y=advance(target,66,a,b) if f==1 else target
    packet=[]
    for n in common.LENGTHS:
        while True:
            w=[66] if f==0 else []
            while len(w)<n-f//2-(f==1)-1:
                x=r.randrange(83)
                if not w or x!=w[-1]:w.append(x)
            u=trace(w,h,a,b)[-1]
            if not u:continue
            w.append((target-advance(u,0,a,b))*pow(a,-1,83)%83)
            if f==1:w.append(66)
            s=[66]*(f//2)+w[::1-2*(f%2)]
            if common.clean(s):break
        assert len(s)==n and s[0]==66 and trace(w,h,a,b)[-1]==y
        packet.append(s)
    return frame(packet,f),[a,b,h,y]

def run():
    t=time.monotonic()
    jobs=[(plant(i),0) for i in range(24)]
    s=common.data()
    fixed=masks()
    for arm,m,n in [('E',None,1),('N',None,99),('M',fixed,99)]:
        for i in range(n):
            packet=s if arm=='E' else common.shuffle(s,arm,i,m)
            if m:assert all(w[k]==v[k] for w,v,g in zip(s,packet,m) for k in g)
            for f in range(4):jobs.append(((frame(packet,f),[0]*4),int(arm=='E')))
    buf=''.join(' '.join(map(str,[audit]+key))+'\n'+common.wire(w) for (w,key),audit in jobs)
    lines=subprocess.check_output([TMP/'screen'],input=buf,text=True).splitlines()
    assert len(lines)==len(jobs)
    rows=[]
    for line,((ws,key),audit) in zip(lines,jobs):
        z=list(map(int,line.split()))
        hist=z[-10:-1]
        assert sum(hist)==82*83*84 and len(z)==10+4*hist[-1]
        hits=[z[k:k+4] for k in range(0,len(z)-10,4)]
        if key[0]:assert key in hits
        for a,b,h,y in hits:
            assert all(trace(w,h,a,b)[-1]==y for w in ws)
        rows.append(dict(hist=hist,max=z[-1],hits=hits))
    out={'plants':rows[:24],'E':rows[24:28]}
    for i,arm in enumerate('NM'):
        groups=[rows[k:k+4] for k in range(28+i*396,28+(i+1)*396,4)]
        assert all(g[0]['hist']==g[2]['hist'] and g[1]['hist']==g[3]['hist'] for g in groups)
        vals=[sum(len(x['hits']) for x in g) for g in groups]
        obs=sum(len(x['hits']) for x in out['E'])
        out[arm]=dict(groups=groups,maxima=Counter(max(x['max'] for x in g) for g in groups),
                      total=sum(vals),p=(1+sum(v>=obs for v in vals))/100)
        print(arm,out[arm]['maxima'],sum(vals),out[arm]['p'])
    out['seconds']=time.monotonic()-t
    print(out['E'],out['seconds'])
    (OUT/'screen.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':run()
