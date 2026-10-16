#!/usr/bin/env python3
"""79: separately declared GLOBAL L/S law, unchanged fixed-D/Q3 cipher."""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/tier1_global_format_fixedhold3_20261016'
CORE='scripts/tier1_lore_fixedhold3.py'
PACK='results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE='data/derived/messages.json'
PINS={CORE:'997f5a3554dd20d627867dc9556874e3c58688106b5f721d732111631e318ea3',
      PACK:'d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
      WIRE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
DEADLINE=datetime(2026,10,16,14,50,tzinfo=timezone.utc)


def digest(raw): return hashlib.sha256(raw).hexdigest()
def save(name,value):
    path=OUT/name; assert not path.exists(),path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
def load(path,inputs):
    raw=(ROOT/path).read_bytes(); assert digest(raw)==PINS[path],path
    inputs.append({'path':path,'bytes':len(raw),'SHA256':digest(raw)})
    return raw
def library(inputs):
    raw=load(CORE,inputs); tree=ast.parse(raw.decode())
    functions={'sha','cycle_lengths','books','encrypt','trace','learn','spans'}
    constants={'WORDS','ALPHABETS','NAMES','LENGTHS','MASKS','EN','FI'}
    env={'hashlib':hashlib,'json':json,'unicodedata':unicodedata,'Q':[3*i%83 for i in range(83)]}
    for node in tree.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in constants:
            env[node.targets[0].id]=ast.literal_eval(node.value)
    assert constants<=set(env)
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in functions]
    assert {n.name for n in nodes}==functions
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),CORE+':pure79','exec'),env)
    assert env['cycle_lengths']()==[1,41,41]
    return env
def allowed(alphabet,form):
    assert form in ('L','S')
    letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'
    return ''.join(ch for ch in alphabet if ch in letters or (form=='S' and ch==' '))
def normalize(text,alphabet,form):
    keep=set(allowed(alphabet,form))
    return ''.join(ch for ch in unicodedata.normalize('NFC',text).upper() if ch in keep)
def form_of(source):
    forms={r['format'] for r in source['origins']}; assert len(forms)==1 and forms<={'L','S'}
    return next(iter(forms))
def texts_for(source,alphabet,fi,lib):
    form=form_of(source); prefix=source['text']
    assert normalize(prefix,alphabet,form)==prefix and len(prefix)==98
    prose=normalize(lib['FI'] if fi else lib['EN'],alphabet,form)
    group=normalize(prefix[:15]+'SALAINEN',alphabet,form)
    texts=[]
    for m,n in enumerate(lib['LENGTHS']):
        if m==0: text=prefix
        else:
            first=prefix[:24] if m in (1,2) else group[:20] if m>=6 else prefix[:15]
            at=m*13%len(prose); tail=prose[at:]+prose[:at]
            text=(first+tail*8)[:n]
        assert len(text)==n and normalize(text,alphabet,form)==text; texts.append(text)
    return texts
