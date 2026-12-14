"""Small receipts for numeric feasibility checks. Never emit real digit paths."""
from collections import Counter, defaultdict
import json
from inputs import (BULK, OUT, CELLS, KEYS, base, w721lib, material)

def check_plants():
    decks=material()
    stats=Counter()
    with (BULK/'plant.in').open() as f:
        for i,cell in enumerate(CELLS):
            j,A,N,mode,m,n=map(int,next(f).split())
            assert (i,N,mode,m,n)==(j,82,int(cell[-1]=='out'),9,2)
            for _ in range(A+1):
                next(f)
            traces=[]
            B=decks[base.STARTS[cell[0]][0]]
            for b in range(m):
                count,*line=map(int,next(f).split())
                assert count==len(line)
                frame=cell[4]
                packet=w721lib.enc_sd(B,line,frame,[base.C0[b],66,5][:frame])
                traces.append(packet[frame:])
            for k in range(n):
                next(f)
            # Locate the earliest literal wire rejoin sustained to payload t=44.
            starts=[]
            for u,v in ((0,1),(6,8)):
                a,b=traces[u],traces[v]
                starts.append(1+max(t for t in range(45) if a[t]!=b[t]))
            stats[tuple(starts)]+=1
    print('wire suffix starts',stats)
    return {str(k):v for k,v in stats.items()}

def main_table():
    literals=json.loads((OUT/'literal.json').read_text())
    rows=json.loads((OUT/'decisions.json').read_text())['cells']
    alias={}
    for i,r in enumerate(rows):
        st=literals['cells'][i]
        assert list(CELLS[i])==st['cell'] and i==st['id']==r['id']
        for t,d in enumerate(r['block_depths'],24):
            key=i//4,i%2,t+st['cell'][4]
            val=(d,t in r['conditional_only'])
            assert alias.setdefault(key,val)==val
    assert len(alias)==5040
    print('distinct primary blocks',Counter(alias.values()))
    by_lang={}
    for lang in base.LANGS:
        assert len({base.keyed(k,lang) for k in KEYS})==len(KEYS)
        for mode in ('row','out'):
            sel=[r for r in rows if CELLS[r['id']][2]==lang and CELLS[r['id']][-1]==mode]
            by_lang[lang+' '+mode]={
                'reset_fail_t':Counter(r['reset']['first'] for r in sel),
                'peak_reset':max(max(r['reset']['widths']) for r in sel),
                'first_block_fail_t':Counter(24+int(r['block_depths'][0]) for r in sel),
                'block_depths':Counter(''.join(r['block_depths'] for r in sel))}
    return by_lang

def affine():
    lines=defaultdict(list)
    for worker in (0,1):
        for row in (BULK/f'affine{worker}.txt').read_text().splitlines():
            i,j,t,status,d,e,back,h,k=row.split()
            i,j,t,d,e,h,k=map(int,(i,j,t,d,e,h,k))
            assert i in range(0,96,8) and j%2==worker
            assert j in range(9840 if i%16 else 6560)
            assert status=='?' or back=='?' or status==back
            assert 0<e<=5000000 and 0<k<=5000000
            steps=lines[i,j]
            assert t==50+8*len(steps) and t<=90
            assert not steps or steps[-1][1]!='-' or steps[-1][4]!='-'
            steps.append((t,status,d,e,back,h,k))
    output={}
    for i in range(0,96,8):
        n=9840 if i%16 else 6560
        closed,unresolved={},[]
        tally=Counter()
        maxes=[0,0]
        depth=['']*3
        for j in range(n):
            steps=lines[i,j]
            for t,v,d,e,u,h,k in steps:
                tally['trials']+=1
                tally['edges']+=e
                tally['reverse_edges']+=k
                tally['caps']+=int(v=='?')+int(u=='?')
                maxes=[max(maxes[0],e),max(maxes[1],k)]
            if steps and steps[-1][1]==steps[-1][4]=='-':
                idx=str(len(steps)-1)
                closed[j]=idx
                depth[0]+=idx
                depth[1]+=str(steps[-1][2])
                depth[2]+=str(steps[-1][5])
            else:
                unresolved.append([j,steps])
                for a in range(3):
                    depth[a]+='?'
        assert len(closed)+len(unresolved)==n
        labels=Counter(closed.values())
        print(i,dict(tally),maxes,dict(labels),'unresolved',len(unresolved))
        output[i]=dict(n=n,summary=tally,maximum=maxes,closed=labels,
                       rejected_at=depth[0],forward_depth=depth[1],reverse_depth=depth[2],
                       unresolved=unresolved)
    total=Counter()
    for r in output.values():
        total.update(r['summary'])
        total.update(r['closed'])
        total['missing']+=len(r['unresolved'])
    summary=dict(totals=total,table=output)
    print(total)
    (OUT/'affine.json').write_text(json.dumps(summary,separators=(',',':'))+'\n')

def fork():
    alpha='0123456789ABC'
    result={}
    groups=defaultdict(Counter)
    unresolved=[]
    for i in range(0,96,8):
        result[i]=['?']*(9840 if i%16 else 6560)
    seen=set()
    for worker in (0,1):
        for line in (BULK/f'fork{worker}.txt').read_text().splitlines():
            i,j,a,d,e,b,h,k=line.split()
            i,j,d,e,h,k=map(int,(i,j,d,e,h,k))
            assert j%2==worker and (i,j) not in seen
            seen.add((i,j))
            assert 0<=e<=5000000 and 0<=k<=5000000
            c=groups[i]
            c['count']+=1
            c['edges']+=e
            c['check_edges']+=k
            c['max_edges']=max(c['max_edges'],e,k)
            if '?' in (a,b):
                c['caps']+=1
                unresolved.append((i,j,a,b))
                continue
            assert a==b and d==h
            if a=='-':
                assert e==k and d<12
                c['rejected']+=1
            else:
                assert a=='+' and d==12
                c['survive']+=1
                unresolved.append((i,j,a,b))
            result[i][j]=alpha[d]
    summary=Counter()
    for i,r in result.items():
        c=groups[i]
        c['missing']=len(r)-c['count']
        c['depths']=Counter(r)
        result[i]=''.join(r)
        print(i,dict(c))
        summary.update(r)
    print(summary,'tested',len(seen),'unresolved incl feasible',len(unresolved))
    (OUT/'fork.json').write_text(json.dumps(dict(depths=result,counts=groups,totals=summary,
                                              unresolved=unresolved),separators=(',',':'))+'\n')


if __name__=='__main__':
    import sys
    if sys.argv[1]=='primary':
        data=dict(groups=main_table(),wire_rejoins=check_plants())
        (OUT/'primary.json').write_text(json.dumps(data,indent=1)+'\n')
    elif sys.argv[1]=='fork':
        fork()
    else:
        affine()
