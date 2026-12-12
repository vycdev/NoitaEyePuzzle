"""Run after compiling windows.cpp as specified in WORK_W523."""
from pathlib import Path
import subprocess
from first import costs, certificate
from trial import ABC, OUT, inputs, time, json, direct, inverse, legal, MENU, OPS
from capacity import ARMS

def book(name,a,b):
    s = Path('data/reference_texts/kalevala_'+name+'.txt').read_text().splitlines()
    s = ' '.join(' '.join(s[a-1:b]).upper().split()).replace('’',"'").replace('“','"').replace('”','"')
    return list(map(ABC.index,s))

def pattern(row):
    last = {}
    out = []
    for i,x in enumerate(row):
        out.append(last.get(x,0))
        last[x] = i+1
    return out

def adjacent(src,a):
    # For each possible aligned phase carry a rolling count of forbidden bigrams.
    word,b,m = a
    masks = []
    for t in range(4):
        pos = bytes([0]*83 if m else range(83))
        for op in (word if b else word[t]):
            pos = pos.translate(OPS[op])
        masks.append(pos)
    total = 0
    for phase in range(4):
        prefix = [0]
        for j in range(1,len(src)):
            prefix.append(prefix[-1]+(src[j]==masks[(j-phase)%4][src[j-1]]))
        total += sum(prefix[i+117]==prefix[i] for i in range(phase,len(src)-117,4))
    return total

def run():
    start = time.perf_counter()
    _,_,payload = inputs()
    w4 = payload[7]
    assert len(set(w4))==68 and len(w4)==118 and legal(w4)
    books = [book('english_pg5186',1242,1511),book('finnish_pg7000',98,443)]
    pal = tuple(sorted(set(range(30)).union(*books)))
    cases = [' '.join(map(str,pattern(w4)))]
    for a in ARMS:
        w,b,m = a
        toy = [i%68 for i in range(118)]
        for src in books+[inverse(toy,a)]+([inverse(w4,a)] if a in MENU else []):
            cases.append(' '.join(map(str,[w or '-',int(b),int(m),len(src),*src])))
    rows = iter(subprocess.check_output(['generated/work_W523/windows'],
                                      input=('\n'.join(cases)+'\n').encode()).decode().splitlines())
    out = []
    for a in ARMS:
        windows = []
        for src in books:
            stats = list(map(int,next(rows).split()))
            assert stats[0]==adjacent(src,a)
            i = stats[5]
            p = src[i:i+118]
            assert len(set(inverse(p,a,True)))==stats[4]
            assert stats[3]==0 or stats[4]>=68
            if stats[3]:
                assert sum(pattern(inverse(src[j:j+118],a,True))==pattern(w4)
                           for j in range(len(src)-117))==stats[3]
            windows.append(stats)
        assert list(map(int,next(rows).split()))==[1,1,1,0,68,0,68]
        if a in MENU: assert list(map(int,next(rows).split()))==[1,1,1,1,68,0,68]
        limits = []
        for chars in (pal,tuple(range(68))):
            synth = [direct(src[:135],a,True) for src in books]
            f,mat = costs(synth,a,83,chars)
            assert f+certificate(mat)==0
            f,mat = costs(payload,a,83,chars)
            limits.append(f+certificate(mat))
        out.append(dict(arm=a,windows=windows,bounds=limits))
        if a in MENU: print(a,windows,limits,flush=True)
    assert next(rows,None) is None
    data = dict(palette=''.join(ABC[x] for x in pal),lengths=list(map(len,books)),
                seconds=time.perf_counter()-start,rows=out)
    (OUT/'windows.json').write_text(json.dumps(data,ensure_ascii=False)+'\n')
    print(data['palette'],data['lengths'],data['seconds'])
    for j in (0,1):
        print([max(r['windows'][j][i] for r in out) for i in range(7)])
        print([sum(r['windows'][j][i] for r in out) for i in range(4)])
        print(sum(r['bounds'][j]>0 for r in out))

if __name__=='__main__': run()
