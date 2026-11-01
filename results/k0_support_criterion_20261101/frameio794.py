"""Exact-manifest frame projection. Never opens packet/ciphertext files.

Read a saved key object's prefix only, stopping as soon as keys.K0 ends. Source
fields later in the JSON object are never parsed or returned.
"""
print('794_FRAME_IO_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import json
from common794 import ROOT,D,read,sha
H=ROOT/'results/arc_parity_20261101'

class PrefixJSON:
    def __init__(self,f):self.f=f;self.a=''
    def peek(self):
        if not self.a:self.a=self.f.read(1)
        return self.a
    def get(self):
        x=self.peek();self.a='';return x
    def ws(self):
        while self.peek() and self.peek().isspace():self.get()
    def expect(self,c):
        self.ws()
        if self.get()!=c:raise ValueError('bad saved JSON prefix, expected '+c)
    def string(self):
        self.ws();self.expect('"');s='"';escape=False
        while True:
            c=self.get()
            if not c:raise ValueError('truncated JSON string')
            s+=c
            if c=='"' and not escape:return json.loads(s)
            if c=='\\' and not escape:escape=True
            else:escape=False
    def value(self):
        self.ws();c=self.peek()
        if c=='"':return self.string()
        if c=='{':
            self.get();d={};self.ws()
            if self.peek()=='}':self.get();return d
            while True:
                k=self.string();self.expect(':');d[k]=self.value();self.ws();c=self.get()
                if c=='}':return d
                if c!=',':raise ValueError('bad object')
        if c=='[':
            self.get();a=[];self.ws()
            if self.peek()==']':self.get();return a
            while True:
                a.append(self.value());self.ws();c=self.get()
                if c==']':return a
                if c!=',':raise ValueError('bad array')
        token=''
        while self.peek() and self.peek() not in ',]} \r\n\t':token+=self.get()
        return json.loads(token)
    def find_field(self,name):
        self.expect('{')
        while True:
            k=self.string();self.expect(':')
            if k==name:return
            self.value();self.ws()
            if self.get()!=',':raise ValueError('missing field '+name)

def project_key(path):
    with path.open() as f:
        p=PrefixJSON(f)
        p.find_field('keys');p.find_field('K0')
        k=p.value()
        return {s:k[s] for s in ('S','read','regionF','regionN')}

def manifest_entries():
    m=read(H/'GENERATED_MANIFEST.json');p=ROOT/m['path']
    assert sha(p)==m['sha256']
    entries={}
    with p.open() as f:
        for line in f:
            x=json.loads(line);entries[x['path']]=x
    return entries

def orbit_order(S,start):
    seen=set();cycles=[]
    for r in [start]+list(range(len(S))):
        if r in seen:continue
        c=[];p=r
        while p not in seen:
            seen.add(p);c.append(p);p=S[p]
        assert p==r
        cycles.append(c)
    return sum(cycles,[]),cycles

def retained_frames():
    entries=manifest_entries();attempts=read(H/'K0A_ATTEMPTS_REPLAY.json')['rows'];out=[]
    projected={}
    for v in attempts:
        slot=v['trial']%2
        p=H/'generated/precheck_rehearsal_attempt2'/f'part{slot}/keys1/keys.jsonl'
        rel=str(p.relative_to(ROOT));entry=entries[rel]
        if rel not in projected:
            assert sha(p)==entry['sha256']
            projected[rel]=project_key(p)
        k=projected[rel]
        x=dict(k,id=f"retained_{v['trial']}_{v['nf']}_{v['nn']}",WF=v['WF'],WN=v['WN'],steps=8,cap=100000)
        order,cycles=orbit_order(k['S'],k['read'][0])
        assert cycles==v['cycles']
        out.append((x,dict(trial=v['trial'],language='en' if slot==0 else 'fi',
                          failed_letter=v['letter'],entry=entry,
                          completed_letter_pairs=v['completed_letter_pairs'])))
    return out
