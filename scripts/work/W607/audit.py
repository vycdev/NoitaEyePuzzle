"""Independent prefix checks. Shares only the primary receipt and input files."""
import csv, json, random, re, hashlib, unicodedata, time
from pathlib import Path
from collections import Counter, defaultdict
from itertools import accumulate, groupby

O=Path('results/work/W607')
alpha='AEGHIJKLMNOPRSTUVYÄÖ'
special=' ,.'
cells={'A':[(c,i) for c in alpha for i in range(4)],
       'B':[(c,i) for i in range(4) for c in alpha]}
for l in cells: cells[l].extend((c,None) for c in special)
d=json.loads((O/'trial.json').read_text())
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()

def wire():
    ms=json.loads(Path('data/derived/messages.json').read_text())['messages']
    by=defaultdict(list)
    for row in csv.DictReader(open('data/derived/trigrams.csv')):
        assert int(row['index'])==len(by[row['message']])
        by[row['message']].append(row['digits_base5'])
    chart=sorted({v for seq in by.values() for v in seq[1:]})
    assert len(chart)==83
    y=[]
    for name,seq in by.items():
        assert chart.index(seq[1])==66
        y.append([chart.index(r) for r in seq[2:]])
    return chart,y,[ms[name]['rows'] for name in by]

def scatter(rows,chart,y):
    # The first triangle is carried unchanged. Interleave top and bottom substrings.
    raw=''.join(str(rows[i][j]) for i,j in [(0,0),(0,1),(1,0)])
    it=iter([raw,chart[66]]+[chart[r] for r in y])
    diff=0
    for top,bot in zip(rows[::2],rows[1::2]):
        u=l=''
        while len(u)<len(top):
            a,b,c=next(it)
            u+=a+b
            l+=c
            if len(u)<len(top):
                a,b,c=next(it)
                l+=b+a
                u+=c
        assert (len(u),len(l))==(len(top),len(bot))
        diff+=sum(int(x)!=z for x,z in zip(u+l,top+bot))
    assert next(it,None) is None
    return diff

def verify(y,layout,rule,canonical=False):
    cell=cells[layout]
    t=''.join(cell[r][0] for r in y)
    indices=[i for i,c in enumerate(t) if c in alpha]
    if rule=='C':
        ph=[t.count(t[i],0,i)%4 for i in indices]
    else:
        inc=[alpha.index(t[i])+1 if rule=='X' else 1+(y[i-1] if i else 66)
             for i in indices]
        ph=[a%4 for a in accumulate(inc,initial=0)]
    mask=['.']*len(y)
    faults=[]
    for i,w in zip(indices,ph):
        v=cell[y[i]][1]
        if v==w: mask[i]='*'
        else: faults.append([i,v,w])
    matches=[(len(m[0]),-m.start()) for m in re.finditer(r'\*+',''.join(mask))]
    size,pos=max(matches,default=(0,0))
    stats=dict(n=len(indices),correct=mask.count('*'),first=faults[:1],longest=size,start=-pos)
    out=None
    if canonical:
        out=[cell.index((c,None)) if c in special else None for c in t]
        for j,i in enumerate(indices):
            w=ph[j] if rule!='P' else (j+sum(out[h-1] if h else 66 for h in indices[:j]))%4
            out[i]=cell.index((t[i],w))
    return t,stats,out

