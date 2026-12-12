"""Independent raw-line segmentation, offset walk and count-based score replay."""
from collections import Counter, defaultdict
import hashlib
import json
import math
import random
import re
import statistics
import unicodedata
from design import G,R,save,pin,rng,corpus


def rebuild(lang):
    groups = []
    skip = False
    for line in corpus.book_bytes(lang).decode('utf-8-sig').splitlines():
        if line.startswith('*** END OF THE PROJECT GUTENBERG') or line=='EPILOGUE':
            break
        w = line.split()
        if (lang=='EN' and len(w)==2 and w[0]=='RUNE' and w[1].endswith('.')
                or lang=='FI' and len(w)==2 and w[1]=='runo' and w[0].isalpha()):
            groups.append([])
            skip = lang=='EN'
        elif skip:
            skip = False
        elif groups:
            groups[-1].extend(re.findall('[a-z]+' if lang=='EN' else '[a-zäöå]+',
                                         unicodedata.normalize('NFC',line).lower()))
    assert len(groups)==50
    return [' '.join(g) for g in groups]


def starts(rows,n,r):
    return r.sample([(i,m.start()) for i,row in enumerate(rows)
                     for m in re.finditer(r'(?<!\S)\S',row)
                     if len(row)-m.start()>=1027],n)


class Replay:
    def __init__(self,rows,size):
        self.ct = defaultdict(Counter)
        self.size = size
        for row in rows:
            for j in range(4,len(row)):
                self.ct[row[j-4:j]][row[j]]+=1
        self.log = {}

    def score(self,s):
        assert len(s)==1027 and s[0]!=' ' and '  ' not in s
        counts = Counter(s[j-4:j+1] for j in range(4,len(s)))
        for g in counts:
            if g not in self.log:
                c = self.ct.get(g[:4],{})
                self.log[g] = math.log(c.get(g[-1],0)+.1)-math.log(sum(c.values())+.1*self.size)
        return math.fsum(n*self.log[g] for g,n in counts.items())/sum(counts.values())


def rebuild_chain(rows,order):
    words = []
    edges = defaultdict(list)
    for row in rows:
        a = row.split()
        for j in range(len(a)):
            words.append((a,j))
        for j in range(len(a)-order+1):
            edges[' '.join(a[j:j+order-1])].append(a[j+order-1])
    def sample(r):
        out = ''
        jumps = -1
        while len(out)<1028:
            a,j = words[r.randrange(len(words))]
            jumps += 1
            prev = a[j:j+order-1]
            out += ' '.join(prev)+' '
            if len(prev)<order-1:
                continue
            while len(out)<1028:
                pool = edges.get(' '.join(prev))
                if not pool:
                    break
                x = pool[r.randrange(len(pool))]
                prev = prev[1:]+[x]
                out += x+' '
        return out[:1027],jumps
    return sample


def pct(values,p):
    x = sorted(values)
    i = p*(len(x)-1)
    j = int(i)
    return x[j]+(i-j)*(x[min(j+1,len(x)-1)]-x[j])


def intervals(rows,r,n=10000):
    # Resample indices once, then apply identical weights to all fields.
    size = len(rows)
    draws = [[r.randrange(size) for _ in rows] for _ in range(n)]
    report = {}
    for key in rows[0]:
        col = [row[key] for row in rows]
        point = sum(col)/size
        if min(col)==max(col):
            report[key] = [point]*3
        else:
            samples = [sum(map(col.__getitem__,ix))/size for ix in draws]
            report[key] = [point,pct(samples,.025),pct(samples,.975)]
    return report


def main():
    fixed = json.loads((R/'freeze.json').read_text())
    path = G/'blind.jsonl'
    assert pin(path)==json.loads((R/'seal.json').read_text())
    preds = {}
    for line in path.read_text().splitlines():
        t,s,w = json.loads(line)
        preds[t] = s,w
    assert len(preds)==512
    summary = {}
    receipt = {}
    for lang,size in [('EN',27),('FI',30)]:
        rows = rebuild(lang)
        assert list(map(len,rows))==fixed[lang]['cells']
        model = Replay(rows[:20],size)
        cal = starts(rows[20:30],100,rng('primary',lang,'cal'))
        assert [list(a) for a in cal]==fixed[lang]['starts']
        cs = sorted(model.score(rows[i+20][j:j+1027]) for i,j in cal)
        floor = pct(cs,.1)
        err = max(abs(a-b) for a,b in zip(cs,fixed[lang]['scores']))
        assert abs(floor-fixed[lang]['floor'])<1e-12 and err<1e-12
        test = rows[30:]
        text = '\n'.join(test)
        for k in (2,3):
            cell = lang+str(k)
            gen = rebuild_chain(test,k)
            roots = starts(test,32,rng('primary',cell,'roots'))
            audits, results = [],[]
            for b,(i,j) in enumerate(roots):
                p = test[i][j:j+1027]
                r = rng('primary',cell,b,'chain')
                fake,jumps = zip(*(gen(r) for _ in range(100)))
                slot = rng('primary',cell,b,'slot').randrange(10)
                ps = model.score(p)
                ds = [model.score(x) for x in fake]
                audit = dict(rune=i+31,start=j,slot=slot,plant=ps,negative=ds,
                             copies=sum(x in text for x in fake),jumps=sum(jumps),
                             unique=len(set(fake)),choices={})
                metrics = dict(passP=int(ps>floor))
                for m in (10,100):
                    choices = []
                    for mixed in (False,True):
                        ix = list(range(m))
                        s = rng('primary',cell,b,m,mixed,'shuffle')
                        s.shuffle(ix)
                        key = '%032x'%s.getrandbits(128)
                        scores,winner = preds.pop(key)
                        replay = [ps if mixed and z==slot else ds[z] for z in ix]
                        assert len(scores)==m
                        err = max(err,max(abs(a-b) for a,b in zip(scores,replay)))
                        assert err<1e-12
                        peak = max(replay)
                        ties = [h for h,z in enumerate(replay) if abs(z-peak)<1e-12]
                        decision = random.Random(key).choice(ties) if peak>floor else None
                        assert decision==winner and abs(peak-floor)>1e-12
                        choices.append(ix[decision] if decision is not None else -1)
                    null,call = choices
                    audit['choices'][m] = choices
                    single = sum(x>floor for x in ds[:m])/m
                    rank = 1+sum(x>ps for h,x in enumerate(ds[:m]) if h!=slot)
                    vals = dict(single=single,null=int(null!=-1),lift=int(null!=-1)-single,
                                correct=int(call==slot),wrong=int(call not in (-1,slot)),
                                abstain=int(call==-1),rank=rank,rank1=int(rank==1))
                    metrics.update({str(m)+'_'+k:v for k,v in vals.items()})
                results.append(metrics)
                audits.append(audit)
            summary[cell] = dict(metrics=intervals(results,rng('primary',cell,'bootstrap')),
                                 copies=sum(a['copies'] for a in audits),
                                 uniqueMin=min(a['unique'] for a in audits),
                                 jumps=sum(a['jumps'] for a in audits),maxError=err)
            receipt[cell] = audits
            print(cell,summary[cell],flush=True)
    assert not preds
    save(R/'menus.json',receipt)
    save(R/'primary.json',summary)


if __name__=='__main__':
    main()
