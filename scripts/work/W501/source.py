"""K, A and E readers. Only eyes() reads the derived carriers."""
import csv, hashlib, json, random, re, sys, unicodedata
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
sys.path.extend(['scripts/work/W459','scripts'])
from plants import BOOK, L, NAMES
from screen import FREE

OUT = Path('results/work/W501')
TMP = Path('generated/work_W501')
ARMS = 'WDR'
def seed(arm, i):
    return hashlib.sha256(f'W501|{arm}|{i}'.encode()).digest()

def rng(arm, i):
    return random.Random(int.from_bytes(seed(arm,i),'big'))

def spans(free):
    return [(g[0],g[-1]+1) for g in groups(free)]

def groups(free):
    a = []
    for i in free:
        if a and a[-1]+1 != i:
            yield a
            a = []
        a.append(i)
    if a:
        yield a

MASK = list(map(spans,FREE))

def eyes():
    import corpus
    messages = corpus.load()
    names = [('east' if x[0]=='E' else 'west')+x[1] for x in NAMES]
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.DictReader(f))
    out = []
    for name,n in zip(names,L):
        m = messages[name]
        rows = m['rows']
        assert corpus.triangles(rows)==m['trigrams']
        # Pair consecutive triplets of columns, reading the bottom in reverse.
        coded = []
        for j in range(0,len(rows),2):
            a,b = rows[j:j+2]
            for t in range(0,len(a),3):
                x,y = a[t:t+3], b[t:t+3]
                for typ,d in [('up',x[:2]+y[:1]),('down',y[:0:-1]+x[2:])]:
                    if d:
                        digits = ''.join(map(str,d))
                        assert len(d)==3
                        coded.append([name,str(len(coded)),str(j//2),typ,digits,str(int(digits,5))])
        assert coded==[list(row.values()) for row in csv_rows if row['message']==name]
        assert [int(r[-1]) for r in coded]==m['values']
        assert len(coded)==n+1 and m['values'][1]==66
        out.append(m['values'][1:])
    assert len(csv_rows)==sum(L)+9
    chart = sorted(set(sum(out,[])))
    assert len(chart)==83
    return chart, [[chart.index(c) for c in row] for row in out]

def verse(lang):
    path = Path('data/reference_texts/kalevala_'+BOOK[lang]+'.txt')
    text = unicodedata.normalize('NFC',path.read_text('utf-8-sig'))
    runs = re.split(r'(?m)^(?:RUNE [IVXL]+\.| +\w+ runo) *$',text)[1:]
    assert len(runs)==50
    runs[-1] = runs[-1].split('THE END' if lang=='EN' else '*** END OF')[0]
    if lang=='EN':
        runs = [r.strip().split('\n',1)[1] for r in runs]
    return [re.findall(r'[^\W\d_]+',r.upper()) for r in runs]

def doubles(w,lang):
    vowels = 'AEIOU' + ('YÄÖ' if lang=='FI' else '')
    last = -2
    for j in range(1,len(w)-2):
        if j>last+1 and w[j]==w[j+1] and w[j] not in vowels:
            yield j
            last = j

def top(seq):
    c = Counter(seq)
    return dict(sorted(c.items(),key=lambda z:(-z[1],z[0]))[:6])

def suffix_counts(bins):
    dp = [None]*10
    dp[-1] = {0:1}
    for i in reversed(range(9)):
        dp[i] = Counter()
        for k,starts in bins[i].items():
            for j,v in dp[i+1].items():
                dp[i][k+j] += len(starts)*v
    return dp

def conditioned(r,bins,dp,t):
    starts = []
    for i,row in enumerate(bins):
        u = r.randrange(dp[i][t])
        for k,options in row.items():
            w = len(options)*dp[i+1].get(t-k,0)
            if u<w:
                starts.append(r.choice(options))
                t -= k
                break
            u -= w
    assert len(starts)==9 and t==0
    return starts

class Book:
    def __init__(self,lang):
        self.lang = lang
        runs = verse(lang)
        dev,test = sum(runs[:16],[]),sum(runs[16:],[])
        self.letters = sorted(set(''.join(dev+test)))
        words = top(dev)
        pairs = top(w[j] for w in dev for j in doubles(w,lang))
        self.info = dict(words=words,pairs=pairs,letters=self.letters,sizes=[len(dev),len(test)])
        def contract(w):
            a = list(w)
            for j in reversed(list(doubles(w,lang))):
                if w[j] in pairs:
                    a[j:j+2] = str(list(pairs).index(w[j]))
            return ''.join(a)
        self.streams = {}
        self.starts = len(test)-max(L)+1
        for arm,seq in [('W',[str(list(words).index(w)) if w in words else w for w in test]),
                        ('D',list(map(contract,test))),('R',test)]:
            pos = [0]
            for w in seq:
                pos.append(pos[-1]+len(w))
            self.streams[arm] = (''.join(seq),pos[:self.starts])
        s,p = self.streams['D']
        sums = [0]
        for c in s:
            sums.append(sums[-1]+int(c.isdigit()))
        self.bins = []
        for n in L:
            b = defaultdict(list)
            for j,x in enumerate(p):
                b[sums[x+n]-sums[x]].append(j)
            self.bins.append(b)
        self.dp = suffix_counts(self.bins)
        assert sum(self.dp[0].values())==self.starts**9

    def windows(self,arm,offsets):
        s,p = self.streams[arm]
        return [s[p[i]:p[i]+n] for n,i in zip(L,offsets)]

    def draw(self,r,natural=False):
        for attempt in range(128):
            a = [r.randrange(self.starts) for _ in L]
            w = self.windows('W',a)
            t = sum(c.isdigit() for c in ''.join(w))
            if natural or t in self.dp[0]:
                break
        else:
            raise RuntimeError('unmatched')
        b = a if natural else conditioned(r,self.bins,self.dp,t)
        d = self.windows('D',b)
        rand = []
        for row,raw in zip(w,self.windows('R',a)):
            pool = [c for c in row if c.isdigit()]
            v = list(raw)
            for j,c in zip(r.sample(range(len(v)),len(pool)),pool):
                v[j] = c
            rand.append(''.join(v))
        assert natural or sum(c.isdigit() for c in ''.join(d))==t
        assert all(Counter(filter(str.isdigit,x))==Counter(filter(str.isdigit,y)) for x,y in zip(w,rand))
        info = dict(a=a,b=b,t=t,attempt=attempt+1,prob=self.dp[0].get(t,0)/self.starts**9)
        return info, [w,d,rand]

def encode(book,r,seqs,mode='cycle'):
    letters = r.sample(book.letters,len(book.letters))
    ranks = r.sample(range(83),83)
    pools = {c:ranks[7+i::len(letters)] for i,c in enumerate(letters)}
    assert min(map(len,pools.values()))>=2
    outputs = []
    spare = []
    for seq in seqs:
        cnt = Counter()
        packet = []
        aliases = 0
        for row in seq:
            line = []
            for c in row:
                if c.isdigit():
                    x = ranks[int(c)]
                    if line and x==line[-1]:
                        x = ranks[6]
                        aliases += 1
                else:
                    p = pools[c]
                    if mode=='cycle':
                        x = p[cnt[c]%len(p)]
                    else:
                        x = r.choice([u for u in p if not line or u!=line[-1]])
                    cnt[c] += 1
                line.append(x)
            packet.append(line)
        outputs.append(packet)
        spare.append(aliases)
    for shift in range(83):
        if all((row[0]+shift)%83!=66 for packet in outputs for row in packet):
            break
    outputs = [[[(x+shift)%83 for x in row] for row in packet] for packet in outputs]
    reserved = [(x+shift)%83 for x in ranks[:7]]
    for packet,seq in zip(outputs,seqs):
        assert list(map(len,packet))==L
        for row,s in zip(packet,seq):
            assert all(x!=y for x,y in zip([66]+row,row))
            assert all((x in reserved)==c.isdigit() for c,x in zip(s,row))
    return dict(reserved=reserved,spare=spare,letters=letters,order=[(x+shift)%83 for x in ranks]),outputs

def write_case(f,name,i,packet,reps=999,mask=MASK):
    print(name,i,reps,*seed(name,i),file=f)
    for row,runs in zip(packet,mask):
        print(len(row),*row,len(runs),*(x for run in runs for x in run),file=f)

def generate():
    data = {}
    with (TMP/'plants.in').open('w') as f:
        for lang in BOOK:
            book = Book(lang)
            cases = []
            for i in range(24):
                r = rng(lang,i)
                info,seqs = book.draw(r)
                key,packets = encode(book,r,seqs)
                cases.append(dict(**info,**key))
                for arm,packet in zip(ARMS,packets):
                    write_case(f,lang+arm,i,packet)
            data[lang] = dict(**book.info,cases=cases)
    (OUT/'cases.json').write_text(json.dumps(data,ensure_ascii=False)+'\n')

if __name__=='__main__':
    if sys.argv[1]=='plants':
        generate()
    elif sys.argv[1]=='eyes':
        chart,packet = eyes()
        print(chart)
        with (TMP/'eye.in').open('w') as f:
            write_case(f,'E',0,packet)
