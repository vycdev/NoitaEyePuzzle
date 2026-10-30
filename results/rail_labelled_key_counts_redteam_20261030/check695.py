#!/usr/bin/env python3
import decimal, hashlib, itertools, json, math, random, sys
from pathlib import Path
P=Path(__file__).resolve().parent
D=decimal.Decimal;decimal.getcontext().prec=100
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def count(n,m):
    if m<0 or 2*m>n:return 0
    v=1
    for j in range(m):v=v*(n-2*j)*(n-2*j-1)//(2*(j+1))
    return v
def log(n):return D(n).ln()/D(2).ln()
def fmt(n):return str(n.quantize(D('.000000000001'),rounding=decimal.ROUND_HALF_EVEN))
def expected():
    out=[]; deck=math.factorial(83)
    for k in (4,6,8):
        f=(40*k+41)//82;b=k-f;cf=count(41,f);cb=count(42,b);c=cf*cb
        for d in range(4):
            totals={str(a):deck*c**a for a in (27,30)}
            for a,v in totals.items(): assert abs(log(v)-(log(deck)+int(a)*log(c)))<D('1e-95')
            out.append(dict(k=k,d=d,mF=f,mB=b,railF=str(cf),railB=str(cb),actions=str(c),action_bits=fmt(log(c)),deck=str(deck),deck_bits=fmt(log(deck)),totals={a:str(v) for a,v in totals.items()},total_bits={a:fmt(log(v)) for a,v in totals.items()}))
    return out
def check_table():
    expected_rows=expected(); actual=json.loads((P/'TABLE.json').read_text()); assert actual==expected_rows
    lines=(P/'TABLE.md').read_text().splitlines();assert len(lines)==14
    for line,row in zip(lines[2:],expected_rows):
        v=[x.strip() for x in line.strip('|').split('|')]
        assert v==list(map(str,[row['k'],row['d'],row['mF'],row['mB'],row['railF'],row['railB'],row['actions'],row['action_bits'],row['deck'],row['deck_bits'],row['totals']['27'],row['total_bits']['27'],row['totals']['30'],row['total_bits']['30']]))
# Independent literal enumeration: choose occupied subset, then pair its first member.
def pairings(v):
    if not v:yield ();return
    for j in range(1,len(v)):
        for rest in pairings(v[1:j]+v[j+1:]):yield ((v[0],v[j]),)+rest
def img(n,m):
    for v in itertools.combinations(range(n),2*m):
        for pairs in pairings(v):
            a=list(range(n))
            for x,y in pairs:a[x]=y;a[y]=x
            yield tuple(a)
def check_all():
    c=json.loads((P/'CENSUS.json').read_text())
    for cell in c['cells']:
        n,m=cell['n'],cell['m'];images=sorted(set(img(n,m)))
        assert len(images)==cell['count']==count(n,m) and sha(images)==cell['digest']
    assert len(c['cells'])==sum(n//2+1 for n in range(11))
    product=sorted((a,b) for a in img(7,3) for b in img(8,3));assert len(set(product))==44100==c['product_count'] and sha(product)==c['product_digest']
    specs=json.loads((P/'SPECIMENS.json').read_text());assert len(specs)==384
    F=set(range(0,82,2));B=set(range(83))-F
    for k in (4,6,8):assert [s['i'] for s in specs if s['k']==k]==list(range(128))
    for s in specs:
        digest=s['digest']; rec={a:b for a,b in s.items() if a!='digest'};assert sha(rec)==digest
        selected=s['selected']
        rng=random.Random(695000000+s['k']*1000+s['i']); rebuilt=[];tail=[]
        for rail,m in ((sorted(F),(40*s['k']+41)//82),(sorted(B),s['k']-(40*s['k']+41)//82)):
            if s['i']==1:rail.reverse()
            elif s['i']==2:rail=rail[1:]+rail[:1]
            elif s['i']>=3:rng.shuffle(rail)
            pairs=[[rail[j],rail[j+1]] for j in range(0,len(rail)-1,2)]
            rebuilt+=pairs[:m];tail+=pairs[m:]
        assert rebuilt==selected and tail==s['suffix']
        used=[v for p in selected for v in p];assert len(set(used))==2*s['k']
        assert sum(p[0] in F for p in selected)==(40*s['k']+41)//82
        assert all((x in F)==(y in F) and x!=y for x,y in selected)
        t=list(range(83))
        for x,y in selected:t[x]=y;t[y]=x
        assert [(x+1)%83 for x in t]==s['action']
        for suffix in (s['suffix'],s['alt_suffix']):
            full=selected+suffix;flat=[v for p in full for v in p]
            assert len(full)==41 and len(set(flat))==82 and all((x in F)==(y in F) for x,y in full)
    assert [r['actions'] for r in expected()[::4]]==['102016359900','5307095074717800','124335286797372958125']
    assert [r['action_bits'] for r in expected()[::4]]==['36.570009572958','52.236843817659','66.752797694242']
    assert expected()[0]['deck_bits']=='413.899300670409'
check_table()
if len(sys.argv)>1 and sys.argv[1]=='full':check_all()
print('independent reconstruction PASS', 'full' if len(sys.argv)>1 else 'table')
