"""Run from repository root with python3 -B."""
import sys, random, json, hashlib, csv, time, math
from collections import Counter, defaultdict
from pathlib import Path
sys.path[:0] = ['scripts','scripts/work/W445']
import corpus, replay

L = (98,102,117,101,136,123,118,119,113)
ARMS = ('rotate','prefer','uniform')
OUT = Path('results/work/W521')

def draw(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W521|{arm}|{i}'.encode()).digest(),'big'))

def books(lang):
    words,pin = replay.words_from_public_book(lang)
    return [''.join(words[i]) for i in range(17,51)],pin

class Source:
    def __init__(self,lang):
        self.runs,self.pin = books(lang)
        self.starts = defaultdict(list)
        self.pool = ''
        self.alpha = sorted(set(''.join(self.runs)))
        for s in self.runs:
            self.pool += s[:-135]
            for i,c in enumerate(s[:-97]):
                self.starts[c].append((s,i))
    def packet(self,r):
        h = r.choice(self.pool)
        rows = []
        for n in L:
            while True:
                s,i = r.choice(self.starts[h])
                if i+n <= len(s):
                    rows.append(s[i:i+n])
                    break
        return rows

def chart(alpha,h,r):
    a = alpha[:]
    r.shuffle(a)
    k,m = divmod(83,len(a))
    labels = [i for i in range(83) if i!=66]
    r.shuffle(labels)
    return {c:([66] if h==c else [])+[labels.pop() for _ in range(k+(c in a[:m])-(h==c))] for c in alpha}

def emit(rows,key,arm,r,trace):
    result = []
    for row in rows:
        counts = dict.fromkeys(key,0)
        out = [66]
        counts[row[0]]=1
        for i,c in enumerate(row[1:],1):
            bank = key[c]
            k = len(bank)
            if arm=='rotate':
                idx = counts[c]%k
                counts[c]+=1
            else:
                w = 9*(k-1) if arm=='prefer' else 1
                ban = out[-1] if c==row[i-1] else -1
                skip = bank.index(ban) if ban!=-1 else k
                ticket = r.randrange(w+k-1-(w if skip==0 else int(skip<k)))
                if trace is not None:
                    trace.append(ticket)
                idx = ticket+1 if skip==0 else max(0,ticket-w+1)
                if skip and idx>=skip:
                    idx+=1
            out.append(bank[idx])
        result.append(out)
    return result

def audit(rows,key,arm,trace,out):
    assert sorted(sum(key.values(),[]))==list(range(83))
    tickets = iter(trace)
    for row,wire in zip(rows,out):
        assert len(row)==len(wire) and wire[0]==key[row[0]][0]==66
        if arm=='rotate':
            for c,bank in key.items():
                projection = [x for a,x in zip(row,wire) if a==c]
                assert projection==(bank*len(row))[:len(projection)]
        else:
            for c,b,x in zip(row[1:],wire,wire[1:]):
                bank=key[c]
                f = 1 if arm=='uniform' else 9*len(bank)-9
                bag=[z for z in [bank[0]]*f+bank[1:] if z!=b]
                assert bag[next(tickets)]==x
        assert all(x!=y for x,y in zip(wire,wire[1:]))
    assert next(tickets,None) is None

def features(counts):
    rates=[a/(n-1) for a,n in zip(counts,L)]
    return [sum(counts),sum((x-sum(rates)/9)**2 for x in rates)/9]

def eye():
    with open('data/derived/trigrams.csv') as f:
        csvrows=list(csv.DictReader(f))
    messages=corpus.load()
    bodies=[]
    for name,n in zip(corpus.NAMES,L):
        m=messages[name]
        rows=m['rows']
        assert corpus.triangles(rows)==m['trigrams']
        # Alternate route: align bottom in reverse order within each triple.
        vals=[]
        for j,(u,v) in enumerate(zip(rows[::2],rows[1::2])):
            for p in range(0,max(len(u),len(v)),3):
                a,b=u[p:p+3],v[p:p+3]
                for typ,d in [('up',a[:2]+b[:1]),('down',b[1:][::-1]+a[2:])]:
                    if not d: continue
                    assert len(d)==3
                    digits=''.join(map(str,d))
                    x=int(digits,5)
                    assert list(csvrows.pop(0).values())==[name,str(len(vals)),str(j),typ,digits,str(x)]
                    vals.append(x)
        assert vals==m['values'] and len(vals)==n+1 and vals[1]==66
        bodies.append(vals[1:])
    assert not csvrows and len(set(sum(bodies,[])))==83
    counts=[b[1:].count(66) for b in bodies]
    assert counts==[sum(x==66 for x in b)-1 for b in bodies]
    return counts

def sample(src,lang,arm):
    start=time.monotonic()
    hist=Counter()
    tally=Counter()
    free,full=[],[]
    for i in range(50000):
        r=draw(lang+'-'+arm,i)
        rows=src.packet(r)
        key=chart(src.alpha,rows[0][0],r)
        amounts=Counter(''.join(rows))
        possible=all(amounts[c]>=len(v) for c,v in key.items())
        trace=[] if i<512 or possible else None
        out=emit(rows,key,arm,r,trace)
        union=len(set(sum(out,[])))
        hist[union]+=1
        tally['proposals']+=1
        tally['source_complete']+=len(amounts)==len(key)
        tally['multiplicity_ok']+=possible
        assert union<83 or possible
        if trace is not None:
            audit(rows,key,arm,trace,out)
            tally['audits']+=1
        if i<512 or union==83:
            h=rows[0][0]
            obs=[h,len(key[h]),[s.count(h)-1 for s in rows],[b.count(66)-1 for b in out]]
            if arm=='rotate':
                assert obs[3]==[x//obs[1] for x in obs[2]]
            if i<512: free.append(obs)
            if union==83: full.append(obs)
            if len(full)==512: break
    rec=dict(tally=tally,union=hist,accepted=len(full),seconds=time.monotonic()-start,free=free,full=full)
    print(lang,arm,tally,len(full),rec['seconds'],flush=True)
    (OUT/f'{lang}-{arm}.json').write_text(json.dumps(rec,separators=(',',':'))+'\n')
    return rec

def classify(samples,e):
    train=[[features(x[3]) for x in s[:256]] for s in samples[:2]]
    def center(a): return [sum(v)/len(v) for v in zip(*a)]
    mu=list(map(center,train))
    sd=[math.sqrt(sum((x-sum(v)/len(v))**2 for x in v)/len(v)) for v in zip(*sum(train,[]))]
    def distances(a):
        return [math.sqrt(sum(((x-y)/s)**2 for x,y,s in zip(a,b,sd) if s)) for b in mu]
    ds=[[distances(features(x[3])) for x in s[256:]] for s in samples]
    votes=[sum(a<=b for a,b in d) for d in ds]
    radii=[[sorted(x[i] for x in ds[i])[math.ceil(p*256)-1] for p in (.95,.99)] for i in range(2)]
    ed=distances(features(e))
    w=int(ed[1]<ed[0])
    return dict(means=mu,sd=sd,rotate_votes=votes,radii=radii,eye=ed,
                passes=votes[0]>=231 and votes[1]<=25 and ed[w]<=radii[w][0] and ed[1-w]>radii[1-w][1])

if __name__=='__main__':
    report={}
    for lang in ('EN','FI'):
        src=Source(lang)
        streams=[sample(src,lang,a) for a in ARMS]
        report[lang]=dict(pin=src.pin,lengths=list(map(len,src.runs)),alphabet=src.alpha)
        for tag in ('free','full'):
            group=[s[tag] for s in streams]
            if all(len(x)==512 for x in group):
                report[lang][tag]=classify(group,eye())
    report.update(counts=eye(),features=features(eye()))
    (OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
