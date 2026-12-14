"""One conditional comparison on all linked separated-context placements."""
from source import *
from context import anchors,direct
from anchor import common
from scan import nulls
import subprocess
B=Path('generated/work_W660')

def shuffle(x,arm,k):
    cut=0 if arm=='N' else 23
    r=rng(arm,k)
    result=[]
    for row in x:
        w=list(row[cut:])
        while True:
            r.shuffle(w)
            y=row[:cut]+bytes(w)
            if legal(y):break
        assert Counter(y)==Counter(row) and y[:cut]==row[:cut]
        result.append(y)
    return result

def layout(arms,lines):
    ids=sorted(lines)
    by={i:k for k,i in enumerate(ids)}
    cfg=[]
    for j,ps in enumerate(arms.values()):
        for a,b in ps:
            w,v=lines[a][0],lines[b][0]
            pre=len(''.join(w));post=0
            if j:
                k,=[i for i in range(len(w)) if w[i]!=v[i]]
                pre=len(''.join(w[:k]))
                post=len(''.join(w[k+1:]))
            cfg.append([by[a],by[b],pre,post,j])
    return cfg,ids

def header(proc,cfg,n):
    proc.stdin.write(f'{len(cfg)} {n}\n')
    for row in cfg:proc.stdin.write(' '.join(map(str,row))+'\n')

def execute(proc,x,ids,seq=None):
    proc.stdin.write(str(int(seq is not None))+'\n')
    for row in x:proc.stdin.write(''.join(chr(c+33) for c in row)+'\n')
    if seq is not None:
        for i in ids:
            proc.stdin.write(' '.join(s.upper().translate(str.maketrans('ÄÖÅ','123')) for s in seq[i])+'\n')
    proc.stdin.flush()
    row=list(map(int,proc.stdout.readline().split()))
    assert len(row)==6
    return row

def audit(arms,lines,seq,x):
    out=[]
    for arm,ps in arms.items():
        h=Counter()
        for i,j in ps:
            a,c=map(str.upper,seq[i]);b,d=map(str.upper,seq[j])
            e=[(m,r) for m,r in common(lines[i][0],lines[j][0]) if seq[i][0][m]==seq[j][0][r]]
            for p,s,q,t,u,v in anchors(a,b,e,x):
                h['anchors']+=1
                g=s+len(a);f=t+len(b)
                z,_=direct(a+b,u+v,c,d,x[p],x[q],g,f,None)
                h.update(z)
        out.extend(h[k] for k in ('anchors','full','extra'))
    return out

def start():
    return subprocess.Popen([B/'contexts'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)

def tests():
    with start() as proc:
        header(proc,[[0,1,6,0,0],[2,3,2,4,1]],4)
        for k in range(1,25):
            r=rng('context-control',k)
            seq=[('ABCDEF','GHI'),('ABCDEF','GJK'),('ABZCDEF','GHI'),('ABXYCDEF','GJK')]
            w=r.sample(range(83),26)
            x=[bytes(w[ord(c)-65] for c in a+'MN'+b) for a,b in seq]+[bytes(w[:1])]*5
            z=execute(proc,x,range(4),seq)
            assert z[1]>=1 and z[2]>=1 and z[4]>=1 and z[5]>=1
        proc.stdin.close()
        assert proc.wait()==0

def run():
    t0=time.perf_counter()
    tests()
    arms,lines,_,_=roster()
    seq=encode(lines)
    assert set(''.join(''.join(z) for z in seq.values()).upper())<=set('ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ')
    x=physical()[0]
    cfg,ids=layout(arms,lines)
    with start() as proc:
        header(proc,cfg,len(ids))
        obs=execute(proc,x,ids,seq)
        assert obs==audit(arms,lines,seq,x)
        print(obs,flush=True)
        out=dict(observed=obs)
        for arm in ['N','head','text']:
            rows=[]
            for k in range(1,1000):
                y=x if arm=='text' else shuffle(x,arm,k)
                s=encode(lines,k) if arm=='text' else None
                z=execute(proc,y,ids,s)
                if k==1:assert z==audit(arms,lines,s or seq,y)
                rows.append(z)
            h=Counter(z[1]+z[4] for z in rows)
            p=(1+sum(v for k,v in h.items() if k>=obs[1]+obs[4]))/1000
            out[arm]=dict(hist=h,p=p,draws=rows)
            print(arm,h,p,time.perf_counter()-t0,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    out['seconds']=time.perf_counter()-t0
    save('surrogates',out)
if __name__=='__main__':run()
