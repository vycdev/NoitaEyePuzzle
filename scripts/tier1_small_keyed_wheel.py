#!/usr/bin/env python3
"""80: known word-conjugated additive wheel, universal common clock-key gate."""
import argparse
import ast
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/tier1_small_keyed_wheel_20261016'
CORE='scripts/tier1_lore_fixedhold3.py'
WIRE='data/derived/messages.json'
PINS={CORE:'997f5a3554dd20d627867dc9556874e3c58688106b5f721d732111631e318ea3',
      WIRE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
           'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?']
FI29='ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
COLUMNS=list(range(17,99))
DEADLINE=datetime(2026,10,16,15,0,tzinfo=timezone.utc)


def sha(raw): return hashlib.sha256(raw).hexdigest()
def save(name,value):
    path=OUT/name; assert not path.exists(),path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
def load(path,inputs):
    raw=(ROOT/path).read_bytes(); assert sha(raw)==PINS[path],path
    inputs.append({'path':path,'bytes':len(raw),'SHA256':sha(raw)})
    return raw
def books(inputs):
    tree=ast.parse(load(CORE,inputs).decode()); env={'hashlib':hashlib,'json':json,'unicodedata':unicodedata}
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='WORDS')
    env['WORDS']=ast.literal_eval(node.value)
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'sha','books'}]
    assert {n.name for n in nodes}=={'sha','books'}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),CORE+':pure80','exec'),env)
    return env['books']()
def arc(values):
    values=sorted(set(values)); assert values and all(0<=v<83 for v in values)
    gaps=[b-a for a,b in zip(values,values[1:]+[values[0]+83])]
    gap=max(gaps); where=gaps.index(gap); start=values[(where+1)%len(values)]
    width=84-gap
    assert all((v-start)%83<width for v in values)
    return {'width':width,'start':start,'maximum_empty_gap':gap,'unique_values':values}
def exhaustive_arc(values):
    return min(1+max((v-start)%83 for v in values) for start in range(83))
def encode(plain,book,key,initial,materialized=False):
    state=initial; cards=[]; states=[]; current=book[state]
    for t,p in enumerate(plain):
        distance=1+p+key[t]
        assert 1<=distance<=82
        if materialized:
            at=book.index(current); rotated=book[at+1:]+book[:at+1]
            current=rotated[distance-1]; state=book.index(current)
        else: state=(state+distance)%83; current=book[state]
        cards.append(current); states.append(state)
    return cards,states
def controls():
    assert datetime.now(timezone.utc)<DEADLINE
    checks=0
    for a in range(83):
        for b in range(a,83):
            result=arc([a,b]); assert result['width']==exhaustive_arc([a,b]); checks+=1
    assert arc([0,82])['width']==2 and arc([0,41])['width']==42
    assert arc(list(range(83)))['width']==83
    rows=[]; events=intervals=0
    for seed,alphabet in zip(range(80300,80304),ALPHABETS,strict=True):
        rng=random.Random(seed); book=list(range(83)); rng.shuffle(book)
        inverse=[book.index(c) for c in range(83)]; n=len(alphabet); initial=rng.randrange(83)
        key=[rng.randrange(83-n) for _ in range(max(LENGTHS))]
        plain=[[rng.randrange(n) for _ in range(length)] for length in LENGTHS]
        for i in range(1,9): plain[i][:15]=plain[0][:15]
        for i in (1,2): plain[i][:24]=plain[0][:24]
        for i in (7,8): plain[i][:20]=plain[6][:20]
        streams=[]
        for values in plain:
            cards,states=encode(values,book,key,initial)
            other,other_states=encode(values,book,key,initial,True)
            assert cards==other and states==other_states
            previous=initial; decoded=[]
            for t,c in enumerate(cards):
                p=(inverse[c]-previous-1-key[t])%83; assert p<n
                decoded.append(p); previous=inverse[c]
            assert decoded==values and encode(decoded,book,key,initial)[0]==cards
            assert all(a!=b for a,b in zip(cards,cards[1:])); events+=len(values)
            streams.append(cards)
        for t in COLUMNS:
            deltas=[(inverse[cards[t-1]]-inverse[cards[t-2]])%83 for cards in streams]
            result=arc(deltas); assert result['width']==exhaustive_arc(deltas)<=n
            assert all((d-1-key[t-1])%83==plain[m][t-1] for m,d in enumerate(deltas)); intervals+=1
        # Independent per-message initial offsets do not change any coordinate differences.
        shifted=[encode(v,book,key,(initial+i+1)%83)[0] for i,v in enumerate(plain)]
        for i in range(9):
            assert all((inverse[a]-inverse[b])%83==(inverse[c]-inverse[d])%83
                       for a,b,c,d in zip(shifted[i][1:],shifted[i],streams[i][1:],streams[i]))
        rows.append({'seed':seed,'alphabet':alphabet,'status':'PASS','events':sum(LENGTHS),
                     'columns':len(COLUMNS),'independent_initial_offsets':9})
    generated=OUT/'generated'; generated.mkdir(parents=True,exist_ok=True)
    snapshot=generated/'EXECUTED_SOURCE.py'; assert not snapshot.exists(); snapshot.write_bytes(Path(__file__).read_bytes())
    save('CONTROL.json',{'status':'PASS','timestamp':datetime.now(timezone.utc).isoformat(),'controls':rows,
                         'singleton_pair_checks':checks,'boundary_full_set_checks':3,
                         'literal_numeric_roundtrip_events':events,'column_interval_checks':intervals,
                         'independent_initial_offset_streams':36,'Eye_payload_accesses':0,'blind_key_recovery_credit':0})
    save('PREPARE.json',{'status':'PASS','source_SHA256':sha(Path(__file__).read_bytes()),'actual_cap_seconds':60})
    print((OUT/'CONTROL.json').read_text(encoding='utf-8'))
