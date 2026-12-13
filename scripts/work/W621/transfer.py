"""Cross-panel agreement without insisting on a single shared chart."""
import link as c
import lines,tile
import subprocess,time,json
from collections import Counter,defaultdict


def items(words,rows,side):
    lock=[4,0][side]
    opts=tile.choices(words)
    for p,j,g,m in sorted(lines.sequential(words,rows)):
        h=i=0;last=None;t=[];y=[]
        cut=len(''.join(words[:3]))
        while i<len(opts):
            v=opts[i][m>>i&1]
            h=1-h if v==last else 0
            t.append((v,h));last=v
            y.append(rows[p][j+len(t)-1+(g if i>=cut else 0)])
            i+=len(v)
        assert c.base.code(t)==c.base.code(y)
        yield p,g,t,y,tile.free(t,words,lock)


def direct(data):
    ids=sorted({v for d in data for p,g,t,y,f in d for v in t})
    number={v:i for i,v in enumerate(ids)}
    buf=[]
    for group in data:
        buf.append(str(len(group)))
        for p,g,t,y,f in group:
            buf.append(' '.join(map(str,[p,g,len(t)]+[n for v,x,z in zip(t,y,f) for n in (number[v],x,int(z),len(v[0]))])))
    text=subprocess.check_output(['generated/work_W621/transfer'],input='\n'.join(buf).encode()).decode().splitlines()
    def parse(lines):
        n,m,k=map(int,lines[0].split())
        return dict(total=n,common=m,quota=k,hist=[{i:int(v) for i,v in enumerate(line.split()) if int(v)} for line in lines[1:]])
    return [parse(text[:4]),parse(text[4:])]


def stem(t,y,f):
    keys=[];n=0
    for v,x,z in zip(t,y,f):
        if z:continue
        keys.append((v,x))
        n+=len(v[0])
        if n==3:return tuple(keys)
        if n>3:return None


def bits(left,right):
    table=defaultdict(lambda:bytearray((len(right)+7)//8))
    for j,(p,g,t,y,f) in enumerate(right):
        def setbit(key):table[key][j//8]|=1<<(j%8)
        setbit(p)
        if not g:setbit('plain')
        setbit(stem(t,y,f))
        seen=Counter()
        for v,x,z in zip(t,y,f):
            setbit(v);setbit((v,x))
            if z:
                setbit((v,x,seen[v]));seen[v]+=1
            else:setbit((v,x,'L'))
    post={k:int.from_bytes(a,'little') for k,a in table.items()}
    plain=post.get('plain',0)
    full=(1<<len(right))-1
    stats=[dict(total=0,common=0,quota=0,hist=[Counter() for _ in range(3)]) for _ in range(2)]
    pop=lambda m:bin(m).count('1')
    for p,g,t,y,f in left:
        live=full^post.get(p,0)
        strict=live;locked=0
        key=stem(t,y,f)
        exact=post.get(key,0) if key else 0
        seen=set();counts=[live]
        for v,x,z in zip(t,y,f):
            strict &= ~post.get(v,0)|post.get((v,x),0)
            if not z:locked|=post.get((v,x,'L'),0)
            elif v not in seen:
                seen.add(v);i=0
                while (v,x,i) in post:
                    good=post[v,x,i];i+=1
                    counts.append(0)
                    for k in range(len(counts)-1,0,-1):
                        counts[k]=(counts[k]&~good)|(counts[k-1]&good)
                    counts[0]&=~good
        for d,valid in zip(stats,[0 if g else plain,full]):
            if not valid:continue
            d['total']+=pop(live&valid)
            d['common']+=pop(strict&valid)
            for k,mask in enumerate(counts):
                if not mask:continue
                if k>=4:d['quota']+=pop(mask&valid&strict)
                for hist,cond in zip(d['hist'],[valid,valid&locked,valid&exact]):
                    val=mask&cond
                    if val:hist[k]+=pop(val)
    return stats


def main():
    start=time.monotonic()
    words=c.source()
    for width in (1,2):
        data=[]
        a,b=c.menu(words)[width-1]
        ids=sorted(set(a[0]+b[0]))
        for side,(t,f) in enumerate((a,b)):
            data.append([(side,0,t,[ids.index(v)+shift for v in t],f) for shift in (0,40)])
        test=direct(data)
        assert test==bits(*data)
        assert test[0]['hist'][1]=={len(c.transfers(a,b)['outside']):2}
    rows=c.base.eyes()
    data=[list(items(w,rows,i)) for i,w in enumerate(words)]
    x=direct(data)
    print(x,time.monotonic()-start,flush=True)
    assert x==bits(*data)
    (c.OUT/'transfer.json').write_text(json.dumps(dict(stats=x,seconds=time.monotonic()-start),indent=1)+'\n')


if __name__=='__main__':main()
