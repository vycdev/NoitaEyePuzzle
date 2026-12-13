"""From repository root, python3 -B scripts/work/W607/trial.py."""
import sys, random, re, hashlib, json, time, unicodedata
from collections import Counter
from pathlib import Path
sys.path.append('scripts/work/W532')
import prepare as src

OUT=Path('results/work/W607')
EX='BCDFQWXZÅ'
ABC=''.join(c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ' if c not in EX)
assert ABC=='AEGHIJKLMNOPRSTUVYÄÖ'
S=' ,.'
RULES=[a+b for a in 'AB' for b in 'XPC']
def rng(a,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W607|{a}|{i}'.encode()).digest(),'big'))

def parts(r,a):
    return divmod(r,4) if a=='A' else (r%20,r//20)

def parse(y,rule):
    a,b=rule
    count=[0]*20
    state=run=best=start=letters=0
    prev=66
    text=[]
    errors=[]
    for i,r in enumerate(y):
        if r>=80:
            text.append(S[r-80])
            run=0
        else:
            x,v=parts(r,a)
            text.append(ABC[x])
            letters+=1
            expected=count[x] if b=='C' else state
            if expected==v:
                run+=1
                if run>best:
                    best,start=run,i+1-run
            else:
                errors.append((i,v,expected))
                run=0
            count[x]=(count[x]+1)%4
            state=(state+1+(x if b=='X' else prev))%4
        prev=r
    return ''.join(text),dict(n=letters,correct=letters-len(errors),first=errors[:1],
                              longest=best,start=start)

def emit(t,rule,free=None):
    # Independent inverse via literal rank lists and unbounded sums.
    a,b=rule
    table={c:list(range(j*4,j*4+4)) if a=='A' else list(range(j,80,20))
           for j,c in enumerate('AEGHIJKLMNOPRSTUVYÄÖ')}
    out=[66]
    total=0
    seen=Counter()
    for i,c in enumerate(t):
        if c in S:
            out.append({' ':80,',':81,'.':82}[c])
        else:
            v=(seen[c] if b=='C' else total)%4 if free is None else free[i]
            total+=1+(list(table).index(c) if b=='X' else out[-1])
            seen[c]+=1
            out.append(table[c][v])
    return out[1:]

def restore(y,chart,m):
    # Scatter base-five digits directly into printed row slots, including partial pairs.
    rows=[[None]*len(row) for row in m['rows']]
    for j,value in enumerate([m['values'][0],chart[66]]+[chart[r] for r in y]):
        p=m['trigrams'][j]['row_pair']
        u=2*p
        # Address by running position within this row pair.
        if not j or p!=last: col=0
        cells=[(u,col),(u,col+1),(u+1,col)] if col%3==0 else [
            (u+1,col),(u+1,col-1),(u,col)]
        for (r,c),d in zip(cells,(value//25,value//5%5,value%5)):
            assert rows[r][c] is None
            rows[r][c]=d
        col+=2 if col%3==0 else 1
        last=p
    return rows

def sources():
    k=dict(src.books())
    raw=unicodedata.normalize('NFC',Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text())
    raw=raw.split('*** END OF')[0]
    sections=re.split(r'^( +\w+ runo *)$',raw,flags=re.M)
    verse=sections[2::2]
    assert [''.join(filter(str.isalpha,s.upper())) for s in verse]==k['FI']
    def profile(s):
        ct=Counter(filter(str.isalpha,s.upper()))
        return dict(total=sum(ct.values()),excluded={c:ct[c] for c in EX},
                    others={c:n for c,n in ct.items() if c not in ABC+EX},letters=dict(ct))
    prof={'verse':profile(''.join(verse)), 'headings':profile(''.join(sections[1::2])),
          'intro':profile(sections[0].split('Kalevala 1849')[-1])}
    def normalize(s):
        return ' '.join(re.findall(r'[^\W\d_]+[,.]?',s.upper()))
    k['FI']=[normalize(s) for s in verse]
    return k,prof

def controls(k):
    spans=sorted([(j,m.start(),m.group()) for j,run in enumerate(k['EN'])
                  for m in re.finditer('['+ABC+']+',run)],key=lambda z:-len(z[2]))
    log={}
    for rule in RULES:
        a=rule[0]
        allr=list(range(83))
        t,_=parse(allr,rule)
        assert emit(t,rule,[parts(r,a)[1] for r in allr])==allr
        for t in [' ,.', 'AA ,AA.A,A',ABC*5,'A, .A']:
            z,w=parse(emit(t,rule),rule)
            assert t==z and not w['first']
        for lang,runs in k.items():
            choices=[]
            for i in range(24):
                g=rng(lang,i+1)
                n=src.lens[i%9]
                for _ in range(100000):
                    if lang=='EN':
                        j,p,t=spans[i]
                        n=len(t)
                        break
                    j=g.randrange(len(runs))
                    p=g.randrange(len(runs[j])-n+1)
                    t=runs[j][p:p+n]
                    if set(t)<=set(ABC+S): break
                else: raise ValueError(lang)
                y=emit(t,rule)
                z,w=parse(y,rule)
                assert z==t and not w['first']
                h=g.choice([l for l,c in enumerate(t) if c in ABC])
                damaged=y.copy()
                x,v=parts(y[h],a)
                damaged[h]=4*x+(v+1)%4 if a=='A' else x+20*((v+1)%4)
                z,w=parse(damaged,rule)
                assert w['first']==[(h,(v+1)%4,v)] and z==t and emit(z,rule)!=damaged
                choices.append([j+1,p,n,h])
            log[lang+rule]=choices
    return log

def draw(Y,i):
    g=rng('N',i)
    packet=[]
    for y in Y:
        z=y.copy()
        while True:
            g.shuffle(z)
            if src.legal(z,66): break
        packet.append(z)
    return packet

def scan(Y,physical=None):
    results={}
    for rule in RULES:
        panels=[]
        for j,y in enumerate(Y):
            t,w=parse(y,rule)
            if physical:
                chart,ms=physical
                m=ms[src.corpus.NAMES[j]]
                free=emit(t,rule,[parts(r,rule[0])[1] for r in y])
                assert free==y and restore(free,chart,m)==m['rows']
                z=emit(t,rule)
                w['rank_diff']=sum(r!=s for r,s in zip(y,z))
                w['eye_diff']=sum(a!=b for row,ref in zip(restore(z,chart,m),m['rows'])
                                  for a,b in zip(row,ref))
                assert (z==y)==(not w['first'])==(w['eye_diff']==0)
            panels.append(w)
        results[rule]=panels
    win=max(RULES,key=lambda r:max(w['longest'] for w in results[r]))
    return results,win,max(w['longest'] for w in results[win])

def render(Y,r):
    return '\n'.join(n+' |'+parse(y,r)[0]+'|' for n,y in zip(src.names,Y))

if __name__=='__main__':
    tic=time.perf_counter()
    k,prof=sources()
    checks=controls(k)
    print(prof)
    chart,Y=src.eyes()
    assert chart[66]==66
    stats,win,obs=scan(Y,(chart,src.corpus.load()))
    null=[]
    for i in range(1,200):
        Z=draw(Y,i)
        _,r,m=scan(Z)
        null.append([m,r])
    top=max(range(1,200),key=lambda i:null[i-1][0])
    p=(1+sum(m>=obs for m,r in null))/200
    print(win,obs,p,top,null[top-1],Counter(m for m,r in null))
    for r,panels in stats.items():
        print(r,*[sum(w[key] for w in panels) for key in ('n','correct','rank_diff','eye_diff')],
              [w['longest'] for w in panels],[w['first'] for w in panels])
    records=dict(profile=prof,plants=checks,panels=stats,null=null,top=top,p=p)
    (OUT/'trial.json').write_text(json.dumps(records,ensure_ascii=False))
    readings='\n\n'.join([r+'\n'+render(Y,r+'X') for r in 'AB']+
                          [f'N {top} {null[top-1][1]}\n'+render(draw(Y,top),null[top-1][1])])
    (OUT/'readings.txt').write_text(readings+'\n')
    print(readings,time.perf_counter()-tic)