def ready():
    prep=json.loads((OUT/'PREPARE.json').read_bytes()); assert prep['status']=='PASS'
    assert prep['source_SHA256']==sha(Path(__file__).read_bytes())
    assert (OUT/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
def direct_trial(key,streams):
    # Only used if the stronger universal-clock gate permits this fixed output book.
    book=key['deck']; inverse=[book.index(c) for c in range(83)]
    mask=[FI29.index(c) for c in key['word']]; records=[]
    for alphabet in ALPHABETS:
        n=len(alphabet); suffixes=[]; invalid=[]
        for cards in streams:
            values=[]; bad=None
            for t in range(1,len(cards)):
                p=(inverse[cards[t]]-inverse[cards[t-1]]-1-mask[t%len(mask)])%83
                if p>=n: bad=t+1; break
                values.append(p)
            suffixes.append(values); invalid.append(bad)
            if bad is not None: break
        if any(b is not None for b in invalid):
            records.append({'key':key['id'],'alphabet_size':n,'status':'INVALID_DENSE_RANK',
                            'first_invalid_c':invalid[-1],'diagnostic_suffix':''.join(alphabet[p] for p in suffixes[-1])})
            continue
        for p0 in range(n):
            initial=(inverse[streams[0][0]]-1-p0-mask[0])%83
            texts=[]
            for cards,tail in zip(streams,suffixes,strict=True):
                values=[(inverse[cards[0]]-initial-1-mask[0])%83]+tail
                assert all(p<n for p in values)
                expanded=[mask[t%len(mask)] for t in range(len(values))]
                assert encode(values,book,expanded,initial)[0]==cards
                texts.append(''.join(alphabet[p] for p in values))
            records.append({'key':key['id'],'alphabet_size':n,'status':'COMPLETE_VALID_NUMERIC_KEY',
                            'initial':initial,'texts':texts,'plaintext_reencrypted_messages':9})
    return records
def actual():
    assert datetime.now(timezone.utc)<DEADLINE; ready()
    inputs=[]; keys=books(inputs); packet=json.loads(load(WIRE,inputs))['messages']
    streams=[packet[name]['values'][1:] for name in NAMES]; assert list(map(len,streams))==LENGTHS
    start=time.monotonic(); results=[]; trials=[]
    for key in keys:
        inverse=[key['deck'].index(c) for c in range(83)]; columns=[]
        for t in COLUMNS:
            deltas=[(inverse[c[t-1]]-inverse[c[t-2]])%83 for c in streams]
            columns.append({'at_c':t,'message_deltas':deltas,**arc(deltas)})
        peak=max(columns,key=lambda c:c['width'])
        results.append({'key':key['id'],'word':key['word'],'deck_SHA256':key['deck_SHA256'],
                        'columns':columns,'maximum_required_interval':peak['width'],
                        'first_maximum_c':peak['at_c'],'status':'ALL_SHARED_CLOCK_KEYS_FAIL' if peak['width']>34 else 'INTERVAL_COMPATIBILITY_ONLY'})
        if peak['width']<=34: trials.extend(direct_trial(key,streams))
        assert time.monotonic()-start<60
    save('INTERVALS.json',results); save('LITERAL_TRIALS.json',trials)
    empty=OUT/'generated/READING_ITEMS.json.gz'; assert not empty.exists()
    empty.write_bytes(gzip.compress(json.dumps(trials,ensure_ascii=False).encode(),mtime=0))
    save('RESULT.json',{'status':'ALL_EIGHT_BOOKS_FAIL_ANY_SHARED_CLOCK_KEY' if all(r['maximum_required_interval']>34 for r in results) else 'CHECK_LITERAL_TRIALS',
                        'timestamp':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,'inputs':inputs,
                        'literal_output_books':8,'messages':9,'body_columns_per_book':len(COLUMNS),
                        'maximum_required_intervals':[r['maximum_required_interval'] for r in results],
                        'literal_mask_inventory_records':len(trials),'plaintext_reading_arrays':sum(len(r.get('texts',[])) for r in trials),
                        'fitted_solver_runs':0,'SIGNAL':False,'no_holdout_claim':True})
    print((OUT/'RESULT.json').read_text(encoding='utf-8'))
def check():
    ready(); inputs=[]; keys=books(inputs); packet=json.loads(load(WIRE,inputs))['messages']
    streams=[packet[name]['values'][1:] for name in NAMES]
    results=json.loads((OUT/'INTERVALS.json').read_bytes()); checked=0
    for key,row in zip(keys,results,strict=True):
        coordinates={card:i for i,card in enumerate(key['deck'])}; widths=[]
        for record in row['columns']:
            t=record['at_c']; deltas=[(coordinates[c[t-1]]-coordinates[c[t-2]])%83 for c in streams]
            assert deltas==record['message_deltas']
            width=exhaustive_arc(deltas); assert width==record['width']; widths.append(width); checked+=1
            assert all((d-record['start'])%83<width for d in deltas)
        assert max(widths)==row['maximum_required_interval']>34
        assert COLUMNS[widths.index(max(widths))]==row['first_maximum_c']
    save('ROOT_CHECK.json',{'status':'PASS','source_SHA256':sha(Path(__file__).read_bytes()),
                            'independent_83_start_interval_checks':checked,'coordinate_differences_checked':9*checked,
                            'fixed_book_all_clock_key_certificates':8,'new_key_or_source_trials':0})
    print((OUT/'ROOT_CHECK.json').read_text())


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=('controls','actual','check'))
    {'controls':controls,'actual':actual,'check':check}[parser.parse_args().mode]()
