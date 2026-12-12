"""Cross-check histograms and compare unconditioned edits against dense plants."""
from screen import *
from random import Random


def independent(x):
    # For every window mark coordinates of each previous occurrence (distance
    # zero is reserved for novel symbols). Predecessor distance survives
    # removal of earlier text iff the predecessor still falls inside.
    prev=[]
    last={}
    for i,c in enumerate(x):
        prev.append(i-last[c] if c in last else 99)
        last[c]=i
    return [bytes(v if v<=k else 0 for k,v in enumerate(prev[i:i+9]))
            for i in range(len(x)-8)]


def second(packet,strong_only=False):
    hits=[{},{}]
    for p,g in enumerate(G):
        if not g:
            continue
        x=packet[p]
        words=independent(x)
        freq=[9-u.count(0) for u in words]
        for (i,j) in g:
            for t,h in enumerate((0,1,3)):
                n=freq[i+h]
                if n<(3 if strong_only else 1) or words[i+h]!=words[j+h]:
                    continue
                veto=8*all((x[i+a]==x[i+b])==(x[j+a]==x[j+b])
                           for a,b in combinations(range(12),2))
                for k in range(int(n>=3),int(strong_only)-1,-1):
                    d=hits[k]
                    d[p,i,j]=d.get((p,i,j),0)|veto|(1<<t)
    return hits


def verify_draw(x,base,row):
    for p,b in enumerate(x):
        assert no_doubles(b) and all(b[i]==base[p][i] for i in A[p])
        assert all(sorted(b[i] for i in g)==sorted(base[p][i] for i in g)
                   for g in blocks[row][p])


def copied(h,c):
    rand=rng('unconditioned'+str(h),c)
    active=set(range(9))
    packet=[None]*9
    while active:
        draw=shuffle(E,0,rand)
        for p in list(sorted(active)):
            y=list(draw[p])
            for i,j in packs[p]:
                y[j+h:j+h+9]=y[i+h:i+h+9]
            if no_doubles(y):
                packet[p]=tuple(y)
                active.remove(p)
    return packet


def run(packet,arm,n,primary=None):
    observed=second(packet)
    for m,d in zip(observed,(1,3)):
        assert m==matrix(packet,links=d)==replay(packet,links=d)
    out=[dict(obs=score(m),matrix=[[*k,v] for k,v in sorted(m.items())],
              tails=[],hist=[]) for m in observed]
    if primary:
        assert out[1]['matrix']==primary['matrix']
    for row,name in enumerate(('N','R')):
        dist=[Counter(),Counter()]
        gen=sampler(packet,blocks[row]) if arm else None
        for c in range(n):
            rand=rng(arm+name,c)
            x=gen(rand) if arm else shuffle(packet,row,rand)
            verify_draw(x,packet,row)
            weak,strong=second(x,primary is not None and bool(arm))
            assert strong==matrix(x)
            if not (arm and primary):
                assert weak==matrix(x,links=1)
                dist[0][tuple(score(weak))]+=1
            dist[1][tuple(score(strong))]+=1
        for d,r in zip(dist,out):
            if d:
                r['hist'].append([[*v,k] for v,k in sorted(d.items())])
                r['tails'].append((1+sum(k for v,k in d.items() if v[2]>=r['obs'][2]))/(1+n))
    for r in out:
        if r['tails']:
            r['call']=r['obs'][0]>0 and min(r['tails'])<=.025 and max(r['tails'])<=.05
    if primary:
        assert out[1]['hist']==primary['hist'] and out[1]['call']==primary['call']
    return out


if __name__=='__main__':
    start=time.monotonic()
    original=json.loads((OUT/'screen.json').read_text())
    mode=sys.argv[1]
    result={}
    if mode=='crosscheck':
        for arm,h in [('tail',3),('center',1)]:
            for c,trial0 in enumerate(original[arm]):
                rand=rng(arm,c)
                packet=plant(shuffle(E,0,rand),h,rand)
                run(packet,arm+str(c),199,trial0)
            result[arm]=len(original[arm])
            print(arm,'validated',flush=True)
    elif mode=='weak':
        result['eye']=run(E,'',999,original['eyes'])
        print(result['eye'][0]['obs'],result['eye'][0]['tails'],flush=True)
        for h in (3,1):
            trials=[]
            for c in range(24):
                packet=copied(h,c)
                ts=run(packet,f'ordinary{h}-{c}',199)
                donors=Counter(9-len(set(packet[p][i+h:i+h+9]))
                               for p,z in enumerate(packs) for i,j in z)
                trials.append(dict(donors=donors,scores=ts))
            result[h]=trials
            print(h,[sum(t['scores'][k]['call'] for t in trials) for k in (0,1)],flush=True)
    else:
        raise ValueError(mode)
    result['seconds']=time.monotonic()-start
    print(result['seconds'])
    (OUT/(mode+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
