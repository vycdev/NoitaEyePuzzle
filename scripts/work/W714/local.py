from verify import build
from inputs import ROOT,TMP,books,panels,packets,cells,save,sha,wires
from search import Budget,Index,Position,pattern
import re
import time
import unicodedata
import subprocess
from collections import Counter


def bounds(lang,src):
    name = 'english_pg5186' if lang=='EN' else 'finnish_pg7000'
    raw = (ROOT/f'data/reference_texts/kalevala_{name}.txt').read_text()
    begin,end = ('\nPROEM\n','\nTHE END\n') if lang=='EN' else (
        '\n  Mieleni minun tekevi,','\n*** END OF THE PROJECT GUTENBERG')
    i = raw.index(begin)
    j = raw.index(end,i)
    abc = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='FI' else '')+' '
    def norm(text):
        return re.sub('[^'+abc[:-1]+']+',' ',unicodedata.normalize('NFC',text).upper()).strip()
    start = len(norm(raw[:i]))+1
    stop = len(norm(raw[:j]))
    assert bytes(map(abc.index,norm(raw[i:j])))==src[start:stop]
    return start,stop


def prepare():
    rows,_ = panels()
    with (TMP/'plus.in').open('wb') as f:
        for rep,order in packets():
            for i,c in enumerate(cells()):
                # Undo c3 framing before filtering the extra pins.
                if i%2==0:
                    base = c.deck
                pin = {5,66,rows[0][3],rows[1][3]}
                free = [k for k in order if base[k] not in pin]
                b = bytearray(base)
                for k,v in zip(sorted(free),free):
                    b[k] = base[v]
                assert all(base.index(v)==b.index(v) for v in pin) and b[74:]==base[74:]
                if i%2:
                    m = b.index(5)
                    b[m],b[0] = b[0],b[m]
                assert all(b.index(row[3])==c.deck.index(row[3]) for row in rows) if i%2 else True
                f.write(b+b''.join(c.q))
    with (TMP/'bounds.txt').open('w') as f:
        for lang,src,_,_ in books():
            print(*bounds(lang,src),file=f)


def observed():
    rows,_ = panels()
    cells0 = list(cells())
    local = {}
    for lang,src,starts,_ in books():
        low,high = bounds(lang,src)
        idx = Index(src,starts)
        for c in cells0:
            machine = Position(c,Budget())
            for panel,(n,w) in enumerate(zip((24,20),wires(rows,c))):
                hits,stats = machine.local(idx,w,n)
                offsets = {i for i,_,_ in hits}
                texts = [src[i:i+n] for i in offsets]
                last = stats['last']
                while hits and last<64:
                    hits = [(i,a,b) for i,k,p in hits
                            for a,b in machine.extend(w,src,i,last,last+1,p,k)]
                    if hits:
                        last += 1
                local[f'{c.name}-{lang}-{panel}'] = dict(last=last,starts=len(offsets),
                       hits=stats['hits'],inside=sum(low<=i and i+n<=high for i in offsets),
                       patterns=len(set(map(pattern,texts))), widths=dict(Counter(len(set(t)) for t in texts)))
    return local


def compare(exe,mode,local):
    start = time.perf_counter()
    res = subprocess.check_output([exe,str(mode)],cwd=TMP,text=True)
    names = list(cells())
    packets = []
    for line in res.splitlines():
        kind,*fields = line.split()
        if kind=='L':
            c,l,panel,last,starts,hits,inside,patterns,*widths = map(int,fields)
            key = names[c].name+'-'+('EN','FI')[l]+f'-{panel}'
            assert local[key]==dict(last=last,starts=starts,hits=hits,inside=inside,patterns=patterns,
                                    widths={i:v for i,v in enumerate(widths) if v})
        else:
            assert kind=='P'
            packets.append(list(map(int,fields)))
    assert len(packets)==200 and not any(p[6] for p in packets)
    obj = dict(fields='rep max_length offsets inside visits peak caps both_cells',packets=packets,
               seconds=time.perf_counter()-start)
    for k,index in [('max_length',1),('offsets',2)]:
        obj[k] = dict(eye=packets[0][index],hist=Counter(p[index] for p in packets[1:]),
                      inclusive=sum(p[index]>=packets[0][index] for p in packets)/200)
    print(mode,packets[0],obj['seconds'],obj['max_length'],obj['offsets']['inclusive'],flush=True)
    return obj


if __name__=='__main__':
    exe = build('local')
    start = time.perf_counter()
    prepare()
    local = observed()
    save('local',dict(local=local,head=compare(exe,0,local),plus=compare(exe,1,local),
                       bounds=(TMP/'bounds.txt').read_text().splitlines(),
                       plus_sha=sha((TMP/'plus.in').read_bytes()),seconds=time.perf_counter()-start))
