"""Mechanism of centered false calls and sensitivity to ordinary flanks."""
from screen import *
from randompacks import enumerate_sets


def recreate(row,arm,h,c,designs):
    rand=rng(('placement-' if designs else '')+arm,c)
    z=[rand.choice(b) for b in designs] if designs else packs
    if designs:
        assert [[list(pair) for pair in b] for b in z]==row['placement']
    packet=plant(shuffle(E,0,rand),h,rand,z)
    m=matrix(packet)
    assert [[*k,v] for k,v in sorted(m.items())]==row['matrix']
    return packet,z


def partition(row,z,h):
    bins=[{}, {}, {}]
    for p,i,j,m in row['matrix']:
        k=(p,i,j)
        if (i,j) in z[p]:
            bins[0][k]=m
        elif m in weights:
            u=i+{1:0,2:1,4:3}[m]
            overlaps=[abs(u-a-h) for a,b in z[p] if j-i==b-a and abs(u-a-h)<9]
            bins[1 if overlaps else 2][k]=m
    v=[score(d) for d in bins]
    assert [sum(col) for col in zip(*v)]==row['score']
    return [a[:2] for a in v]


def move(x,old,new,rand):
    packet=shuffle(E,0,rand)
    splits=0
    for p,(orig,dest) in enumerate(zip(old,new)):
        y=list(packet[p])
        for (i,j),(u,v) in zip(orig,dest):
            roles=canon(x[p][i:i+12]+x[p][j:j+12])
            if v==u+12 and roles[11]==roles[12]:
                splits+=1
                roles=canon(roles[:12]+tuple(max(roles)+1 if r==roles[12] else r for r in roles[12:]))
            while True:
                labels=rand.sample(alphabet,max(roles)+1)
                vals=[labels[t] for t in roles]
                y[u:u+12],y[v:v+12]=vals[:12],vals[12:]
                if no_doubles(y):
                    break
            assert canon(y[u:u+12]+y[v:v+12])==roles
            assert canon(y[u:u+12])==canon(x[p][i:i+12])
            assert canon(y[v:v+12])==canon(x[p][j:j+12])
        packet[p]=tuple(y)
    m=matrix(packet)
    assert m==replay(packet)
    return [splits,*score(m)]


def plain(x,h,rand):
    y=[None]*9
    while None in y:
        bg=shuffle(E,0,rand)
        for p,z in enumerate(packs):
            if y[p] is not None:
                continue
            b=list(bg[p])
            for i,j in z:
                for s in (i,j):
                    b[s+h:s+h+9]=x[p][s+h:s+h+9]
            if no_doubles(b):
                y[p]=tuple(b)
    return y


def run(mode):
    source=json.loads((OUT/'screen.json').read_text())
    other=json.loads((OUT/'placement.json').read_text())
    designs=[list(enumerate_sets(p)) for p in range(9)]
    result={}
    for arm,h in [('tail',3),('center',1)]:
        rows=[]
        for c,(first,second) in enumerate(zip(source[arm],other[arm])):
            x,z=recreate(first,arm,h,c,None)
            if mode=='flanks':
                packet=plain(x,h,rng('ordinary-flanks-'+arm,c))
                r=trial(packet,'ordinary-flanks-'+arm+str(c),199)
                d={(p,i,j):m for p,i,j,m in r['matrix']}
                r['intended']=[d[p,i,j] for p,b in enumerate(z) for i,j in b]
                rows.append(r)
            else:
                y,t=recreate(second,arm,h,c,designs)
                r=dict(lex=partition(first,z,h),random=partition(second,t,h),
                       to_random=move(x,z,t,rng('to-random-'+arm,c)),
                       to_lex=move(y,t,z,rng('to-lex-'+arm,c)))
                if second['call']!=(arm=='tail'):
                    check=trial(y,'recheck-'+arm+str(c),1999)
                    assert check['matrix']==second['matrix']
                    r['larger']=check
                    print(arm,c,r['random'],check['tails'],flush=True)
                rows.append(r)
        if mode=='flanks':
            print(arm,sum(r['call'] for r in rows),Counter(m for r in rows for m in r['intended']),flush=True)
        result[arm]=rows
    return result


if __name__=='__main__':
    mode=sys.argv[1]
    assert mode in ('flanks','diagnose')
    start=time.monotonic()
    out=run(mode)
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (OUT/(mode+'.json')).write_text(json.dumps(out,separators=(',',':'))+'\n')
