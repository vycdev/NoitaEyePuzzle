"""Follow-up H. Bound all ways of retaining or merging printed dash breaks."""
from array import array
import itertools
import json
import math
import re
import time
import unicodedata
import population as c
from population import p,r


def masks(v):
    lines = p.SOURCE.read_text(encoding='utf-8-sig').splitlines()
    s = unicodedata.normalize('NFC','\n'.join(lines[len(lines)//10:9*len(lines)//10]))
    matches = list(re.finditer(r'[^\W\d_]+',s.upper().translate(p.j.base.FOLD)))
    assert [m.group() for m in matches]==v.words
    text = s.upper().translate(p.j.base.FOLD)
    optional = {z for z,m,n in zip(v.ends,matches,matches[1:])
                if re.search(r'[-\xad\u2010-\u2015\u2212]',text[m.end():n.start()])}
    return optional,v.boundaries-{len(v.text)}-optional


def calculate(v,tables,optional,mandatory):
    a,b = [t['FI'] for t in tables[1:]]
    excess = []
    tags = []
    for i,q in enumerate(p.j.base.quads(p.j.base.ranks(v.text))):
        z = range(i+1,i+4)
        tag = 2 if not mandatory.isdisjoint(z) else int(not optional.isdisjoint(z))
        tags.append(tag)
        x = p.j.running.term(q,29,a)-p.j.running.term(q,29,b)-p.CUT
        excess.append(round(x*c.SCALE) if tag else 0)
    return tags,excess


def independent(v,optional,mandatory,tags,vals):
    # Scan nonalphabetic characters, mark all affected term starts by offsets.
    s,ids = r.load()
    assert v.text==s
    dashes = {45,173,8208,8209,8210,8211,8212,8213,8722}
    with p.SOURCE.open(encoding='utf-8-sig') as f:
        lines = list(f)
    pos = 0
    soft = set()
    for line in lines[len(lines)//10:9*len(lines)//10]:
        for ch in unicodedata.normalize('NFC',line).upper():
            if ch.isalpha():
                pos += 1
            elif ord(ch) in dashes:
                soft.add(pos)
    breaks = {k for k in range(1,len(ids)) if ids[k]!=ids[k-1]}
    assert pos==len(s) and soft&breaks==optional and breaks-soft==mandatory
    z = [0]*(pos-3)
    for k in breaks:
        for i in range(max(k-3,0),min(k,pos-3)):
            z[i] = max(z[i],1 if k in soft else 2)
    assert tags==z
    models = r.subtract(r.ref.parse('FI'),'FI',29)
    delta = 0
    for i,tag in enumerate(z):
        if tag:
            q = s[i:i+4]
            a,b = [d.get(q,e.get(q[:3],-math.log(29))) for d,e in models]
            delta = max(delta,abs((a-b-r.FIX['cutoffs'][2])*c.SCALE-vals[i]))
    assert delta<1
    return delta


def oracle(st,n,optional,mandatory,vals):
    # Last two bits record which previous gaps were retained. Choose the next
    # bit and add the ending tetragram only if at least one of the three is set.
    state = {0:0}
    for k in range(st+1,st+n):
        nxt = {}
        for h,x in state.items():
            for bit in ((0,1) if k in optional else (int(k in mandatory),)):
                y = 2*h+bit
                score = x+(vals[k-3] if k>=st+3 and y else 0)
                nxt[y%4] = max(nxt.get(y%4,-math.inf),score)
        state = nxt
    return max(state.values())


def run():
    v = p.source()
    optional,mandatory = masks(v)
    tags,vals = calculate(v,p.train()[1],optional,mandatory)
    err = independent(v,optional,mandatory,tags,vals)
    merged = [x if t==2 else 0 for t,x in zip(tags,vals)]
    high = [max(u,w) for u,w in zip(merged,vals)]
    hits = [0]*4
    optional_count = 0
    for starts,n,*_ in json.loads((p.OUT/'packets.json').read_text()):
        totals = [0]*4
        for st,m in zip(starts,p.L):
            a,b,z = [sum(col[st:st+m-3]) for col in (vals,merged,high)]
            y = oracle(st,m,optional,mandatory,vals)
            optional_count += not optional.isdisjoint(range(st+1,st+m))
            assert max(a,b)<=y<=z
            totals = [u+w for u,w in zip(totals,[a,b,y,z])]
        assert min(map(abs,totals))>c.PAD
        hits = [u+(x>=0) for u,x in zip(hits,totals)]
    assert hits[0]==17
    cells = []
    for terms in (merged,high):
        prefix = list(itertools.accumulate(terms,initial=0))
        values = [array('q',(b-a for a,b in zip(prefix,prefix[n-3:]))) for n in p.L]
        cells.append(c.bracket(values))
    return dict(optional=len(optional),mandatory=len(mandatory),affected=tags.count(1),
                packets=hits,panels_with_optional=optional_count,delta_units=err,cells=cells)


if __name__=='__main__':
    t = time.monotonic()
    report = run()
    report['seconds'] = time.monotonic()-t
    print(report)
    p.save('hyphen',report)
