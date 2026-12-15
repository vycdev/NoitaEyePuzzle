"""W795 inputs, two book, deal and rank calculations, in-memory decision checks."""
import ast
import json
import os
import random
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GEN = ROOT/'generated/work_W795'
OUT = ROOT/'results/work/W795'
os.environ['W709_WORK'] = str(GEN)
os.environ['W721_ROOT'] = str(ROOT)
sys.path.insert(0,str(HERE.parent/'W775'))
import common as C
from common import W, L
import controls as old
assert Path(old.__file__).resolve()==HERE.parent/'W775/controls.py'
sys.path.insert(0,str(HERE.parent/'W721'))
import w721lib as M

def rng(name):
    return random.Random('795/'+name)

def save(file, data):
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n'
    assert len(raw.encode())<2**20
    (OUT/file).write_text(raw)

def form(word):
    names=list(dict.fromkeys(word))
    return tuple(names.index(c) for c in word)

@lru_cache(None)
def books():
    published=json.loads(W.dpath('W672_homophones.json').read_text())['books']
    for label,v in published.items():
        assert W.allocation(*ast.literal_eval(label))==v
    menu={}
    for lang in (0,1):
        alpha=W.ALPHA[lang]
        for chart in W.CHARTS:
            base=W.allocation(lang,82,chart)
            cnt=Counter(base)
            for i,key in enumerate(('',)+W.KEYWORDS):
                order=''.join(dict.fromkeys(x for x in key+alpha if x in alpha))
                if i==0:
                    word=base
                elif chart=='group':
                    word=''.join(c*cnt[c] for c in order)
                else:
                    word=''.join(c for j in range(max(cnt.values())) for c in order if cnt[c]>j)
                assert Counter(word)==cnt
                # Alternate derivation via a stable sort of labelled original entries.
                if i:
                    weight={x:(key+alpha).index(x) for x in alpha}
                    entries=[(x,base[:b].count(x)) for b,x in enumerate(base)]
                    assert word==''.join(x for x,h in sorted(entries,key=lambda r:
                        (weight[r[0]],r[1]) if chart=='group' else (r[1],weight[r[0]])))
                menu[W.LANGS[lang]+'/'+chart+'/'+str(i)]=word
    assert len(menu)==54
    return menu

@lru_cache(None)
def inputs():
    log=json.loads(W.dpath('W671_deck.json').read_text())
    s=W.S0
    d=list(range(83))
    for j in range(82):
        s,r=W.draw_round(s,83-j)
        assert s==log['raw_draws'][j] and r==log['j'][j]
        i=82-j
        d[i],d[r]=d[r],d[i]
        if j in (8,81):
            assert d==M.decks()['D9' if j==8 else 'D'] and d[74:]==W.C0
    assert W.draw_round(s,1)==(W.SINGLE,0)
    ws=W.load_wires()
    assert ws==M.load_trigrams()==M.load_messages()
    assert all(w[1:3]==[66,5] for w in ws)
    for i,k in ((0,24),(6,20)):
        assert len({tuple(w[1:k+1]) for w in ws[i:i+3]})==1
        assert len({w[k+1] for w in ws[i:i+3]})>1
    return ws,W.decks()

def packets():
    ws,D=inputs()
    yield 'eye',ws,D
    r=rng('labels')
    for i in range(8):
        p=list(range(83)); r.shuffle(p)
        yield 'l'+str(i),[[w[0]]+[p[x] for x in w[1:]] for w in ws],D
    r=rng('heads')
    for i in range(8):
        p=list(range(74)); r.shuffle(p)
        yield 'd'+str(i),ws,{k:tuple(B[j] for j in p)+B[74:] for k,B in D.items()}

@lru_cache(None)
def fixed(idx):
    stop=L.NAMED[idx][1]
    d,s=M.shuffle(82,stop)
    draws=L.draws(s,200)
    turns=[d.index(g)%82 for g in range(83)]
    # Independently scatter inverse positions. Use absolute draw numbers.
    inv=list(range(83))
    offset=(9,82,83)[idx]
    def state(j):
        return pow(16807,j+offset,2147483647)*234899046%2147483647
    for j in range(1,83):
        i=83-j
        z=int(i*Fraction(state(j),W.P)+Fraction(1,2))
        u,v=inv.index(i),inv.index(z)
        inv[u],inv[v]=z,i
    assert turns==[i%82 for i in inv]
    assert draws==[state(83+t) for t in range(200)]
    return turns,draws

def ranks(ws,B,f):
    ev=C.trace(ws,B,f)
    full=[]
    for w in ws:
        prev=B[0] if f==1 else w[2]
        if prev==w[f]:
            assert ev is None
            full.append(None)
            continue
        ys,fail=M.y_sd(B,w,f)
        assert fail is None
        full.append(list(zip([prev]+w[f:-1],ys,range(len(ys)))))
    if ev is not None:
        assert sorted(set(e for seq in full for e in seq))==ev
    return ev,full

def replay(ev,turn,book,s,k):
    assert len(turn)==k
    assert all(0<=a<len(book) for a in turn)
    assert C.validate(ev,turn,book,s)
    # Choose the greatest lower bound at each clock and emit the observed ranks.
    left={}
    for g,y,t in ev:
        a=turn[g]
        seq=book[a:]+book[:a]
        x=seq[y]
        l,r=C.bins(seq.count(x),seq[:y].count(x),s)
        left[t]=max(left.get(t,0),l)
    for g,y,t in ev:
        a=turn[g]; seq=book[a:]+book[:a]
        occ=[z for z,c in enumerate(seq) if c==seq[y]]
        j=int(left[t]*len(occ) if s=='F' else left[t]*(len(occ)-1)+Fraction(1,2))
        assert occ[j]==y

class Route:
    fields='status row other clock min_domain cuts splits nodes depth cpu'.split()
    def __init__(self,name):
        self.p=subprocess.Popen([GEN/name],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.cpu=0.
    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0
    def trial(self,ev,book,s,k=83,limit=1):
        assert self.cpu+limit<1500
        T=max(t for g,y,t in ev)+1
        lines=[f'{len(book)} {k} {T} {len(ev)} {s} {limit}',' '.join(map(str,form(book)))]
        lines.extend('%d %d %d'%e for e in ev)
        self.p.stdin.write('\n'.join(lines)+'\n')
        self.p.stdin.flush()
        out=self.p.stdout.readline().split()
        assert len(out)>=10
        row=[out[0]]+list(map(int,out[1:9]))+[float(out[9])]
        self.cpu+=row[-1]
        if row[0]=='yes':
            replay(ev,list(map(int,out[10:])),book,s,k)
        else:
            assert len(out)==10
        return row
