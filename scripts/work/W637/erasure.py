"""Generate W637-specific supporting-edge conditions in the W621 mask checker."""
import subprocess,itertools as it,time,json,os
from pathlib import Path
from collections import Counter
from screen import sources,base,OUT,rng,pattern
import masks
bulk=Path('generated/work_W637')

def build():
    s=Path('scripts/work/W621/masks.cpp').read_text()
    s=s.replace('int w=0, b=0;', 'int w=0, b=0, targets=0;')
    s=s.replace('    int outside()', '    int total()const{return (a||left)?targets:0;}\n    int outside()')
    s=s.replace('if(data.f[i]) ++e.b;', '++e.targets; if(data.f[i]) ++e.b;')
    s=s.replace('if(e.outside()||e.lock())','if(e.total())')
    s=s.replace('branch(0,0,false);','branch(0,0,0,false);')
    s=s.replace('int count,bool lock','int count,int free,bool lock')
    s=s.replace('if(count>=4){','if(count>=4&&free>=2){')
    s=s.replace('if((count>=4||!e.outside())','if(count>=4&&(free>=2||!e.outside())')
    s=s.replace('branch(i+1,count+e.outside(),','branch(i+1,count+e.total(),free+e.outside(),')
    s=s.replace('if(blocked[v]||taken[x])','if((!split&&blocked[v])||taken[x])')
    s=s.replace('    void evaluate(int arm){','''    bool split=false;
    void evaluate(int arm){
        if(split){
            // A forced vote fixes an entire glyph. Other glyphs are independent.
            int best[84]={},nkeep=0;
            for(int x:labels){
                for(int v=1;v<=k;v++){
                    if(taken[x]&&assign[x]!=v)continue;
                    if(cells[v][x].w>cells[best[x]][x].w)best[x]=v;
                }
                nkeep+=cells[best[x]][x].w;
            }
            if(nkeep>score[arm]){
                score[arm]=nkeep;keep[arm].clear();
                for(int i=0;i<n;i++)keep[arm]+=best[y[i]]==data.t[i]?'1':'0';
            }
            ++checked;
            return;
        }''')
    s=s.replace('int bindings[84];','int bindings[84],assign[84];')
    s=s.replace('bindings[v]=x;', 'bindings[v]=x;assign[x]=v;')
    s=s.replace('Instance d;d.read();Scan s(d);','Instance d;d.read();Scan s(d);cin>>s.split;')
    src=bulk/'masks.cpp'
    src.write_text(s)
    subprocess.run(['clang++','-std=c++17','-O3',src,'-o',bulk/'masks'],check=True,
                   env={**os.environ,'TMPDIR':str(bulk.resolve())})

def qualify(a,b,x,y,keep,split):
    t=a[0]+b[0];z=x+y
    edges={(v,c) for v,c,h in zip(z,t,keep) if h=='1'}
    if len(edges)>len(set(v for v,c in edges)) or (not split and len(edges)>len(set(c for v,c in edges))):return -1
    l=[(i,j) for i,c in enumerate(a[0]) for j,d in enumerate(b[0]) if c==d and x[i]==y[j]
       and keep[i]==keep[len(x)+j]=='1']
    outside={j for i,j in l if a[1][i] and b[1][j]}
    if len({j for i,j in l})<4 or len(outside)<2:return 0
    return 1+int(any(not a[1][i] and not b[1][j] for i,j in l))

def run(cases):
    raw=str(len(cases))+'\n'+'\n'.join(masks.pack(a,b,z)+' '+str(split) for a,b,z,split in cases)
    lines=iter(subprocess.check_output([bulk/'masks'],input=raw,text=True).splitlines())
    for a,b,z,split in cases:
        calls=int(next(lines))
        grades=[]
        for arm in range(3):
            best,*parts=next(lines).split()
            best=int(best)
            hist=list(map(int,next(lines).split()))
            freq=dict(zip(hist[::2],hist[1::2]))
            assert max(freq)==best
            if best>=0:
                p,j,q,k=map(int,parts[:4]);keep=parts[-1]
                x=z[p][j:j+len(a[0])];y=z[q][k:k+len(b[0])]
                assert keep.count('1')==best and qualify(a,b,x,y,keep,split)>=arm
            grades.append(dict(best=best,first=parts,scores=freq))
        yield dict(calls=calls,grades=grades)
    assert not list(lines)

def tiny():
    cases=[(a,b,y,split) for a,b,y in masks.tiny() for split in range(2)]
    for (a,b,y,split),d in zip(cases,run(cases)):
        hist=[Counter() for _ in range(3)]
        for u,v in it.permutations(y):
            best=[-1]*3
            for z in range(1024):
                keep=f'{z:010b}'
                h=qualify(a,b,u,v,keep,split)
                for k in range(h+1):best[k]=max(best[k],keep.count('1'))
            for k,n in enumerate(best):hist[k][n]+=1
        assert hist==[g['scores'] for g in d['grades']]

if __name__=='__main__':
    start=time.monotonic()
    build();tiny()
    x=base.eyes();words=sources()[1]
    cases=[(*[pattern(w,m) for w in words],x,split) for m in range(2) for split in range(2)]
    out=list(run(cases))
    for d in out:print([(g['best'],403864-g['scores'].get(-1,0)) for g in d['grades']])
    (OUT/'erasure.json').write_text(json.dumps(dict(results=out,seconds=time.monotonic()-start),indent=1)+'\n')
