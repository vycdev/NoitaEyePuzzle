"""Use W732's per-panel reordering test with visits grouped by predecessor."""
from decision import *
import os

def build():
    source=Path('scripts/work/W732/orbit.cpp').read_text()
    assert source.count('assert(k<=9);')==1
    # Panels are just rows of clock sets here. W732 uses vectors for the rows.
    source=source.replace('assert(k<=9);','assert(k<=16);')
    add=Path('scripts/work/W820/span.hpp').read_text()
    marker='    void refine(Trace &tr,int i,int count){'
    assert source.count(marker)==1
    source=source.replace(marker,add+marker+"""
        if(span(tr,i,count)){
            for(int mode=0;mode<2;mode++)for(int a=0;a<int(sizes.size());a++)
                if(count<sizes[a])++tr.late[mode][a][1];
            return;
        }
    """)
    temp=GEN/'orbit16.cpp'
    header=Path('scripts/work/W732/permute.hpp').read_text()
    assert header.count('label[82][9]')==1
    temp.write_text(source.replace('#include "permute.hpp"',header.replace('#pragma once','').replace('label[82][9]','label[82][16]')))
    env=dict(os.environ,TMPDIR=str(GEN.absolute()),CLANG_MODULE_CACHE_PATH=str((GEN/'modules').absolute()))
    subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-O3','-DREORDER','-Iscripts/work/W732',
                    str(temp),'-o',str(GEN/'permute')],check=True,env=env)
    temp.unlink()


def schedule(tr,n=N,q=16,rev=False):
    if rev:
        return [[sorted(set(t for row in tr for t,(r,x) in enumerate(row) if r==y and x%q==h))
                 for h in range(q)] for y in range(n)]
    z=[[set() for h in range(q)] for y in range(n)]
    for row in tr:
        for t,(r,x) in enumerate(row):
            z[r][x%q].add(t)
    return [[sorted(ts) for ts in row] for row in z]


def tracks(d,msgs,rev=False):
    out={}
    for base,rule in c.RULES:
        B=d[base]
        tr,ev=visits(B,rule,msgs,c.STOPS[base][0])
        if tr is not None:
            if rev:
                itev=iter(ev)
                tr=[[(y,x) for y,x,s in it.islice(itev,len(row)-w.start_of(*rule))] for row in msgs]
            out[c.name(base,rule)]=schedule(tr,rev=rev)
    return out


def scan(schedule,rev=False,**options):
    c.GEN=GEN
    data=c.scan(schedule,'reverse' if rev else 'forward',reorder=True,**options)
    data['stages'][1]='span_or_bins'
    return data


def coarse(z,draw,p):
    return sum(any(len({c.ordinal(draw[t],2,1,p) for t in ts})>1 and
                   len({c.ordinal(draw[t],3,1,p) for t in ts})>1 for ts in row) for row in z)


def checks():
    start=cpu()
    g=rng('orbit')
    stat=c.Counter()
    for p,u in ((7,3),(11,2),(31,3),(67,2),(257,3)):
        schedules={}
        for i in range(10):
            tr=[[(g.randrange(4),g.randrange(16)) for _ in range(1+i*3)] for j in range(4)]
            schedules[str(i)]=schedule(tr,4)
        dirs=[scan(schedules,d,p=p,g=u,first=2 if d else 1,widths=(1,2,3)) for d in (False,True)]
        assert dirs[0]['traces']==dirs[1]['traces']
        for k,z in schedules.items():
            hist=[0]*5
            ok=c.Counter()
            for s in c.tape(1,p-1,p,u):
                stream=c.tape(s,30,p,u)
                hist[coarse(z,stream,p)]+=1
                ev=[(r,h,stream[t]) for r,row in enumerate(z) for h,ts in enumerate(row) for t in ts]
                for mode in range(2):
                    for a in range(1,4):
                        # Enumerate unordered groups and all within-class orders independently.
                        def legal(group):
                            for h in range(16):
                                demands=[(r,c.ordinal(v,len(group),mode,p)) for r,x,v in ev if x==h and r in group]
                                if not any(all(order[o]==r for r,o in demands) for order in it.permutations(group)):
                                    return False
                            return True
                        @lru_cache(None)
                        def possible(ranks,left):
                            if not left:
                                return not ranks
                            return any(legal(group) and possible(tuple(x for x in ranks if x not in group),left-1)
                                       for m in range(1,len(ranks)-left+2)
                                       for group in it.combinations(ranks,m) if group[0]==ranks[0])
                        name='FR'[mode]+str(a)
                        ok[name]+=possible(tuple(range(4)),a)
                        stat['tiny']+=1
                        stat['positive']+=possible(tuple(range(4)),a)
            rec=dirs[0]['traces'][k]
            assert rec['histogram']==hist
            for name,v in ok.items():
                assert rec['stages'][name][4]>=v
    # Fresh full-size delays, test both directions at their correct lanes.
    import practice
    d=decks()
    for lang,(alpha,text) in enumerate(old.books()):
        for base,rule in c.RULES:
            for mode in range(2):
                s=g.randrange(1,P)
                st=w.start_of(*rule)
                orders=practice.free(g,lang,16)
                B=d[base]
                msgs=[]
                for j,L in enumerate(c.LENS):
                    off=g.randrange(len(text)-L-1)
                    letters=[alpha.index(x) for x in text[off:off+L+1-st]]
                    msgs.append(emit(B,rule,mode,s,[B[74+j],66,5][:st],letters,orders)[0])
                tr,_=visits(B,rule,msgs,s)
                z=schedule(tr)
                assert z==schedule(tr,rev=True)
                for rev in (False,True):
                    for k in (0,g.choice([1,63,64,127,255,256])):
                        anchor=c.step(s)*pow(c.G,k if rev else -k,P)%P
                        got=scan({'p':z},rev,first=anchor,limit=k+1,widths=(len(alpha),))['traces']['p']
                        assert got['stages']['FR'[mode]+str(len(alpha))][4]>=1
                        if k==0:
                            assert got['minimum']==coarse(z,c.tape(c.step(s),max(c.LENS)),P)
                        stat['packed']+=1
                stat['plants']+=1
    stat['cpu']=cpu()-start
    print(stat)
    save('orbit_checks',stat)


if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='controls':
        build()
        checks()
    else:
        rev=mode=='reverse'
        null=mode=='null'
        size=int(sys.argv[2]) if len(sys.argv)>2 else P-1
        for pid,d,msgs in packets():
            if (pid=='eyes')==null: continue
            z=tracks(d,msgs,rev)
            result=scan(z,rev,limit=size)
            print(pid,result['cpu'],[(k,v['minimum'],sum(v['histogram'][:37]),v['stages']['R37'][4])
                                       for k,v in result['traces'].items()],flush=True)
            save('orbit_'+mode+'_'+pid,result)
