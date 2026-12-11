"""From repository root, python3 -B scripts/work/W464/screen.py."""
import csv, hashlib, json, random, re, time, unicodedata
from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_right

BOOKS = dict(en=Path('data/reference_texts/kalevala_english_pg5186.txt'),
             fi=Path('data/reference_texts/kalevala_finnish_pg7000.txt'))
CSV = Path('data/derived/trigrams.csv')
JS = Path('data/derived/messages.json')
OUT = Path('results/work/W464')
ARMS = [[('east4',72),('west4',75),('east5',73)],
        [('east1',58),('west1',60),('east2',70)]]

def readbook(lang):
    lines = BOOKS[lang].read_text(encoding='utf-8-sig').splitlines()
    pattern = r'RUNE [IVXL]+\.' if lang=='en' else r' +\S+ runo'
    heads = [i for i,l in enumerate(lines) if re.fullmatch(pattern,l)]
    assert len(heads)==50,heads
    end = lines.index('EPILOGUE',heads[-1]) if lang=='en' else next(
        i for i,l in enumerate(lines) if l.startswith('*** END OF'))
    for a,b in zip(heads,heads[1:]+[end]):
        if lang=='en':
            while lines[a+1].isupper():
                a+=1
        chars, cuts, ln = [],bytearray(),{}
        for i in range(a+1,b):
            if lines[i]=="BOOK II": continue
            new=True
            row=unicodedata.normalize('NFC',lines[i])
            for c in unicodedata.normalize('NFC',row.casefold()):
                if c.isalpha():
                    ln.setdefault(i+1,len(chars))
                    chars.append(c)
                    cuts.append(new)
                    new=False
                else:
                    new=True
        yield ''.join(chars),cuts,dict(zip(ln.values(),ln))

def signature(x):
    first={}
    return bytes(first.setdefault(c,i) for i,c in enumerate(x))

def same(x,y):
    return len(x)==len(y) and all((x[i]==x[j])==(y[i]==y[j])
                                  for i in range(len(x)) for j in range(i))

def score(x):
    return sum(c in x[:28] for c in x[28:])

def parts(packet):
    e,l,r=packet
    return [e[:28]]+l,[e[28:]]+r

def patterns(packet):
    return [tuple(map(signature,p)) for p in parts(packet)]

def accepts(x,packet):
    a,b=patterns(packet)
    return (signature(x)==signature(packet[0]) and
            set(a)=={signature(x[:28])} and set(b)=={signature(x[28:])})

def replay(x,packet):
    a,b=parts(packet)
    return (same(x,packet[0]) and all(same(x[:28],y) for y in a)
            and all(same(x[28:],y) for y in b))

def eyes():
    d=json.loads(JS.read_text())['messages']
    v={k:[t['value'] for t in m['trigrams']] for k,m in d.items()}
    tab=defaultdict(list)
    for t in csv.DictReader(CSV.open()):
        k=t['message']
        assert len(tab[k])==int(t['index'])
        tab[k].append(int(t['value']))
    assert v==tab
    packet=(v['east3'][63:109], *[[v[k][i:i+n] for k,i in group]
                                 for group,n in zip(ARMS,[28,18])])
    nxt={}
    for k,i in ARMS[1]:
        nxt[k]=dict(label=v[k][i+18],implied=[v['east3'][91+j] for j in range(18)
                                         if v[k][i+j]==v[k][i+18]])
    nxt['printed']=v['east3'][109]
    return packet,nxt

def plant(x,rng):
    used=set()
    def sub(y):
        keys=sorted(set(y))
        m=dict(zip(keys,rng.sample(range(83),len(keys))))
        assert tuple(m.items()) not in used
        used.add(tuple(m.items()))
        return [m[c] for c in y]
    p=(sub(x),[sub(x[:28]) for _ in range(3)],[sub(x[28:]) for _ in range(3)])
    assert accepts(x,p) and replay(x,p)
    for donor in p[1]+p[2]:
        old=donor[0]
        donor[0]=next(c for c in donor if c!=old)
        assert not accepts(x,p) and not replay(x,p)
        donor[0]=old
    return p

