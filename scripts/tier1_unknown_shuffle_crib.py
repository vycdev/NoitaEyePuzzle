#!/usr/bin/env python3
"""87: universal crib identities for ANY common head-fixing GAK shuffle."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import itertools
import json
from math import gcd
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_unknown_shuffle_crib_20261016'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ',
             'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?']
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS = [98,102,117,101,136,123,118,119,113]
MASKS = [98,24,24,15,15,15,20,20,20]
EN = 'THESE ARE THE SECRETS OF THE WORLD THE EYES SEE THE LIGHT AND THE DARK THE WORDS ARE HIDDEN IN THE BOOK READ THEM AND REMEMBER THE WAY HOME '
FI = 'TÄMÄ ON MAAILMAN SALAISUUS SILMÄT NÄKEVÄT VALON JA PIMEYDEN SANAT OVAT KIRJASSA LUE NE JA MUISTA TIE KOTIIN '
DEADLINE = datetime(2026,10,16,16,15,tzinfo=timezone.utc)


def sha(raw): return hashlib.sha256(raw).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()


def save(name, value):
    path = OUT/name
    assert not path.exists(), path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())


def load(path, inputs):
    raw = (ROOT/path).read_bytes()
    assert sha(raw) == PINS[path], path
    inputs.append({'path':path,'bytes':len(raw),'SHA256':sha(raw)})
    return json.loads(raw)


def frame(cards, n=83):
    assert cards and all(0 <= c < n for c in cards)
    assert all(a != b for a,b in zip(cards,cards[1:]))
    inverse = list(range(n)); row = [None]
    for previous,current in zip(cards,cards[1:]):
        z = inverse[current]
        assert z != cards[0]
        row.append(z)
        inverse[previous],inverse[current] = inverse[current],inverse[previous]
    return row


def graph_from(edges, nodes, n):
    adjacency = {v:[] for v in nodes}
    for a,b,w in edges:
        adjacency[a].append((b,w)); adjacency[b].append((a,-w))
    offsets = {}; groups = {}; components = []
    for root in sorted(nodes):
        if root in offsets: continue
        index = len(components); offsets[root] = 0; stack = [root]; members = []; residual = 0
        while stack:
            a = stack.pop(); members.append(a); groups[a] = index
            for b,w in adjacency[a]:
                proposed = offsets[a]+w
                if b not in offsets:
                    offsets[b] = proposed; stack.append(b)
                else: residual = gcd(residual,proposed-offsets[b])
        cards = [v for v in members if v[0]=='X']
        letters = [v for v in members if v[0]=='R']
        lengths = []
        for length in range(1,n):
            if residual and residual % length: continue
            if len({offsets[v]%length for v in cards}) != len(cards): continue
            if len({offsets[v]%length for v in letters}) != len(letters): continue
            lengths.append(length)
        components.append({'root':root,'loop_gcd':abs(residual),'allowed_lengths':lengths,
                           'nodes':[{'node':v,'offset':offsets[v]} for v in sorted(members)],
                           'card_nodes':len(cards),'letter_nodes':len(letters)})
    return {'status':'ORBIT_COMPATIBLE_RELAXATION' if all(c['allowed_lengths'] for c in components) else 'NO_ALLOWED_ORBIT_LENGTH',
            'offsets':offsets,'groups':groups,'components':components,'edge_count':len(edges)}


def analyze(cards, source, n=83):
    assert len(cards) >= len(source) and source
    row = frame(cards,n); nodes = {('R',ch) for ch in source}; edges = []
    for index,ch in enumerate(source[1:],1):
        node = ('X',row[index]); nodes.add(node)
        edges.append((('R',ch),node,index-1))
    return graph_from(edges,nodes,n)


def predict(cards, source, graph, n=83):
    assert graph['status']=='ORBIT_COMPATIBLE_RELAXATION'
    row = frame(cards,n); array = [source[0]]
    for index,z in enumerate(row[1:],1):
        node = ('X',z); answer = []
        if node in graph['groups']:
            component = graph['groups'][node]
            lengths = graph['components'][component]['allowed_lengths']
            required = graph['offsets'][node]-(index-1)
            for ch in sorted(set(source)):
                letter = ('R',ch)
                if graph['groups'][letter] != component: continue
                delta = required-graph['offsets'][letter]
                if all(delta % length == 0 for length in lengths): answer.append(ch)
        assert len(answer)<=1
        array.append(answer[0] if answer else None)
    return array


def compact(graph):
    return {k:v for k,v in graph.items() if k not in ('groups','offsets')}


def spans(arrays):
    result = []
    for m,array in enumerate(arrays):
        start = None
        for t in range(MASKS[m],len(array)+1):
            ch = array[t] if t<len(array) else None
            if ch is not None and start is None: start=t
            elif ch is None and start is not None:
                result.append({'message':NAMES[m],'start_c':start+1,'end_c':t,'text':''.join(array[start:t])})
                start=None
    return result


def encrypt(text, initial, actions, q):
    deck = list(initial); cards=[]
    for ch in text:
        j=actions[ch]; assert 0<j<len(deck)
        cards.append(deck[j]); deck[0],deck[j]=deck[j],deck[0]
        deck=[deck[p] for p in q]
    return cards


def decrypt(cards,initial,actions,q):
    reverse={v:k for k,v in actions.items()}; deck=list(initial); text=[]
    for c in cards:
        j=deck.index(c); text.append(reverse[j]); deck[0],deck[j]=deck[j],deck[0]
        deck=[deck[p] for p in q]
    return ''.join(text)


def power(q,x,k):
    cycle=[x]; y=q[x]
    while y!=x: cycle.append(y); y=q[y]
    return cycle[k%len(cycle)],len(cycle)


def truth_checks(graph,cards,text,initial,actions,q):
    assert graph['status']=='ORBIT_COMPATIBLE_RELAXATION'
    deck=list(initial); j=actions[text[0]]; deck[0],deck[j]=deck[j],deck[0]
    deck=[deck[p] for p in q]; positions={c:i for i,c in enumerate(deck)}
    node_position=lambda v: positions[v[1]] if v[0]=='X' else actions[v[1]]
    row=frame(cards,len(q)); count=0
    for index,z in enumerate(row[1:],1):
        assert positions[z]==power(q,actions[text[index]],index-1)[0]; count+=1
    for component in graph['components']:
        root=tuple(component['root']); root_position=node_position(root)
        _,length=power(q,root_position,0)
        assert length in component['allowed_lengths']
        for entry in component['nodes']:
            v=tuple(entry['node'])
            assert node_position(v)==power(q,root_position,entry['offset'])[0]; count+=1
    return count


def form_of(src):
    forms={r['format'] for r in src['origins']}; assert len(forms)==1 and forms<={'L','S'}
    return next(iter(forms))


def normalized(text,alphabet,form):
    keep=set(alphabet)&set('ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'+(' ' if form=='S' else ''))
    return ''.join(c for c in unicodedata.normalize('NFC',text).upper() if c in keep)


def control_texts(src,alphabet,fi):
    form=form_of(src); prefix=src['text']; assert normalized(prefix,alphabet,form)==prefix and len(prefix)==98
    prose=normalized(FI if fi else EN,alphabet,form)
    group=normalized(prefix[:15]+'SALAINEN',alphabet,form); texts=[]
    for m,n in enumerate(LENGTHS):
        if m==0: text=prefix
        else:
            first=prefix[:24] if m in (1,2) else group[:20] if m>=6 else prefix[:15]
            at=m*13%len(prose); tail=prose[at:]+prose[:at]; text=(first+tail*8)[:n]
        assert len(text)==n and normalized(text,alphabet,form)==text; texts.append(text)
    return texts


def controls():
    assert datetime.now(timezone.utc)<DEADLINE
    started=time.monotonic(); inputs=[]; sources=load(PACK,inputs)
    generated=OUT/'generated'; generated.mkdir(parents=True,exist_ok=True)
    snapshot=generated/'EXECUTED_SOURCE.py'; assert not snapshot.exists(); snapshot.write_bytes(Path(__file__).read_bytes())
    rows=[]; good=events=identities=known=0
    for index,(seed,alphabet,src) in enumerate(zip(range(87300,87304),ALPHABETS,sources[:4],strict=True)):
        rng=random.Random(seed); deck=list(range(83)); rng.shuffle(deck)
        tail=list(range(1,83)); rng.shuffle(tail); q=[0]+tail
        actions=dict(zip(alphabet,rng.sample(range(1,83),len(alphabet)),strict=True))
        texts=control_texts(src,alphabet,index%2==1)
        streams=[encrypt(text,deck,actions,q) for text in texts]
        graph=analyze(streams[0],src['text']); arrays=[]
        for cards,text in zip(streams,texts,strict=True):
            assert decrypt(cards,deck,actions,q)==text and encrypt(text,deck,actions,q)==cards
            array=predict(cards,src['text'],graph)
            assert all(c is None or c==text[t] for t,c in enumerate(array))
            identities+=truth_checks(graph,cards,text,deck,actions,q)
            known+=sum(c is not None for c in array); events+=len(text); arrays.append(array)
        assert ''.join(arrays[0])==src['text']
        fragments=spans(arrays); novel=sum(len(r['text']) for r in fragments)
        longest=max((len(r['text']) for r in fragments),default=0)
        passed=novel>=24 and longest>=12; good+=passed
        rows.append({'seed':seed,'source':src['id'],'alphabet':alphabet,'global_format':form_of(src),
                     'correct_novel_characters':novel,'longest_novel_span':longest,'usefulness_pass':passed,
                     'known_source_characters':len(set(src['text'])),'components':compact(graph)['components']})
        assert time.monotonic()-started<120
    # Exhaust all small head-preserving bases and reset decks, two action letters.
    tiny=0
    for n in (3,4):
        for deck in itertools.permutations(range(n)):
            for tail in itertools.permutations(range(1,n)):
                q=(0,)+tail
                for cuts in itertools.permutations(range(1,n),2):
                    actions=dict(zip('AB',cuts)); text='ABBAABABBA'
                    cards=encrypt(text,deck,actions,q)
                    for width in (1,3,6):
                        graph=analyze(cards,text[:width],n); array=predict(cards,text[:width],graph,n)
                        assert all(c is None or c==text[t] for t,c in enumerate(array))
                        truth_checks(graph,cards,text,deck,actions,q); tiny+=1
        assert time.monotonic()-started<120
    # One component with gcd1 cannot contain two distinct card coordinates.
    a=('X',1); b=('X',2); r=('R','A')
    bad=graph_from([(r,a,0),(r,b,1),(a,b,0)],{a,b,r},5)
    assert bad['status']=='NO_ALLOWED_ORBIT_LENGTH'
    # No-loop domains stay broad, without assigning phase/cycle length.
    free=graph_from([(r,a,0)],{r,a},5)
    assert free['components'][0]['allowed_lengths']==[1,2,3,4]
    c=('R','B'); bad2=graph_from([(r,a,0),(c,a,0)],{r,c,a},5)
    assert bad2['status']=='NO_ALLOWED_ORBIT_LENGTH'
    status='PASS' if good>=3 else 'STOP_USEFULNESS_GATE'
    save('CONTROL.json',{'status':status,'timestamp':now(),'elapsed_seconds':time.monotonic()-started,
                         'inputs':inputs,'controls':rows,'full_given_key_reencrypted_events':events,
                         'rotating_frame_and_component_identity_checks':identities,'correct_known_or_inferred_positions':known,
                         'exhaustive_small_key_prefix_cases':tiny,'negative_and_free_domain_toys':3,
                         'usefulness_passes':good,'required_passes':3,'Eye_payload_accesses':0,
                         'blind_full_key_recovery_credit':0,'SIGNAL':False})
    save('PREPARE.json',{'status':status,'source_SHA256':sha(Path(__file__).read_bytes()),'timestamp':now()})
    if status!='PASS':
        save('RESULT.json',{'status':status,'timestamp':now(),'Eye_payload_accesses':0,'actual_source_trials':0,
                            'full_keys':0,'Eye_reading_spans':0,'SIGNAL':False})
    print(json.dumps({'status':status,'usefulness_passes':good,'controls':[{k:v for k,v in r.items() if k!='components'} for r in rows],
                      'events':events,'identity_checks':identities,'tiny_cases':tiny},ensure_ascii=False))


def null_messages(seed):
    rng=random.Random(seed); header=[66]
    while len(header)<15: header.append(rng.choice([c for c in range(83) if c!=header[-1]]))
    def extend(prefix,n):
        out=list(prefix)
        while len(out)<n: out.append(rng.choice([c for c in range(83) if c!=out[-1]]))
        return out
    shared_a=extend(header,24); shared_b=extend(header,20)
    return [extend(shared_a if m<3 else shared_b if m>=6 else header,n) for m,n in enumerate(LENGTHS)]


def actual():
    assert datetime.now(timezone.utc)<DEADLINE
    prep=json.loads((OUT/'PREPARE.json').read_bytes()); assert prep['status']=='PASS'
    assert prep['source_SHA256']==sha(Path(__file__).read_bytes())
    assert (OUT/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
    started=time.monotonic(); inputs=[]; sources=load(PACK,inputs)
    packet=load(WIRE,inputs)['messages']; streams=[packet[name]['values'][1:] for name in NAMES]
    assert list(map(len,streams))==LENGTHS and len({c[0] for c in streams})==1
    assert streams[0][:24]==streams[1][:24]==streams[2][:24]
    assert streams[6][:20]==streams[7][:20]==streams[8][:20]
    rows=[]; projections=[]; readings=[]
    corpora=[('EYE',streams)]+[(f'N{i}',null_messages(87380+i)) for i in range(4)]
    for label,corpus in corpora:
        for source in sources:
            aliases=[a for a in ALPHABETS if set(source['text'])<=set(a)]
            assert aliases and len(source['text'])==98
            graph=analyze(corpus[0],source['text']); row={'corpus':label,'source':source['id'],
                  'membership_aliases':aliases,**compact(graph)}
            if graph['status']=='ORBIT_COMPATIBLE_RELAXATION':
                arrays=[predict(c,source['text'],graph) for c in corpus]
                assert ''.join(arrays[0])==source['text']
                assert arrays[1][:24]==arrays[2][:24]==list(source['text'][:24])
                fragments=spans(arrays)
                row.update(novel_characters=sum(len(s['text']) for s in fragments),
                           longest_novel_span=max((len(s['text']) for s in fragments),default=0))
                projections.append({'corpus':label,'source':source['id'],'arrays':arrays})
                readings.extend({'corpus':label,'source':source['id'],**r} for r in fragments)
            rows.append(row); assert time.monotonic()-started<120
    save('SOURCE_TRIALS.json',rows); save('READING_SPANS.json',readings)
    p=OUT/'generated/PROJECTIONS.json.gz'; assert not p.exists()
    p.write_bytes(gzip.compress(json.dumps(projections,ensure_ascii=False).encode(),mtime=0))
    save('RESULT.json',{'status':'COMPLETED_SOURCE_MENU','timestamp':now(),'elapsed_seconds':time.monotonic()-started,
                        'inputs':inputs,'actual_source_trials':len(sources),'null_source_trials':4*len(sources),
                        'status_counts':{c:dict(Counter(r['status'] for r in rows if r['corpus']==c)) for c,_ in corpora},
                        'reading_spans':len(readings),'full_keys':0,'complete_plaintext_reencryption_credit':0,'SIGNAL':False})
    print((OUT/'RESULT.json').read_text(encoding='utf-8'))


def manifest():
    generated=OUT/'generated'; paths=sorted(p for p in OUT.iterdir() if p.is_file() and p.name!='MANIFEST.json')
    paths+=sorted(p for p in generated.iterdir() if p.is_file())
    paths+=[Path(__file__),ROOT/'notes/UNKNOWN_SHUFFLE_CRIB_PREFLIGHT_20261016.md']
    records=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'SHA256':sha(p.read_bytes())} for p in paths]
    save('MANIFEST.json',{'files':records,'dependencies':'Python standard library only',
                          'regeneration':'In a new empty output directory, run controls; actual ONLY on PASS; then manifest. Historical local deadline must be retained as a recorded stop, not silently extended.',
                          'controls_seeds':list(range(87300,87304)),'null_seeds':list(range(87380,87384)),
                          'answers_and_bulk_ignored':True})
    print(json.dumps({'manifest_files':len(records),'bytes':sum(r['bytes'] for r in records)}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['controls','actual','manifest'])
    globals()[parser.parse_args().mode]()