def book(en):
    path='english_pg5186' if en else 'finnish_pg7000'
    lines=unicodedata.normalize('NFC',Path(f'data/reference_texts/kalevala_{path}.txt').read_text()).splitlines()
    runs=[]
    heads=''
    intro=''
    have=False
    for row in lines:
        s=row.strip()
        if not s: continue
        if s==('THE END' if en else '*** END OF') or s.startswith('*** END OF'): break
        if (re.fullmatch(r'RUNE [IVXL]+\.',s) if en else s.endswith(' runo') and len(s.split())==2):
            runs.append([])
            heads+=s.upper()
            skip=en
        elif runs:
            if skip: skip=False
            elif s!='BOOK II': runs[-1].append(s.upper())
        elif s=='Kalevala 1849': have=True
        elif have: intro+=s.upper()
    assert len(runs)==50
    if en: return [''.join(filter(str.isalpha,''.join(r))) for r in runs]
    for key,text in [('verse',''.join(''.join(r) for r in runs)),('headings',heads),('intro',intro)]:
        assert Counter(filter(str.isalpha,text))==d['profile'][key]['letters']
    def norm(run):
        words=[]
        for flag,chunk in groupby(' '.join(run),key=str.isalpha):
            seg=''.join(chunk)
            if flag: words.append(seg)
            elif words and seg[0] in ',.': words[-1]+=seg[0]
        return ' '.join(words)
    return list(map(norm,runs))

def samples():
    books={'EN':book(True),'FI':book(False)}
    for label,plants in d['plants'].items():
        lang,a,b=label[:2],*label[2:]
        for j,p,n,h in plants:
            t=books[lang][j-1][p:p+n]
            y=[cells[a].index((c,None if c in special else 0)) for c in t]
            _,_,z=verify(y,a,b,True)
            text,st,canon=verify(z,a,b,True)
            assert text==t and not st['first'] and canon==z
            c,v=cells[a][z[h]]
            z[h]=cells[a].index((c,(v+1)%4))
            text,st,repair=verify(z,a,b,True)
            assert text==t and st['first']==[[h,(v+1)%4,v]] and repair==canon!=z

def packet(Y,arm,i):
    g=random.Random()
    g.seed(int(hashlib.sha256(f'W607|{arm}|{i}'.encode()).hexdigest(),16))
    if arm=='R':
        a=[r for r in range(80) if r!=66]
        b=a[:]
        g.shuffle(b)
        chart=dict(zip(a,b))
        return [[chart.get(r,r) for r in y] for y in Y]
    Z=[]
    for y in Y:
        z=list(y)
        while True:
            g.shuffle(z)
            if not any(r==s for r,s in zip([66]+z,z)): break
        Z.append(z)
    return Z

def measure(Z):
    scores={a+b:max(verify(y,a,b)[1]['longest'] for y in Z) for a in 'AB' for b in 'XPC'}
    r=max(scores,key=scores.get)
    return [scores[r],r]

if __name__=='__main__':
    tic=time.perf_counter()
    samples()
    chart,Y,rows=wire()
    for a in 'AB':
        for b in 'XPC':
            for j,y in enumerate(Y):
                t,w,z=verify(y,a,b,True)
                w.update(rank_diff=sum(r!=s for r,s in zip(y,z)),eye_diff=scatter(rows[j],chart,z))
                assert w==d['panels'][a+b][j]
                assert scatter(rows[j],chart,[cells[a].index((c,cells[a][r][1])) for c,r in zip(t,y)])==0
    def render(Z,r):
        return '\n'.join(n+' |'+verify(y,*r)[0]+'|' for n,y in zip(names,Z))
    assert [measure(packet(Y,'N',i)) for i in range(1,200)]==d['null']
    top=d['top']
    rule=d['null'][top-1][1]
    expected='\n\n'.join([a+'\n'+render(Y,a+'X') for a in 'AB']+
                     [f'N {top} {rule}\n'+render(packet(Y,'N',top),rule)])
    assert expected+'\n'==(O/'readings.txt').read_text()
    R=[measure(packet(Y,'R',i)) for i in range(1,1000)]
    top=max(range(1,1000),key=lambda i:R[i-1][0])
    r=R[top-1][1]
    obs=measure(Y)
    p=(1+sum(s>=obs[0] for s,_ in R))/1000
    text=render(packet(Y,'R',top),r)
    print(obs,top,R[top-1],p,Counter(s for s,_ in R),text,sep='\n')
    (O/'audit.json').write_text(json.dumps(dict(R=R,top=top,p=p,text=text),ensure_ascii=False))
    print(time.perf_counter()-tic)
