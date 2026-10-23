"""Independent public controls and receipt checks; no Eye-input/key fitting."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import random
import re
import shutil
import subprocess
import purho_card_magic as p

ROOT=p.ROOT;OUT=p.OUT;GEN=p.GEN


def weave(deck,kind):
    if kind=='out':a,b=deck[:(len(deck)+1)//2],deck[(len(deck)+1)//2:]
    else:a,b=deck[len(deck)//2:],deck[:len(deck)//2]
    out=[]
    for i in range(max(len(a),len(b))):
        if i<len(a):out.append(a[i])
        if i<len(b):out.append(b[i])
    return out


class ReferenceSolitaire:
    def __init__(self,deck):self.d=deck[:];self.n=len(deck)
    def cut(self,k):
        old=self.d[:];self.d=[old[(i+k)%(self.n-1)] for i in range(self.n-1)]+[old[-1]]
    def round(self):
        for joker,distance in ((self.n-1,1),(self.n,2)):
            for _ in range(distance):
                i=self.d.index(joker);target=1 if i==self.n-1 else i+1
                remaining=[x for x in self.d if x!=joker]
                self.d=remaining[:target]+[joker]+remaining[target:]
        a,b=sorted(self.d.index(x) for x in (self.n-1,self.n))
        old=self.d[:];self.d=old[b+1:]+old[a:b+1]+old[:a]
        self.cut(min(self.d[-1],self.n-1))
    def key(self,key):
        for ch in key:self.round();self.cut(p.KEY_ALPHABET.index(ch)+1)
    def output(self):
        for _ in range(1000):
            self.round();v=self.d[min(self.d[0],self.n-1)]
            if v<self.n-1:return v
        raise RuntimeError('reference cap')


def oracle(e,tokens,previous=0):
    deck=e.D[:];out=[];f=e.f
    if f=='cyclic_gak':
        pos=deck.index(previous);deck=deck[pos:]+deck[:pos]
        for t in tokens:
            r=e.R[t];deck=deck[r:]+deck[:r];out.append(deck[0])
        return out
    if f.startswith('solitaire_'):
        sol=ReferenceSolitaire([x+1 for x in deck]);sol.key(e.c['key']);prev=deck.index(previous)
        for t in tokens:
            k=sol.output()
            if f=='solitaire_gap':prev=(prev+1+(t+k)%82)%83;out.append(deck[prev])
            else:out.append(deck[(t+k)%82])
        return out
    for t in tokens:
        r=e.R[t];out.append(deck[r])
        if f.startswith('hold_') or f=='keyword_xgak':
            deck[0],deck[r]=deck[r],deck[0]
        if f.startswith('hold_'):
            top=deck[:1];deck=top+weave(deck[1:],'out' if f=='hold_out' else 'in')
        elif f.startswith('letter_'):
            for _ in range(r):deck=weave(deck,'out' if f=='letter_out' else 'in')
        elif f=='keyword_xgak':
            k=e.c['key'] or 'MNEMONICA'
            addressed=list(enumerate(deck))[1:]
            addressed.sort(key=lambda pair:(ord(k[(pair[0]-1+r)%len(k)]),pair[0]))
            deck=deck[:1]+[value for _,value in addressed]
        else:
            cls=e.classes[t]
            if cls==0:deck=weave(deck,'out')
            elif cls==1:deck=weave(deck,'in')
            else:
                for _ in range(4):deck=weave(deck,'out')
    return out


def cpp_control():
    compiler=shutil.which('clang++')
    result=dict(compiler=compiler,scope='Original pinned MemoBinTester source; exact named mnemonica input; headless stdout only.')
    if not compiler:return dict(**result,status='UNAVAILABLE')
    source=GEN/'public/MemoBinTester/source/main.cpp';exe=GEN/'MemoBinTester.exe'
    cmd=[compiler,'-O2','-std=c++11',str(source),'-o',str(exe)]
    build=subprocess.run(cmd,capture_output=True,timeout=60)
    (GEN/'CPP_BUILD_STDERR.txt').write_bytes(build.stderr)
    result.update(command=cmd,build_returncode=build.returncode)
    if build.returncode:return dict(**result,status='BUILD_UNAVAILABLE',stderr_sha256=p.sha(build.stderr))
    run=subprocess.run([str(exe)],cwd=GEN/'public/MemoBinTester/workdir',capture_output=True,timeout=30)
    assert run.returncode==0
    (GEN/'CPP_STDOUT.txt').write_bytes(run.stdout)
    lines=run.stdout.decode().splitlines();demo=list(map(int,lines[:8]))
    expected=p.load('MEMOBIN.json')['decks']['mnemonica.txt']
    assert demo==expected['example_0_7_15']
    observed=[]
    for line in lines[8:]:
        values=[int(x) for x in re.findall(r'\d+',line)]
        assert values[:1]==[0]
        observed.append(dict(offsets_zero_based=[x-1 for x in values[1:4]],codes=values[4:]))
    helpers=json.loads((GEN/'helpers_mnemonica.txt.json').read_bytes())
    assert observed==helpers
    result.update(status='PASS',printed_helpers=len(observed),demo=demo,
        helper_output_exact=True,stdout_bytes=len(run.stdout),stdout_sha256=p.sha(run.stdout),
        all_helpers_use_zero_based38=all(38 in x['offsets_zero_based'] for x in helpers))
    return result


def main():
    records=p.load('ADDITIONAL_SOURCE_URLS.json')
    for r in records:
        b=(GEN/'public'/r['repo']/r['path']).read_bytes()
        actual=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
        r.update(bytes=len(b),sha256=p.sha(b),captured_git_blob=actual,exact_blob_match=actual==r['git_blob'])
    p.save('ADDITIONAL_SOURCES.json',records)
    Sol,xcore=p.cores();decks=p.deck_menu();rng=random.Random(2026102311);counts=0
    for family,aname,palette in __import__('itertools').product(p.FAMILIES,p.ALPHABETS,('dense','spread')):
        for key in ('','ABADMAGICKTASK','RISTI\u00c4SS\u00c4'):
            c=dict(family=family,alphabet_name=aname,palette=palette,key=key,deck='mnemonica/CDHS/append31')
            e=p.Engine(c,decks,Sol,xcore);tokens=[rng.randrange(e.m) for _ in range(80)]
            for prev in (0,37):
                assert oracle(e,tokens,prev)==e.crypt(tokens,False,prev),(c,prev)
                counts+=1
    p.save('INDEPENDENT_CONTROLS.json',dict(independent_full_encryptions=counts,
        events=counts*80,seed=2026102311,cpp=cpp_control(),
        scope='Physical packet weave/rotate oracle, separate Solitaire implementation, and original C++ helper. Supplied keys/text only. No Eye raw read or unknown-original-key recovery; gate credit zero.'))
    reading=p.load('generated/READING.json');result=p.load('RESULT.json');protocol=p.load('PROTOCOL.json')
    assert len(reading)==result['distinct_reading_strings']==111
    assert result['message_trials']==9*protocol['settings'] and result['complete_valid_messages']==0
    rows=p.load('PAIR_ROWS.json')['pairs']
    assert sum(x['settings'] for x in rows.values())==result['settings']
    assert sum(x['message_trials'] for x in rows.values())==result['message_trials']
    p.save('VALIDATION.json',dict(script_sha256=p.sha(Path(__file__).read_bytes()),cipher_source_unchanged=protocol['script_sha256']==p.sha(Path(p.__file__).read_bytes()),
        pair_totals_match=True,selected_strings=len(reading),all_selected_incomplete=all(r['invalid']>0 for r in reading),
        additional_sources=len(records),additional_exact_blob_matches=sum(r['exact_blob_match'] for r in records),
        unknown_key_runs=0,original_key_gate_credit=0))
    print(json.dumps(dict(independent_encryptions=counts,events=counts*80,cpp=p.load('INDEPENDENT_CONTROLS.json')['cpp'],selected_strings=len(reading))))


if __name__=='__main__':main()
