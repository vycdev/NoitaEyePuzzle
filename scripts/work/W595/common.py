from pathlib import Path
import os, sys, subprocess, json, time, array, hashlib
from collections import Counter
ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / 'generated/work_W595'
OUT = ROOT / 'results/work/W595'
sys.path.insert(0,str(ROOT/'scripts/work/W237'))
from replay import csv_bodies, signature, NAMES, LENGTHS

def read_json(p):
    return json.loads(p.read_text())

def save(name,data):
    folder=BULK if name in ('profiles','shapes','subsets','frontier_partial','exists0_price') else OUT
    if os.getenv('W595_CHECK'):
        folder=BULK/'audit'
        folder.mkdir(exist_ok=True)
    (folder/(name+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')

# Adapted from W257/catalog.py
def physical_bodies():
    messages = read_json(ROOT / "data/derived/messages.json")["messages"]
    assert tuple(messages) == NAMES
    output = []
    for name in NAMES:
        entry = messages[name]
        rows = entry["rows"]
        consumed = set()
        trigrams = []
        for r in range(0, len(rows), 2):
            for i in range(0, len(rows[r]), 3):
                triangles = [
                    ((r, i), (r, i + 1), (r + 1, i)),
                    ((r + 1, i + 2), (r + 1, i + 1), (r, i + 2)),
                ]
                for corners in triangles:
                    present = [(y, x) for y, x in corners if x < len(rows[y])]
                    if not present:
                        continue
                    assert len(present) == 3 and not consumed.intersection(present)
                    consumed.update(present)
                    code = 0
                    for y, x in present:
                        assert 0 <= rows[y][x] <= 4
                        code = code * 5 + rows[y][x]
                    trigrams.append(code)
        assert len(consumed) == sum(map(len, rows))
        assert trigrams == entry["values"]
        output.append(tuple(trigrams[1:]))
    result = tuple(output)
    assert tuple(map(len, result)) == LENGTHS
    assert all(body[0] == 66 for body in result)
    return result

def menu(bodies,free,n=83,cap=5,tickets=2):
    rows=[[n,len(bodies),cap,tickets,int(free)]]+[[len(b),*b] for b in bodies]
    raw=subprocess.check_output([BULK/'menu'],input=''.join(' '.join(map(str,row))+'\n' for row in rows).encode())
    codes=array.array('Q',raw)
    assert codes.pop()==0
    return codes

def labels(code):
    while code:
        yield (code&127)-1
        code>>=7

def encode(row):
    x=0
    for a in sorted(row):
        x=x*128+a+1
    return x

def rowmask(code):
    return sum(1<<x for x in labels(code))

def stats(codes):
    return dict(Counter((c.bit_length()+6)//7 for c in codes))

def pads(body,row,free,tickets=2):
    # Construct missing symbols explicitly with first boundary after h positions.
    word=[x for x in body if x in row]
    size=len(row)*tickets
    for h in range(size,0,-1) if free else [size]:
        chunks=[word[:h]]+[word[i:i+size] for i in range(h,len(word),size)]
        blocks=[]
        for i,chunk in enumerate(chunks):
            left=sorted((Counter(row*tickets)-Counter(chunk)).elements())
            if len(left)+len(chunk)!=size:
                break
            before=size-h if i==0 else 0
            block=left[:before]+chunk+left[before:]
            assert sorted(block)==sorted(row*tickets)
            blocks.append(block)
        else:
            assert sum(blocks,[])[size-h:size-h+len(word)]==word
            return [size-h,blocks]
    return None

def verify(bodies,cover,free,n=83,target=27,cap=5,tickets=2):
    assert len(cover)==target and all(1<=len(row)<=cap for row in cover)
    assert sorted(sum(cover,[]))==list(range(n))
    witnesses=[[pads(b,row,free,tickets) for b in bodies] for row in cover]
    assert all(all(w) for w in witnesses)
    return witnesses