def prepare():
    assert datetime.now(timezone.utc)<DEADLINE
    inputs=[]; lib=library(inputs); sources=json.loads(load(PACK,inputs)); controls=[]; useful=events=coverage=0
    assert [form_of(s) for s in sources[:4]]==['L','S','L','S']
    for index,(seed,alphabet,src) in enumerate(zip(range(79300,79304),lib['ALPHABETS'],sources[:4],strict=True)):
        rng=random.Random(seed); deck=list(range(83)); rng.shuffle(deck)
        actions=dict(zip(alphabet,rng.sample(range(1,83),len(alphabet)),strict=True))
        texts=texts_for(src,alphabet,index%2==1,lib); traces=[]
        for text in texts:
            cards=lib['encrypt'](text,deck,actions); result=lib['trace'](cards,deck,True)
            assert result['status']=='COMPLETE' and result['cuts']==[actions[ch] for ch in text]
            inverse={j:ch for ch,j in actions.items()}; decoded=''.join(inverse[j] for j in result['cuts'])
            assert decoded==text and lib['encrypt'](decoded,deck,actions)==cards
            assert all(a!=b for a,b in zip(cards,cards[1:])); events+=len(text); traces.append(result['cuts'])
        mapping=lib['learn'](traces[0],src['text']); assert mapping['status']=='PARTIAL_MEANING_TABLE'
        arrays=[[mapping['cut_char'].get(j) for j in trace] for trace in traces]
        assert all(ch is None or ch==texts[m][t] for m,array in enumerate(arrays) for t,ch in enumerate(array))
        fragments=lib['spans'](arrays); count=sum(len(s['text']) for s in fragments)
        longest=max((len(s['text']) for s in fragments),default=0); passed=count>=24 and longest>=12; useful+=passed
        active=allowed(alphabet,form_of(src)); text=''.join(rng.choice(active) for _ in range(20000))
        cards=lib['encrypt'](text,deck,actions); test=lib['trace'](cards,deck,True)
        assert test['status']=='COMPLETE' and test['cuts']==[actions[ch] for ch in text]
        assert len(set(cards))==83 and all(a!=b for a,b in zip(cards,cards[1:])); coverage+=len(text)
        controls.append({'seed':seed,'source':src['id'],'global_format':form_of(src),'membership':alphabet,
                         'globally_permitted_characters':active,'effective_size':len(active),'status':'PASS',
                         'known_meanings':len(mapping['cut_char']),'correct_novel_characters':count,
                         'longest_novel_span':longest,'usefulness_pass':passed,'coverage_labels':83})
    assert lib['trace']([0],list(range(83)))['status']=='INVALID_HOLD'
    assert lib['learn']([1,1],'AB')['status']=='CUT_TWO_LETTERS'
    assert lib['learn']([1,2],'AA')['status']=='LETTER_TWO_CUTS'
    generated=OUT/'generated'; generated.mkdir(parents=True,exist_ok=True)
    snapshot=generated/'EXECUTED_SOURCE.py'; assert not snapshot.exists(); snapshot.write_bytes(Path(__file__).read_bytes())
    save('PUBLIC_BOOKS.json',lib['books']())
    status='PASS' if useful>=3 else 'STOP_USEFULNESS_GATE'
    save('CONTROL.json',{'status':status,'timestamp':datetime.now(timezone.utc).isoformat(),'inputs':inputs,
                         'controls':controls,'full_given_key_reencrypted_events':events,
                         'independent_coverage_state_events':coverage,'usefulness_passes':useful,'required_passes':3,
                         'negative_toys':3,'adaptive_hypothesis_not_blind_validation':True,
                         'original78_verdict_unchanged':True,'blind_full_key_recovery_credit':0,'Eye_payload_accesses':0})
    save('PREPARE.json',{'status':status,'source_SHA256':digest(Path(__file__).read_bytes()),
                         'books_SHA256':digest((OUT/'PUBLIC_BOOKS.json').read_bytes()),'actual_cap_seconds':120})
    print((OUT/'CONTROL.json').read_text(encoding='utf-8'))
