"""Finite Purho/Mnemonica literal screen. No unknown-key fitting or gate credit.

prepare declares the entire menu and completes synthetic controls before run
opens the previously exposed canonical all-nine file. All bulk text is ignored.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter, defaultdict
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/purho_card_magic_20261023'
GEN = OUT / 'generated'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
DEADLINE = datetime(2026,10,23,18,53,50,tzinfo=timezone.utc)
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ALPHABETS = {'EN27': AZ+' ', 'FI30': AZ+'\u00c5\u00c4\u00d6 '}
KEY_ALPHABET = AZ+'\u00c5\u00c4\u00d6'+'0123456789'
FAMILIES = ('cyclic_gak','keyword_xgak','hold_out','hold_in','letter_out',
            'letter_in','class_redblack','class_altar','solitaire_gap','solitaire_direct')
FRAMES = {'full':0,'c0_metadata':1,'body16':16}
PINNED = {}


def sha(b): return hashlib.sha256(b).hexdigest()
def utc(): return datetime.now(timezone.utc).isoformat()
def check_time():
    if datetime.now(timezone.utc)>=DEADLINE: raise RuntimeError('Task cap reached; preserve incomplete scope')
def save(name,obj):
    p=OUT/name; p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:
        json.dump(obj,f,ensure_ascii=True,indent=2);f.write('\n')
def load(name): return json.loads((OUT/name).read_bytes())
def defs(filename,names,env):
    b=(ROOT/'scripts'/filename).read_bytes(); tree=ast.parse(b.decode('utf-8-sig'))
    nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert set(n.name for n in nodes)==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),filename+'[named pure definitions]','exec'),env)
    PINNED[filename]=dict(bytes=len(b),sha256=sha(b),definitions=names)
    return env
def cores():
    sol=defs('tier1_solitaire83_cyclic.py',['GeneratorCap','Solitaire'],
             dict(ROUND_CAP=1000,KEY_ALPHABET=KEY_ALPHABET))
    xgak=defs('tier1_keyword_xgak.py',['q_bank','action_bank'],dict(hashlib=hashlib))
    return sol['Solitaire'],xgak


def gather(n,kind):
    if kind=='out':
        a=list(range((n+1)//2));b=list(range((n+1)//2,n))
    else:
        a=list(range(n//2,n));b=list(range(n//2))
    q=[x for pair in zip(a,b) for x in pair]
    if len(a)>len(b): q.append(a[-1])
    assert sorted(q)==list(range(n));return tuple(q)


@lru_cache(None)
def power(q,e):
    result=tuple(range(len(q)))
    for _ in range(e): result=tuple(result[i] for i in q)
    return result


def orders():
    cards=(GEN/'public/MemoBinTester/workdir/mnemonica.txt').read_text('utf8').splitlines()
    ndo=[f'pa{i}' for i in range(1,14)]+[f'he{i}' for i in range(1,14)]+\
        [f'ru{i}' for i in range(13,0,-1)]+[f'ri{i}' for i in range(13,0,-1)]
    stages={'ndo':ndo};d=ndo[:]
    for i in range(1,5):
        d=[d[j] for j in gather(52,'out')];stages[f'out{i}']=d
    d=d[:26][::-1]+d[26:];stages['reverse26']=d
    d=[x for pair in zip(d[:18],d[18:36]) for x in pair]+d[36:];stages['partial18']=d
    d=d[9:]+d[:9];assert d==cards;stages['mnemonica']=d
    return cards,stages


def deck_menu():
    cards,stages=orders();result={}
    for stage,order in stages.items():
        for coding,suits in [('CDHS',('ri','ru','he','pa')),('CHDS',('ri','he','ru','pa'))]:
            values=[13*suits.index(c[:2])+int(c[2:])-1 for c in order]
            for adaptation in ('append31','interleave31'):
                if adaptation=='append31': d=values+list(range(52,83))
                else: d=[x for pair in zip(values[:31],range(52,83)) for x in pair]+values[31:]
                assert sorted(d)==list(range(83));result[f'{stage}/{coding}/{adaptation}']=d
    return result


def keys():
    cards,_=orders()
    suits={'ri':'RISTI','he':'HERTTA','ru':'RUUTU','pa':'PATA'}
    rank=('','\u00c4SS\u00c4','KAKKONEN','KOLMONEN','NELONEN','VIITONEN','KUUTONEN',
          'SEISKA','KASI','YSI','KYMPPI','J\u00c4TK\u00c4','ROUVA','KUNINGAS')
    full=[suits[c[:2]]+rank[int(c[2:])] for c in cards]
    k={'factory':'','MNEMONICA':'MNEMONICA','TAMARIZ':'TAMARIZ','JUANTAMARIZ':'JUANTAMARIZ',
       'stack_codes':''.join(cards).upper(),'stack_names':''.join(full),
       'stack_colours':''.join('B' if c.startswith(('ri','pa')) else 'R' for c in cards),
       'altar_card':'ABADMAGICCARDTRICK','altar_task':'ABADMAGICKTASK','altar_mask':'ABADDARKMAGICMASK',
       'suit_sequence':'RISTIHERTTARUUTUPATA'}
    k.update({v:v for v in suits.values()})
    k.update({name:name for name in full})
    assert all(set(s)<=set(KEY_ALPHABET) for s in k.values())
    return k


def configs():
    rows=[];km=keys()
    selections=[(d,'factory') for d in deck_menu()]
    selections += [('mnemonica/CDHS/append31',k) for k in km if k!='factory']
    for d,k in selections:
        for family,aname,palette,frame in itertools.product(FAMILIES,ALPHABETS,('dense','spread'),FRAMES):
            c=dict(id=f'P{len(rows)+1:05d}',deck=d,key_id=k,key=km[k],family=family,
                   alphabet_name=aname,palette=palette,frame=frame)
            rows.append(c)
    return rows


class Engine:
    def __init__(self,c,decks,Sol,xcore):
        self.c=c;self.f=c['family'];self.A=ALPHABETS[c['alphabet_name']];self.m=len(self.A)
        self.R=list(range(1,self.m+1)) if c['palette']=='dense' else [1+81*j//(self.m-1) for j in range(self.m)]
        self.ri={r:i for i,r in enumerate(self.R)}
        key=c['key'];head=list(dict.fromkeys(ord(ch)%83 for ch in key))
        labels=head+[i for i in range(83) if i not in head]
        self.D=[labels[i] for i in decks[c['deck']]];self.inv={v:i for i,v in enumerate(self.D)}
        self.Sol=Sol;self.qout=gather(83,'out');self.qin=gather(83,'in')
        self.actions=None;self.classes=None
        if self.f=='keyword_xgak':
            self.actions=xcore['action_bank'](xcore['q_bank'](key or 'MNEMONICA','unicode_sort'))
        elif self.f.startswith('hold_'):
            a=list(range(1,42));b=list(range(42,83))
            if self.f=='hold_in': a,b=b,a
            q=[0]+[x for pair in zip(a,b) for x in pair]
            self.actions=[tuple(r if i==0 else (0 if i==r else i) for i in q) for r in range(83)]
        elif self.f.startswith('letter_'):
            q=self.qout if self.f=='letter_out' else self.qin
            self.actions=[power(q,r) for r in range(83)]
        elif self.f.startswith('class_'):
            if self.f=='class_redblack':
                cards,_=orders();self.classes=[0 if cards[j].startswith(('ri','pa')) else 1 for j in range(self.m)]
                self.shuffles=[self.qout,self.qin]
            else:
                groups=['MGICRTK','ABDEFHJLNOPQ']
                self.classes=[0 if ch in groups[0] else 1 if ch in groups[1] else 2 for ch in self.A]
                self.shuffles=[self.qout,self.qin,power(self.qout,4)]
        if self.f.startswith('solitaire_'):
            s=Sol(83,[x+1 for x in self.D]);s.key(key);self.soldeck=s.deck[:]

    def token(self,r): return self.ri.get(r,self.m+r)
    def rank(self,t): return self.R[t] if t<self.m else t-self.m

    def crypt(self,data,decrypt=True,previous=0):
        f=self.f;out=[];deck=self.D[:];prev=self.inv[previous];halt=False
        sol=self.Sol(83,self.soldeck) if f.startswith('solitaire_') else None
        for value in data:
            if halt: out.append(None);continue
            if f=='cyclic_gak':
                if decrypt:
                    now=self.inv[value];r=(now-prev)%83;prev=now;out.append(self.token(r))
                else:
                    prev=(prev+self.rank(value))%83;out.append(self.D[prev])
            elif sol is not None:
                k=sol.output()
                if f=='solitaire_gap':
                    if decrypt:
                        now=self.inv[value];q=(now-prev)%83;prev=now
                        out.append(None if q==0 else (q-1-k)%82)
                    else:
                        prev=(prev+1+(value+k)%82)%83;out.append(self.D[prev])
                elif decrypt:
                    q=self.inv[value];out.append(None if q==82 else (q-k)%82)
                else: out.append(self.D[(value+k)%82])
            else:
                r=deck.index(value) if decrypt else self.rank(value)
                t=self.ri.get(r) if self.classes is not None else self.token(r)
                if self.classes is not None and t is None:
                    out.append(None);halt=True;continue
                out.append(t if decrypt else deck[r])
                q=self.shuffles[self.classes[t]] if self.classes is not None else self.actions[r]
                deck=[deck[i] for i in q]
        return out

    def forbidden(self):
        if self.f=='cyclic_gak' or self.f=='solitaire_gap':return 0
        if self.f=='solitaire_direct':return None
        return sum((self.shuffles[self.classes[a]] if self.classes is not None else self.actions[ra])[rb]==ra
                   for a,ra in enumerate(self.R) for rb in self.R)

    def support(self):
        if self.f in ('cyclic_gak','solitaire_gap'):return 83
        if self.f=='solitaire_direct':return 82
        qs=self.shuffles if self.classes is not None else [self.actions[r] for r in self.R]
        seen=set(self.R)
        while True:
            bigger=seen|{q[p] for q in qs for p in seen}
            if bigger==seen:return len(seen)
            seen=bigger


def diagnostics(tokens,A):
    text=''.join(A[t] if t is not None and 0<=t<len(A) else '\ufffd' for t in tokens)
    runs=re.split('\ufffd+',text);longest=max(runs,key=len,default='')
    grams=('TH','HE','IN','ER','AN','RE','ON','AT','EN','ND','ST','ES','OF','IS','IT','NT',
           'HA','JA','AA','TA','AI','VA','SI','SE','TE','LA','LI','KA','TI','THE','AND','ING','STA','SSA','NEN','ON ')
    score=(len(text)-3*text.count('\ufffd')+2*sum(text.count(g) for g in grams))/max(1,len(text))
    return dict(text=text,invalid=text.count('\ufffd'),longest=len(longest),score=round(score,6))


def structure(decks,Sol,xcore):
    rows=[];rng=random.Random(2026102301)
    for family,aname,palette in itertools.product(FAMILIES,ALPHABETS,('dense','spread')):
        c=dict(family=family,alphabet_name=aname,palette=palette,key='',deck='mnemonica/CDHS/append31')
        e=Engine(c,decks,Sol,xcore)
        plain=[rng.randrange(e.m) for _ in range(2000)]
        wire=e.crypt(plain,False)
        assert e.crypt(wire)==plain
        edit=plain[:];edit[24]=(edit[24]+1)%e.m
        other=e.crypt(edit,False)
        assert wire[:24]==other[:24] and wire[24]!=other[24]
        rows.append(dict(family=family,alphabet=aname,palette=palette,
            forbidden_ordered_pairs=e.forbidden(),maximum_reachable_label_support=e.support(),
            random2000_support=len(set(wire)),random2000_adjacent_repeats=sum(a==b for a,b in zip(wire,wire[1:])),
            common24_then_diverge=True,edit_equal_mask_first60=''.join('1' if a==b else '0' for a,b in zip(wire[:60],other[:60]))))
    # A constructed numerical witness, using letters of EN27, not natural text.
    c=dict(family='cyclic_gak',alphabet_name='EN27',palette='dense',key='',deck='mnemonica/CDHS/append31')
    e=Engine(c,decks,Sol,xcore);a=[1]*2000;b=a[:]
    for t in (24,32):b[t]=2
    for t in (28,36):b[t]=0
    wa=e.crypt(a,False);wb=e.crypt(b,False)
    expected='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
    mask=''.join('1' if x==y else '0' for x,y in zip(wa[:49],wb[:49]));assert mask==expected
    witnesses=[dict(family='cyclic_gak',mask_first49=mask,plaintext_a='B'*49,
        plaintext_b=''.join(e.A[t] for t in b[:49]),support=[len(set(wa)),len(set(wb))],
        adjacent_repeats=[sum(x==y for x,y in zip(w, w[1:])) for w in (wa,wb)],
        limit='Four compensating letter edits construct the mask; not an observed plaintext or independent prediction.')]
    for family in ('class_redblack','class_altar'):
        c['family']=family;e=Engine(c,decks,Sol,xcore);a=[];b=[];d=e.D[:];pa=pb=None
        for t in range(2000):
            mismatch=24<=t<28 or 32<=t<36
            candidates=[(x,y) for x in range(e.m) for y in range(e.m)
                if (x!=y)==mismatch and e.classes[x]==e.classes[y]
                and d[e.R[x]]!=pa and d[e.R[y]]!=pb]
            assert candidates
            x,y=rng.choice(candidates);a.append(x);b.append(y);pa=d[e.R[x]];pb=d[e.R[y]]
            d=[d[i] for i in e.shuffles[e.classes[x]]]
        wa=e.crypt(a,False);wb=e.crypt(b,False)
        mask=''.join('1' if x==y else '0' for x,y in zip(wa[:49],wb[:49]));assert mask==expected
        witnesses.append(dict(family=family,mask_first49=mask,plaintext_a=''.join(e.A[x] for x in a[:49]),
            plaintext_b=''.join(e.A[x] for x in b[:49]),support=[len(set(wa)),len(set(wb))],
            adjacent_repeats=[sum(x==y for x,y in zip(w,w[1:])) for w in (wa,wb)],
            limit='Constructed class-preserving substitutions and repeat-avoiding plaintext choices. Not an all-plaintext no-double guarantee, natural text, or unknown-key fit.'))
    # Literal red/black mechanism and two explicit five-valued extensions.
    cards,_=orders();helper=load('MEMOBIN.json')['decks']['mnemonica.txt']['first_helpers']
    allhelper=json.loads((GEN/'helpers_mnemonica.txt.json').read_bytes())
    projections=[]
    for kind in ('redblack52','redblack83_alternating_extras','rankmod5_83','suit4_extra4_83'):
        if kind=='redblack52':values=[int(not x.startswith(('ri','pa'))) for x in cards];base=2
        elif kind=='redblack83_alternating_extras':
            values=[int(not x.startswith(('ri','pa'))) for x in cards]+[i%2 for i in range(31)];base=2
        elif kind=='rankmod5_83':values=[(int(x[2:])-1)%5 for x in cards]+[i%5 for i in range(31)];base=5
        else:values=[('ri','he','ru','pa').index(x[:2]) for x in cards]+[4]*31;base=5
        offsets=[(0,7,15),(0,1,2)]+[tuple(x['offsets_zero_based']) for x in allhelper]
        for taps in offsets:
            codes=[sum(base**j*values[(t+tap)%len(values)] for j,tap in enumerate(taps)) for t in range(len(values))]
            projections.append(dict(kind=kind,taps=taps,positions=len(values),distinct_codes=len(set(codes)),
                adjacent_repeats_cyclic=sum(codes[i]==codes[(i+1)%len(codes)] for i in range(len(codes))),
                injective=len(set(codes))==len(values)))
    return dict(rows=rows,constructed_witnesses=witnesses,position_code_projections=projections,
        caveat='The five-valued extensions and every83-card choice are ours. Purho authored only the52-card binary helper. No synthetic original key was recovered; gate credit zero.')


def prepare():
    assert not (OUT/'PROTOCOL.json').exists(),'Preserve earlier declaration'
    GEN.mkdir(parents=True,exist_ok=True);Sol,xcore=cores();decks=deck_menu();cfg=configs();km=keys()
    save('generated/CONFIGS.json',cfg)
    save('DECKS.json',dict(decks=decks,stages=orders()[1],
        reconstruction='NDO=AS..KS,AH..KH,KD..AD,KC..AC;4out-faros;reverse top26;weave top18 with next18, retain bottom16;cut top9 to bottom. Equals Purho file exactly. Arithmetic reproduction, not evidence Purho used the setup procedure.'))
    protocol=dict(declared_utc=utc(),deadline_utc=DEADLINE.isoformat(),script_sha256=sha(Path(__file__).read_bytes()),
        configs_sha256=sha((GEN/'CONFIGS.json').read_bytes()),sources=PINNED,
        settings=len(cfg),literal_keys=km,alphabets=ALPHABETS,frames=FRAMES,
        framing='Forward canonical order; full treats c0 as text, prev label0. c0_metadata omits c0 but uses it as previous for cyclic/gap modes; common deck resets beforec1. body16 cold resets atc16, previous=c15; no header processing. Every message uses identical declared key/reset. No framing fitting.',
        decks='8 NDO/faro/reversal/partial/final stages x2 card codings CDHS/CHDS x2 extras placements. CardID=13*suitIndex+rank-1. append31 adds52..82; interleave31 alternates first31 cards with extras52..82, appends remaining21cards. All are83 distinct labels, not an83-character plaintext alphabet. No two-deck or fitted-extra rule.',
        key_use='Factory key is empty across all32 decks; every nonempty key only on final Mnemonica/CDHS/append31. sigma=first unique ord(key character)%83 then unused labels ascending; initial deck=sigma[physical stack ID]. No keyed plaintext ordering. Same literal additionally supplies XGAK q_bank or Solitaire standard key schedule. Stack codes retain digits; Finnish uppercase retains accents; compound names join suit and declared rank word without spaces.',
        ranks='dense=1+j; spread=1+floor(81*j/(m-1)). Solitaire modes use plaintext index j directly, so palettes alias there.',
        families=dict(cyclic_gak='c=sigma_stack[(rank(prev)+r)mod83]; r nonzero palette; decode modular difference. Static keyed stack is output alphabet.',
          keyword_xgak='Existing Unicode-sort q_bank(key or MNEMONICA) and action_bank; emitD[r],swap0/r,shuffle tail by Q_r.',
          hold_out='emitD[r],swap0/r,hold0 and perfectly interleave1..41 with42..82 starting first packet.',
          hold_in='Same tail starts second packet. These are held82-tail variants, distinct from pure odd83 faros.',
          letter_out='emitD[r],then pure odd83 out-faro raised to r; split42+41, top packet first. GatherQ[j]=42*j mod83. No swap/hold. Nonzero orbit82 bounds support82.',
          letter_in='emitD[r],then pure odd83 in-faro raised to r; split41+42, bottom packet first. GatherQ[j]=42*(j-1)mod83. No swap/hold.',
          class_redblack='readD[R_j],then O if Mnemonica cardj is black, I if red; j zero-based alphabet index, first27/30 stack cards. No swap. Missing plaintext read halts.',
          class_altar='Same read-before-update; red MGICRTK->O,green ABDEFHJLNOPQ->I,all other declared FI/SPACE letters->O^4. Community class assumptions are unauthenticated; this is one explicit complete assignment.',
          solitaire_gap='Existing two-joker83 core with physical IDs D+1, jokers82/83, full literal key schedule. k in1..81; c=D[(rank(prev)+1+(j+k)%82)%83]. Nonzero gap guarantees no doubles.',
          solitaire_direct='Same generator;c=D[(j+k)%82]. Independent additive diagnostic: possible repeats and at most82 output labels. Not a full83-support candidate.'),
        exclusions='Prior CYCLE82 already precludes odd83 fixed-hold swap/common reset/small alphabet. Do not rerun it. letter_out/in here have NO swap, so are distinct. Held41+41 trial uses new literal physical stacks, not arbitrary-key fitting.',
        actual_input=dict(path=EYE,sha256=EYE_SHA,exposure='Allnine historically exposed; no new holdout, original-key gate unchanged, no recovery or gate credit.'),
        structure='Known-key round trips for every setting and two previous labels. Fixed-seed2000-letter controls per mechanism/alphabet/palette. Exact ordered-pair no-double criterion and position-orbit support. Constructed GAK/class witnesses for first49 E1/W1 equality mask; no natural-text inference.',
        position_reading='Check literal52/83 capacity and cyclic traversal, all20 original binary helper offsets plus(0,7,15),(0,1,2). Five-way extensions: rank-1 mod5 plus extras mod5, or four suits plus extra category4. Test canonical integer base5(value),digits MSB first,all6 digit orders and both message directions for consecutive overlapping3digit windows; no claim this is original glyph orientation. No binary digit-map fit.',
        null='199 fixed-seed global label permutations preserve nine lengths, equality patterns, no-double property and shared openings; compare best12-orientation overlapping-window violation count. This is exploratory, menu included, no family exclusion.',
        reading='Read highest-score full string for each literal key across all families/decks, each family across all keys/decks, and each factory physical deck across all families. Also read longest-valid-run string per family and ALL complete valid texts. Deduplicate selected full strings. Fixed EN/FI ngram inspection only; no key tuning. UNKNOWN stays in place; state-independent invalid reads still update, missing class halts.',
        success='Sustained English/Finnish with every intended text position valid and ordinary exact reencryption. Numeric token replay or isolated words do not qualify. Stop and notify if found.')
    save('PROTOCOL.json',protocol)
    g=Sol(54);assert [g.raw_output() for _ in range(11)]==[4,49,10,53,24,8,51,44,6,4,33]
    g=Sol(54).key('FOO');assert [g.raw_output() for _ in range(17)]==[8,19,7,25,20,53,9,8,22,32,43,5,26,17,53,38,48]
    assert gather(83,'out')==tuple(42*j%83 for j in range(83))
    assert gather(83,'in')==tuple(42*(j-1)%83 for j in range(83))
    counts=Counter();checked=set()
    for c in cfg:
        check_time();e=Engine(c,decks,Sol,xcore)
        plain='THE EYES RETURN TO THE WORLD' if c['alphabet_name']=='EN27' else 'N\u00c4M\u00c4 SILM\u00c4T KATSOVAT MAAILMAA'
        tokens=[e.A.index(ch) for ch in plain]
        for prev in (0,37):
            wire=e.crypt(tokens,False,prev);assert e.crypt(wire,True,prev)==tokens,(c,prev)
            assert e.crypt(e.crypt(wire,True,prev),False,prev)==wire
            counts[c['family']]+=1
        checked.add((c['deck'],c['key_id'],c['family'],c['alphabet_name'],c['palette']))
    synth=structure(decks,Sol,xcore);save('SYNTHETIC.json',synth)
    save('CONTROLS.json',dict(completed_utc=utc(),Eye_inputs_opened=0,total_roundtrips=sum(counts.values()),
        by_family=counts,settings=len(cfg),engine_combinations=len(checked),public_Solitaire_vectors=2,
        reconstruction_exact=True,original_key_recovery_runs=0,gate_credit=0))
    print(json.dumps(dict(settings=len(cfg),keys=len(km),roundtrips=sum(counts.values()),status='prepared;no Eye input opened')))


def position_probe(messages,decks):
    primary=decks['mnemonica/CDHS/append31'];inv={v:i for i,v in enumerate(primary)}
    trajectories=[]
    for name,whole in messages.items():
        wire=whole[1:];p=[inv[v] for v in wire]
        trajectories.append(dict(message=name,slots=len(wire),labels_over51=sum(v>=52 for v in wire),
            extra_stack_positions=sum(i>=52 for i in p),
            non_unit_cyclic83_advances=sum((b-a)%83!=1 for a,b in zip(p,p[1:])),
            label_period52_mismatches=sum(wire[i]!=wire[i+52] for i in range(max(0,len(wire)-52))),
            label_period83_mismatches=sum(wire[i]!=wire[i+83] for i in range(max(0,len(wire)-83)))))
    directions=list(itertools.permutations(range(3)))
    def statistic(mapping,details=False):
        digits={v:((mapping[v]//25)%5,(mapping[v]//5)%5,mapping[v]%5) for v in range(83)}
        rows=[]
        for order,reverse in itertools.product(directions,(False,True)):
            comparisons=violations=0
            for wire in messages.values():
                seq=wire[1:][::-1] if reverse else wire[1:]
                triples=[tuple(digits[v][i] for i in order) for v in seq]
                for a,b in zip(triples,triples[1:]):
                    comparisons+=2;violations+=(a[1]!=b[0])+(a[2]!=b[1])
            rows.append(dict(digit_order=order,reverse=reverse,violations=violations,comparisons=comparisons))
        return rows if details else min(r['violations'] for r in rows)
    observed=statistic(list(range(83)),True);best=min(r['violations'] for r in observed)
    rng=random.Random(2026102307);null=[]
    for _ in range(199):
        mapping=list(range(83));rng.shuffle(mapping);null.append(statistic(mapping))
    save('POSITION_CODES.json',dict(trajectories=trajectories,overlap_observed=observed,
        best_violations=best,null_seed=2026102307,null_minima=null,
        null_le_observed=sum(x<=best for x in null),p_plus_one=(1+sum(x<=best for x in null))/200,
        capacity='Literal three-bit code8 and three-suit-digit code64 cannot injectively label83. An83-position label dictionary alone has no prediction; constant cyclic traversal is tested separately.',
        limits='Base5(canonical integer) is one declared numerical reading, not authenticated raw glyph orientation. These controls preserve previously known equality/no-double/prefix structure. No language/key fit or fresh prediction.'))


def run():
    protocol=load('PROTOCOL.json');control=load('CONTROLS.json')
    assert protocol['script_sha256']==sha(Path(__file__).read_bytes())
    assert control['Eye_inputs_opened']==0 and control['total_roundtrips']==2*protocol['settings']
    assert protocol['configs_sha256']==sha((GEN/'CONFIGS.json').read_bytes())
    Sol,xcore=cores();assert PINNED==protocol['sources'];decks=load('DECKS.json')['decks']
    cfg=load('generated/CONFIGS.json');assert not (OUT/'RESULT.json').exists()
    # First actual Eye access, deliberately after declaration and controls.
    raw=(ROOT/EYE).read_bytes();assert sha(raw)==EYE_SHA
    messages={k:v['values'] for k,v in json.loads(raw)['messages'].items()};assert len(messages)==9
    assert set(x for w in messages.values() for x in w)==set(range(83))
    assert all(a!=b for w in messages.values() for a,b in zip(w,w[1:]))
    save('STARTED.json',dict(utc=utc(),input=EYE,sha256=sha(raw),bytes=len(raw),settings=len(cfg)))
    started=time.monotonic();pairs=defaultdict(Counter);best_key={};best_family={};best_deck={};longest={};complete=[]
    totals=Counter();effective=set();forbidden={};cached={};engine_id={};aliases=0
    def rank(r):return (r['score'],r['longest'],-r['invalid'],r['id'],r['message'])
    def keep(table,key,r):
        if key not in table or rank(r)>rank(table[key]):table[key]=r
    with (GEN/'TRANSCRIPTS.jsonl').open('x',encoding='utf8',newline='\n') as stream:
        for c in cfg:
            check_time();cachekey=tuple(c[k] for k in ('deck','key_id','family','alphabet_name','palette'))
            if cachekey not in cached:cached[cachekey]=Engine(c,decks,Sol,xcore)
            e=cached[cachekey];start=FRAMES[c['frame']];pair=c['key_id']+'/'+c['family']
            action=e.actions if e.actions is not None else (e.classes,e.shuffles) if e.classes is not None else None
            sig=sha(json.dumps([c['family'],e.D,e.A,e.R if not c['family'].startswith('solitaire_') else None,action,
                e.soldeck if c['family'].startswith('solitaire_') else None,c['frame']],separators=(',',':')).encode())
            alias=sig in effective;aliases+=alias;effective.add(sig)
            pairs[pair]['settings']+=1;pairs[pair]['aliases']+=alias;totals['settings']+=1
            if cachekey not in forbidden:forbidden[cachekey]=e.forbidden()
            valid_nine=True
            for name,whole in messages.items():
                wire=whole[start:];prev=0 if not start else whole[start-1]
                tokens=e.crypt(wire,True,prev);d=diagnostics(tokens,e.A)
                ordinary=d['invalid']==0
                if ordinary:
                    assert e.crypt([e.A.index(ch) for ch in d['text']],False,prev)==wire
                if all(x is not None for x in tokens):
                    assert e.crypt(tokens,False,prev)==wire;totals['internal_token_replays']+=1
                else:
                    first=tokens.index(None);assert e.crypt(tokens[:first],False,prev)==wire[:first]
                    totals['prefix_replays']+=1
                r=dict(id=c['id'],message=name,deck=c['deck'],key_id=c['key_id'],family=c['family'],
                    alphabet=c['alphabet_name'],palette=c['palette'],frame=c['frame'],all_valid=ordinary,**d)
                stream.write(json.dumps(dict(**r,raw_tokens=tokens),ensure_ascii=True,separators=(',',':'))+'\n')
                totals['message_trials']+=1;totals['slots']+=len(tokens);totals['valid_slots']+=len(tokens)-d['invalid']
                totals['complete_valid_messages']+=ordinary;pairs[pair]['message_trials']+=1
                pairs[pair]['complete_valid_messages']+=ordinary;pairs[pair]['slots']+=len(tokens)
                pairs[pair]['valid_slots']+=len(tokens)-d['invalid'];valid_nine &= ordinary
                pairs[pair]['longest_valid_run']=max(pairs[pair]['longest_valid_run'],d['longest'])
                keep(best_key,c['key_id'],r);keep(best_family,c['family'],r)
                if c['key_id']=='factory':keep(best_deck,c['deck'],r)
                if c['family'] not in longest or (d['longest'],rank(r))>(longest[c['family']]['longest'],rank(longest[c['family']])):
                    longest[c['family']]=r
                if ordinary:complete.append(r)
            pairs[pair]['complete_nine_settings']+=valid_nine;totals['complete_nine_settings']+=valid_nine
    selections=[]
    for reason,table in [('best_key',best_key),('best_family',best_family),('best_factory_deck',best_deck),('longest_family',longest)]:
        selections.extend(dict(reason=reason,group=k,**r) for k,r in sorted(table.items()))
    selections.extend(dict(reason='complete_valid',group=r['id'],**r) for r in complete)
    seen=set();reading=[]
    for r in selections:
        if r['text'] not in seen:seen.add(r['text']);reading.append(r)
    save('generated/READING.json',reading)
    def display(text):
        return re.sub('\ufffd{2,}',lambda m:f'<UNKNOWN x{len(m.group())}>',text)
    (GEN/'READING.txt').write_text('\n\n'.join(
        f"{i+1}. {r['reason']} {r['group']} {r['id']} {r['message']} {r['family']} {r['frame']} {r['alphabet']} {r['palette']} longest={r['longest']}\n{display(r['text'])}"
        for i,r in enumerate(reading))+'\n',encoding='utf8',newline='\n')
    save('PAIR_ROWS.json',dict(pairs={k:dict(v) for k,v in sorted(pairs.items())}))
    pairtext=['| Literal key / family | Settings | Message trials | Complete valid | Longest valid run |',
              '| --- | ---: | ---: | ---: | ---: |']
    pairtext += [f"| {k} | {v['settings']} | {v['message_trials']} | {v['complete_valid_messages']} | {v['longest_valid_run']} |" for k,v in sorted(pairs.items())]
    (OUT/'PAIR_ROWS.md').write_text('\n'.join(pairtext)+'\n',encoding='utf8',newline='\n')
    position_probe(messages,decks)
    result=dict(completed_utc=utc(),elapsed_seconds=time.monotonic()-started,**totals,
        effective_settings=len(effective),exact_aliases=aliases,family_key_pairs=len(pairs),
        longest_valid_run=max(r['longest'] for r in longest.values()),selected_items=len(selections),distinct_reading_strings=len(reading),
        reading_status='PENDING_AGENT_INSPECTION',forbidden_pair_count_distribution=dict(Counter(str(v) for v in forbidden.values())),
        unknown_key_fits=0,original_key_recoveries=0,original_key_gate_credit=0)
    save('RESULT.json',result);print(json.dumps(result))


def manifest():
    files=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():
            b=p.read_bytes();files.append(dict(path=p.relative_to(OUT).as_posix(),bytes=len(b),sha256=sha(b)))
    save('MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),
        dependencies='Python3.12 standard library; named pure AST definitions from existing scripts. Public C++ source read, not imported by cipher runner.',
        regeneration=['Populate ignored generated/public with exact pinned URLs from SOURCES.json; verify git blobs.',
          'python -X utf8 scripts/purho_card_sources.py','python -X utf8 scripts/purho_card_magic.py prepare',
          'python -X utf8 scripts/purho_card_magic.py run','Read generated/READING.txt and record an inspection receipt.',
          'python -X utf8 scripts/purho_card_magic.py manifest'],
        preservation='Use a fresh copy/output location for regeneration; existing receipts and transcript are exclusive-create. No old campaign reruns.'))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['prepare','run','manifest'])
    a=p.parse_args();globals()[a.mode]()