def main():
    start=time.monotonic()
    packet,nxt=eyes()
    info=dict(hashes={str(f):hashlib.sha256(f.read_bytes()).hexdigest()
                      for f in [CSV,JS,*BOOKS.values()]}, packet=packet,next_cell=nxt,
              predictions=score(packet[0]),books={},plants=[],hits=[])
    a,b=patterns(packet)
    target=signature(packet[0])
    gen=random.Random(464)
    exchange=random.Random(464399)
    banks=[0]*399
    for lang in BOOKS:
        runes=list(readbook(lang))
        pools=[[],[]]
        for ri,(s,cuts,ln) in enumerate(runes):
            assert 46<=len(s)<65536
            for i in range(len(s)-45):
                pools[cuts[i+28]].append(ri*65536+i)
        def window(z):
            ri,i=divmod(z,65536)
            return runes[ri][0][i:i+46]
        def locate(z):
            ri,i=divmod(z,65536)
            s,cuts,ln=runes[ri]
            keys=list(ln)
            return dict(runo=ri+1,start=i,words=[j for j in range(46) if cuts[i+j]],
                        lines=[ln[keys[bisect_right(keys,i)-1]]]+[ln[k] for k in keys if i<k<i+46],
                        line_cuts=[k-i for k in keys if i<=k<i+46])
        planted=defaultdict(list)
        for split in (False,True):
            for case in range(12):
                pool=pools[case%2]
                z,w=gen.sample(pool,2)
                if not split: w=z
                x=window(z)[:28]+window(w)[28:]
                p=plant(x,gen)
                row=dict(lang=lang,split=split,left=locate(z),right=locate(w),
                         predictions=score(x),continuous=0,original=False)
                info['plants'].append(row)
                planted[signature(p[0])].append((row,p,z))
        counts=[]
        for cut,pool in enumerate(pools):
            c=Counter(windows=len(pool),early=0,late=0,both=0,whole=0,full=0)
            early=[]
            for z in pool:
                x=window(z)
                full=signature(x)
                for row,p,origin in planted.get(full,()):
                    assert accepts(x,p) and replay(x,p)
                    row['continuous']+=1
                    row['original'] |= origin==z
                l=signature(x[:28])
                r=signature(x[28:])
                ok1=all(t==l for t in a)
                ok2=all(t==r for t in b)
                if ok1:
                    early.append(z)
                    c['early']+=1
                if ok2: c['late']+=1
                if ok1 and ok2: c['both']+=1
                if full==target:
                    c['whole']+=1
                    if ok1 and ok2:
                        assert replay(x,packet)
                        c['full']+=1
                        info['hits'].append(dict(lang=lang,location=locate(z),text=x,score=score(x)))
            counts.append(c)
            for j in range(399):
                for z,w in zip(early,exchange.sample(pool,len(early))):
                    x=window(z)[:28]+window(w)[28:]
                    if accepts(x,packet):
                        assert replay(x,packet)
                        banks[j]=max(banks[j],score(x))
        info['books'][lang]=dict(letters=sum(len(s) for s,_,_ in runes),
            alphabet=''.join(sorted(set(''.join(s for s,_,_ in runes)))),cut_counts=counts)
    assert all(r['original'] for r in info['plants'] if not r['split'])
    obs=max([0]+[h['score'] for h in info['hits']])
    info.update(obs=obs,null_hist=dict(Counter(banks)),p=(1+sum(v>=obs for v in banks))/400,
                seconds=time.monotonic()-start)
    (OUT/'screen.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in info.items() if k not in ['plants','hashes']})
    print(Counter((r['lang'],r['split'],r['continuous']) for r in info['plants']))
if __name__=='__main__': main()