def ready():
    prep=json.loads((OUT/'PREPARE.json').read_bytes()); assert prep['status']=='PASS'
    assert prep['source_SHA256']==digest(Path(__file__).read_bytes())
    assert (OUT/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
    raw=(OUT/'PUBLIC_BOOKS.json').read_bytes(); assert digest(raw)==prep['books_SHA256']
    return json.loads(raw)
def actual():
    assert datetime.now(timezone.utc)<DEADLINE
    keys=ready(); inputs=[]; lib=library(inputs); packet=json.loads(load(WIRE,inputs))['messages']
    first=packet['east1']['values'][1:]; assert len(first)==98
    start=time.monotonic(); trials=[]; readings=[]; projections=[]; sources=None; others=source_checks=0
    for key in keys:
        item=lib['trace'](first,key['deck']); row={'key':key['id'],'word':key['word'],'E1':item}
        if item['status']=='COMPLETE' and item['support']<=30:
            traces=[item['cuts']]; valid=True
            for name in lib['NAMES'][1:]:
                later=lib['trace'](packet[name]['values'][1:],key['deck']); others+=1
                if later['status']!='COMPLETE': valid=False; break
                traces.append(later['cuts'])
            if valid:
                union=len(set(j for trace in traces for j in trace)); row['union_support']=union
                if union<=30:
                    assert traces[0][:24]==traces[1][:24]==traces[2][:24]
                    assert traces[6][:20]==traces[7][:20]==traces[8][:20]
                    if sources is None: sources=json.loads(load(PACK,inputs))
                    row['source_status_counts']=Counter()
                    for src in sources:
                        form=form_of(src)
                        members=[i for i,a in enumerate(lib['ALPHABETS']) if union<=len(allowed(a,form)) and normalize(src['text'],a,form)==src['text']]
                        if not members: continue
                        mapping=lib['learn'](traces[0],src['text']); source_checks+=1
                        row['source_status_counts'][mapping['status']]+=1
                        if mapping['status']=='PARTIAL_MEANING_TABLE':
                            arrays=[[mapping['cut_char'].get(j) for j in trace] for trace in traces]
                            projections.append({'key':key['id'],'source':src['id'],'global_format':form,
                                                'membership_aliases':members,'mapping':mapping,'arrays':arrays})
                            readings.extend({'key':key['id'],'source':src['id'],**s} for s in lib['spans'](arrays))
        trials.append(row); assert time.monotonic()-start<120
    save('TRIALS.json',trials); save('READING_SPANS.json',readings)
    bulk=OUT/'generated/MEANING_PROJECTIONS.json.gz'; assert not bulk.exists()
    bulk.write_bytes(gzip.compress(json.dumps(projections,ensure_ascii=False).encode(),mtime=0))
    save('RESULT.json',{'status':'NO_GLOBAL_FORMAT_BOOK' if all(r['E1'].get('support',83)>30 or r['E1']['status']!='COMPLETE' for r in trials) else 'CHECK_SOURCE_RESULTS',
                        'timestamp':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,
                        'inputs':inputs,'literal_books':len(trials),'E1_cut_supports':[r['E1'].get('support') for r in trials],
                        'maximum_global_format_size':30,'other_message_trajectories':others,'actual_source_trials':source_checks,
                        'meaning_tables':len(projections),'reading_spans':len(readings),'fitted_solver_runs':0,
                        'full_key_plaintext_reencryption_credit':0,'original78_verdict_unchanged':True,'SIGNAL':False})
    print((OUT/'RESULT.json').read_text(encoding='utf-8'))
def check():
    keys=ready(); inputs=[]; cards=json.loads(load(WIRE,inputs))['messages']['east1']['values'][1:]
    trials=json.loads((OUT/'TRIALS.json').read_bytes()); events=0
    for key,row in zip(keys,trials,strict=True):
        positions=[key['deck'].index(c) for c in range(83)]; cuts=[]
        for card in cards:
            j=positions[card]
            if j==0: break
            cuts.append(j); positions=[28*(j if p==0 else 0 if p==j else p)%83 for p in positions]; events+=1
        assert cuts==row['E1']['cuts'] and row['E1']['status']=='COMPLETE'
        assert len(set(cuts))==row['E1']['support']>30
    save('ROOT_CHECK.json',{'status':'PASS','source_SHA256':digest(Path(__file__).read_bytes()),
                            'independent_position_scatter_events':events,'support_certificates':len(trials),
                            'new_keys_or_source_trials':0,'original78_verdict_unchanged':True})
    print((OUT/'ROOT_CHECK.json').read_text())


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=('prepare','actual','check'))
    {'prepare':prepare,'actual':actual,'check':check}[parser.parse_args().mode]()
