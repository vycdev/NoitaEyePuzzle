from main import plant,permute,direct,score,scanner
from common import *
from time import perf_counter

def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def independent(lang):
    data=[]
    title=False
    for s in BOOKS[lang].read_text(encoding='utf-8-sig').splitlines():
        if s=='EPILOGUE' or s.startswith('*** END OF THE PROJECT GUTENBERG'):break
        if lang=='EN' and s.startswith('RUNE ') and s.rstrip().endswith('.') and len(data)<50:
            title=True
            data.append([])
        elif lang=='FI' and 2<=len(s)-len(s.lstrip())<=4 and s.strip().endswith(' runo') and len(s.split())==2 and s.split()[0].istitle():
            data.append([])
        elif title:title=False
        elif data:data[-1].extend(re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',s).upper()))
    assert data==verse(lang)
    return data

def short_test(packet):
    rand=rng('short',0)
    runs=[]
    for i in range(32):
        r=[rand.choice(['AA','AB','BA','CDE','CED','EFFD','DFEF','GHJI','KLMNO','A','B']) for _ in range(45)]
        runs.append(r)
    b=Book(runs)
    totals,sizes,keys,windows=b.windows()
    possible=[[] for _ in range(9)]
    off=0
    for run in runs:
        for i in range(len(run)):
            for j in range(i+1,len(run)+1):
                w=len(''.join(run[i:j]))
                if w in W:possible[W.index(w)].append((off+i,off+j))
        off+=len(run)
    assert totals==list(map(len,possible))
    checks=0
    for p,w in enumerate(W):
        for a in range(2):
            z=packet[p]
            scan,_=scanner([z])
            ref=[]
            for i,j in possible[p]:
                words=b.words[i:j]
                tags=[''.join(sorted(x)) if a else x for x in words]
                if len({x for x in tags if tags.count(x)>1})>=3 and w-sum(map(len,set(tags)))>=12:
                    ref.append((i,j))
            assert ref==[(i,j) for i,j,_ in windows[9*a+p]]
            count=[0]
            scan(sizes,keys[a],windows[9*a+p],count)
            assert count==[sum(direct(z,b.words[i:j],a) for i,j in possible[p])]
            checks+=len(possible[p])
    return checks

def run():
    start=perf_counter()
    head,eye,_=eyes()
    books=[independent(l) for l in BOOKS]
    tiny=short_test(eye)
    print('short',tiny,flush=True)
    bs=[Book(r) for r in books]
    ws=[b.windows()[-1] for b in bs]
    packets=[eye]
    for i,coords in enumerate(read('plants')):
        pos,neg,meta=plant(bs[i%2],ws[i%2],head,i)
        assert meta==coords
        packets.extend([pos,neg])
    del bs,ws
    lib=c.CDLL(str(TMP/'replay.dylib'))
    lib.init.restype=lib.check.restype=None
    def load(pk):
        lib.init(ints(W),len(pk),b''.join(z for panel in zip(*pk) for z in panel))
    def compare(runs,n):
        end=list(accumulate(map(len,runs)))
        words=[w for run in runs for w in run]
        count=ints([0]*(n*18))
        summary=ints([0]*36)
        def label(vals):
            d=dict(zip(sorted(set(vals)),range(len(vals))))
            return ints([d[x] for x in vals])
        lib.check(len(end),ints(end),ints(list(map(len,words))),label(words),
                  label([tuple(sorted(w)) for w in words]),count,summary)
        assert summary[:9]==summary[9:18]
        return [summary[:9],summary[18:]],[count[i:i+9] for i in range(0,n*18,9)]
    obs=read('observed')
    for lang in range(2):
        for p,w in enumerate(W):
            for a in range(2):
                count=sum(direct(eye[p],bwords[lo:hi],a) for bwords in [sum(books[lang],[])] for lo,hi,_ in Book(books[lang]).windows()[-1][9*a+p])
                assert count==obs[0][2*lang+a][p]
    print('direct E',perf_counter()-start,flush=True)
    allz=packets.copy()
    for r in range(199):
        rand=rng('N',r)
        allz.extend(permute(z,head,rand) for z in packets)
    load(allz)
    table=read('N')
    for h,runs in enumerate(books):
        av,hits=compare(runs,len(allz))
        assert av==read('summary')['source'][h]
        for j,row in enumerate(hits):
            q,a=divmod(j,2)
            assert (row==obs[q][2*h+a] if q<49 else score(row)==table[q-49][2*h+a])
    print('N',perf_counter()-start,flush=True)
    load(packets)
    table=read('words')
    avail=read('availability')
    for r in range(199):
        rand=rng('words',r)
        for h,runs in enumerate(books):
            shuffled=[run[:] for run in runs]
            for run in shuffled:rand.shuffle(run)
            av,hits=compare(shuffled,len(packets))
            assert av==avail[r][h]
            for j,row in enumerate(hits):
                q,a=divmod(j,2)
                assert score(row)==table[49*r+q][2*h+a]
        if r%40==0:print('words',r,perf_counter()-start,flush=True)
    save('replay.json',dict(short=tiny,null_cells=2*199*49*4,seconds=perf_counter()-start))

if __name__=='__main__':run()
