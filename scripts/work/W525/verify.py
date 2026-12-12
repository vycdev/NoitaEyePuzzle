"""Independent seed replay through masks, all primary N draws and held calls."""
import sys,math,time,random,hashlib,json,re,statistics,itertools
from collections import Counter,defaultdict
from pathlib import Path
sys.path.extend(['scripts/work/W501','scripts/work/W459','scripts'])
from audit import separate,reconstruct,marked
from plants import NAMES,L
OUT=Path('results/work/W525')
TMP=Path('generated/work_W525')

def random_stream(label,i):
    v=('W525|%s|%d'%(label,i)).encode('ascii')
    return random.Random(int(hashlib.sha256(v).hexdigest(),16))

def geometry():
    atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    assert len(atlas['rows'])==18
    masks=[]
    for name,n in zip(NAMES,L):
        z=[False]*24+[True]*(n-24)
        for t in atlas['rows']:
            for p,(i,j) in zip(t['bodies'],t['coordinates']):
                if p==name:z[i:j]=[False]*(j-i)
        masks.append(z)
    runs=[[(m.start(),m.end()) for m in re.finditer('1+',''.join(str(int(x)) for x in z))] for z in masks]
    assert [sum(max(h-l-j,0) for row in runs for l,h in row) for j in range(3)]==[448,429,411]
    return [[i for i,y in enumerate(z) if y] for z in masks],runs

def six(items):
    c=Counter(items)
    return sorted(c,key=lambda x:(-c[x],x))[:6]

class Check:
    def __init__(self,lang):
        dev,test=separate(lang)
        self.alphabet=sorted(set(''.join(dev+test)))
        top=six(dev)
        pair=six(w[i] for w in dev for i in marked(w,lang))
        self.pool=len(test)-135
        self.windows={}
        for arm in 'WDR':
            parts=[reconstruct(w,arm,lang,top,pair) for w in test]
            t=''.join(parts)
            starts=itertools.accumulate([0]+list(map(len,parts[:-136])))
            self.windows[arm]=[t[i:i+136] for i in starts]
            assert len(self.windows[arm])==self.pool
        self.options=[]
        self.suffix=[None]*9+[{0:1}]
        for i in range(8,-1,-1):
            table=defaultdict(list)
            for m,row in enumerate(self.windows['D']):
                table[len(re.findall('[0-5]',row[:L[i]]))].append(m)
            self.options.insert(0,table)
            w=Counter()
            for a,x in self.suffix[i+1].items():
                for z,choices in table.items():w[a+z]+=x*len(choices)
            self.suffix[i]=w
            assert sum(w.values())==self.pool**(9-i)
    def cases(self,r):
        while True:
            starts=[r.randrange(self.pool) for _ in NAMES]
            words=[self.windows['W'][i][:n] for n,i in zip(L,starts)]
            total=len(re.findall(r'\d',''.join(words)))
            if total in self.suffix[0]:break
        doubles=[]
        for i,n in enumerate(L):
            p=r.randrange(self.suffix[i][total])
            for k,options in self.options[i].items():
                p-=len(options)*self.suffix[i+1].get(total-k,0)
                if p<0:
                    total-=k
                    doubles.append(self.windows['D'][r.choice(options)][:n])
                    break
        assert not total
        control=[]
        for w,i in zip(words,starts):
            row=list(self.windows['R'][i][:len(w)])
            codes=re.findall(r'\d',w)
            for a,b in zip(r.sample(range(len(w)),len(codes)),codes):row[a]=b
            control.append(''.join(row))
        order=r.sample(self.alphabet,len(self.alphabet))
        chart=r.sample(range(83),83)
        out=[]
        for corpus in (words,doubles,control):
            rings={c:itertools.cycle([y for j,y in enumerate(chart[7:]) if order[j%len(order)]==c])
                     for c in order}
            packet=[]
            for text in corpus:
                z=[]
                for c in text:
                    value=chart[int(c)] if c.isdigit() else next(rings[c])
                    if z and value==z[-1]:
                        assert c.isdigit()
                        value=chart[6]
                    z.append(value)
                packet.append(z)
            out.append(packet)
        rotate=next(x for x in range(83) if all((v[0]+x)%83!=66 for p in out for v in p))
        return {(y+rotate)%83 for y in chart[:7]},[[[(x+rotate)%83 for x in row] for row in p] for p in out]

def stats(p,runs):
    seen=set()
    twice=set()
    reciprocal=set()
    back=set()
    multi=set()
    for row,mask in zip(p,runs):
        local=set()
        for a,b in mask:
            for i in range(a+1,b):
                u,v=row[i-1:i+1]
                assert u!=v
                edge=u*83+v
                if edge in local or edge in seen:twice.add(edge)
                if edge in seen:multi.add(edge)
                if i+1<b and row[i+1]==u:back.add(edge)
                local.add(edge)
        seen|=local
    return [len(twice),sum(x%83*83+x//83 in seen for x in seen)//2,len(back),len(multi)]

def replay(p,free,r):
    packet=[]
    tries=0
    for v,idx in zip(p,free):
        buf=[v[i] for i in idx]
        while True:
            tries+=1
            r.shuffle(buf)
            z=v.copy()
            for i,y in zip(idx,buf):z[i]=y
            if all(z[i]!=z[i+1] for i in range(len(z)-1)):break
        packet.append(z)
    return packet,tries

def main():
    start=time.perf_counter()
    d=json.loads((OUT/'primary.json').read_text())
    free,runs=geometry()
    res={}
    with (TMP/'primary.bin').open('rb') as f:
        for lang in ('EN','FI'):
            book=Check(lang)
            vals=[[],[],[]]
            count=0
            for i in range(96):
                key,p=book.cases(random_stream(lang,i))
                assert f.read(83)==bytes(int(x in key) for x in range(83))
                for j,arm in enumerate('WDR'):
                    x=p[j]
                    assert f.read(1027)==bytes(sum(x,[]))
                    r=random_stream(lang+arm,i)
                    a=d[lang]['data'][i][j]
                    assert stats(x,runs)==a['raw']
                    dist=[]
                    for _ in range(99):
                        y,t=replay(x,free,r)
                        count+=t
                        dist.append(stats(y,runs))
                    z=[]
                    for k,col in enumerate(zip(*dist)):
                        assert sum(col)==a['s'][k] and sum(y*y for y in col)==a['ss'][k]
                        z.append((a['raw'][k]-statistics.mean(col))/statistics.pstdev(col))
                    assert max(abs(u-v) for u,v in zip(z,a['z']))<1e-12
                    vals[j].append(z)
            centers=[list(map(statistics.mean,zip(*col[:64]))) for col in vals]
            decisions=[[math.dist(z,centers[0])<min(math.dist(z,v) for v in centers[1:]) for z in col[64:]] for col in vals]
            assert decisions==[[a[j][1] for a in d[lang]['calls']] for j in range(3)]
            res[lang]=dict(attempts=count,calls=list(map(sum,decisions)))
            print(lang,res[lang],flush=True)
        assert not f.read()
    res['seconds']=time.perf_counter()-start
    (OUT/'verify.json').write_text(json.dumps(res)+'\n')

if __name__=='__main__':main()
