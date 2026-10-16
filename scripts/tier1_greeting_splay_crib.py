"""51: exact greeting/node equality constraints, arbitrary initial splay labels."""
import argparse
import collections
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/tier1_greeting_splay_20261016'
BASE='scripts/tier1_small_splay_crib.py'
BASE_SHA='066d0e98ff185cf706b9b63808b35e16f711d750c5afb5663c3dbc875e48887f'
SOURCE='results/archive_greeting_source_20261016/generated/CRIB_HYPOTHESES.json'
SOURCE_SHA='ee97c322e2f73bc7476a0fb61a82e19c798f9b63e16f7454a149f9fedfa49e92'
SOURCE_RECEIPT='results/archive_greeting_source_20261016/SOURCE_RECEIPT.json'
SOURCE_RECEIPT_SHA='ce85d6eec043ce6b712fff88b34809a1b1bbfc7ff11f05e6f8e7c4a9db815b57'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
DEADLINE=dt.datetime(2026,10,16,9,45,tzinfo=dt.timezone.utc)
GLOBAL_DEADLINE=dt.datetime(2026,10,17,5,46,59,tzinfo=dt.timezone.utc)


def sha(b):return hashlib.sha256(b).hexdigest()


def pin(path):
    b=path.read_bytes()
    return {'path':path.relative_to(ROOT).as_posix(),'bytes':len(b),'sha256':sha(b)}


def save(path,value):
    assert not path.exists(),'Preserve existing result'
    path.write_bytes((json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii'))


def emit(handle,value):
    handle.write(json.dumps(value,ensure_ascii=True,separators=(',',':'))+'\n')


def read_pin(path,wanted,inputs):
    b=(ROOT/path).read_bytes();assert sha(b)==wanted,path
    inputs.append(pin(ROOT/path));return b


def check_clock():
    assert dt.datetime.now(dt.timezone.utc)<min(DEADLINE,GLOBAL_DEADLINE),'Research cap reached'


def helpers(inputs):
    read_pin(BASE,BASE_SHA,inputs)
    spec=importlib.util.spec_from_file_location('immutable49_tree_helpers_for51',ROOT/BASE)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    # The inspected main guard prevents prepare/actual execution; only pure extraction/encoder used.
    h=module.tree_helpers(inputs)
    return module,h


def source_rows(inputs):
    packet=json.loads(read_pin(SOURCE,SOURCE_SHA,inputs))
    read_pin(SOURCE_RECEIPT,SOURCE_RECEIPT_SHA,inputs)
    assert [r['id'] for r in packet['hypotheses']]==['GREETING_S','GREETING_L']
    assert [r['length'] for r in packet['hypotheses']]==[111,91]
    for r in packet['hypotheses']:
        assert sha(r['text'].encode())==r['UTF8_sha256']
    return packet['hypotheses']


def bind(nodes,cards):
    assert len(nodes)==len(cards)
    mapping={};inverse={};node_first={};card_first={}
    for t,(node,card) in enumerate(zip(nodes,cards)):
        if node in mapping and mapping[node]!=card:
            return None,{'type':'NODE_TWO_CARDS','event':t,'canonical_position':t+1,
                         'node':node,'card':card,'previous_card':mapping[node],
                         'previous_event':node_first[node]}
        if card in inverse and inverse[card]!=node:
            return None,{'type':'CARD_TWO_NODES','event':t,'canonical_position':t+1,
                         'node':node,'card':card,'previous_node':inverse[card],
                         'previous_event':card_first[card]}
        mapping[node]=card;inverse[card]=node
        node_first.setdefault(node,t);card_first.setdefault(card,t)
    return mapping,None


def decode_partial(wire,mapping,alphabet,offset,h):
    state=h.initial(list(range(83)));inverse={c:n for n,c in mapping.items()}
    text=[];stop=None
    for t,card in enumerate(wire):
        if card not in inverse:
            stop={'status':'UNKNOWN_INITIAL_CARD','event':t,'canonical_position':t+1,'card':card};break
        node=inverse[card];rank=h.preorder(state).index(node);q=rank-offset-1
        if rank==0 or not 0<=q<len(alphabet):
            stop={'status':'INVALID_KNOWN_CARD_RANK','event':t,'canonical_position':t+1,
                  'card':card,'rank':rank};break
        text.append(alphabet[q]);h.splay(state,node)
    return {'text':''.join(text),'stop':stop,'state':state,
            'later_unknown':max(0,len(wire)-len(text)-1) if stop else 0}


def replay(text,mapping,alphabet,offset,m,h):
    nodes,state,_=m.encode(text,h.initial(list(range(83))),alphabet,offset,h)
    assert all(n in mapping for n in nodes),'Never fill an unassigned initial card'
    return [mapping[n] for n in nodes],state


def controls(m,h,sources):
    result=[];events=0
    for i,((aid,alphabet),offset) in enumerate(zip(m.ALPHABETS.items(),(1,13,50,47))):
        known=sources[i%2]['text'][:98]
        labels=list(range(83));random.Random(51000+i).shuffle(labels)
        tail=(' THE EYE HIDES WORDS IN A FOREST ' if aid.startswith('EN')
              else ' SAMPO JA KALEVALA OVAT TARINOITA ')
        actual_wire,end,_=m.encode(known+tail,h.initial(labels),alphabet,offset,h,oracle=True)
        nodes,compiled,_=m.encode(known,h.initial(list(range(83))),alphabet,offset,h)
        mapping,bad=bind(nodes,actual_wire[:len(known)])
        assert bad is None and all(labels[n]==c for n,c in mapping.items())
        assert h.nested(compiled)==h.nested(m.encode(known,h.initial(labels),alphabet,offset,h)[1])
        decoded=decode_partial(actual_wire,mapping,alphabet,offset,h)
        assert (known+tail).startswith(decoded['text']) and len(decoded['text'])>=len(known)
        check_wire,check_end=replay(decoded['text'],mapping,alphabet,offset,m,h)
        assert check_wire==actual_wire[:len(check_wire)] and check_end==decoded['state']
        seen=set();duplicate=None
        for t,n in enumerate(nodes):
            if n in seen:duplicate=t;break
            seen.add(n)
        assert duplicate is not None
        corrupted=actual_wire[:len(known)];corrupted[duplicate]=(corrupted[duplicate]+1)%83
        assert bind(nodes,corrupted)[1] is not None
        firstnode=nodes[0];firstcard=mapping[firstnode]
        missing={n:c for n,c in mapping.items() if n!=firstnode}
        unknown=decode_partial(actual_wire,missing,alphabet,offset,h)
        assert unknown['text']=='' and unknown['stop']['status']=='UNKNOWN_INITIAL_CARD'
        wrong={0:firstcard}
        invalid=decode_partial(actual_wire,wrong,alphabet,offset,h)
        assert invalid['text']=='' and invalid['stop']['status']=='INVALID_KNOWN_CARD_RANK'
        events+=len(known)+len(tail)
        result.append({'alphabet':aid,'offset':offset,'crib_characters':len(known),
                       'forced_initial_cards':len(mapping),'unknown_cards':83-len(mapping),
                       'novel_tail_characters':len(decoded['text'])-len(known),
                       'true_partial_map_retained':True,'corruption_unknown_invalid_stops':True,
                       'ordinary_identified_prefix_reencrypt':True})
    return {'status':'PASS','cases':result,'tuple_pointer_event_comparisons':events,
            'blind_or_full_key_recovery_credit':0,'eye_access':0}


def prepare():
    check_clock();assert not OUT.exists(),'Fresh output required'
    OUT.mkdir();(OUT/'generated').mkdir()
    inputs=[];m,h=helpers(inputs);sources=source_rows(inputs)
    result=controls(m,h,sources)
    (OUT/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    save(OUT/'CONTROLS.json',result);save(OUT/'PREPARE_INPUTS.json',inputs)
    print(json.dumps(result,ensure_ascii=True))


def actual():
    check_clock();began=time.monotonic();inputs=[]
    assert Path(__file__).read_bytes()==(OUT/'generated/EXECUTED_SOURCE.py').read_bytes()
    assert json.loads((OUT/'CONTROLS.json').read_bytes())['status']=='PASS'
    assert not (OUT/'RESULT.json').exists(),'Preserve actual result'
    m,h=helpers(inputs);sources=source_rows(inputs)
    data=json.loads(read_pin(EYE,EYE_SHA,inputs))['messages']
    assert tuple(data)==NAMES
    wires={n:data[n]['values'][1:] for n in NAMES}
    assert len(wires['east1'])==98
    counts=collections.Counter();cache={};cases=[];packets={};all_maps=[]
    outputs=(OUT/'generated/OUTPUTS.jsonl').open('w',encoding='ascii',newline='\n')
    for source in sources:
        text=source['text'][:98];cards=wires['east1'][:len(text)]
        for aid,alphabet in m.ALPHABETS.items():
            assert all(c in alphabet for c in text)
            for offset in range(83-len(alphabet)):
                check_clock();assert time.monotonic()-began<300,'Actual cap; incomplete scope remains unknown'
                case=f"{source['id']}/{aid}/v{offset}";counts['logical_cases']+=1
                ranks=tuple(alphabet.index(c)+offset+1 for c in text)
                if ranks not in cache:
                    nodes,_,_=m.encode(text,h.initial(list(range(83))),alphabet,offset,h)
                    mapping,bad=bind(nodes,cards)
                    cache[ranks]={'trace_id':f'T{len(cache)+1:04d}','nodes':nodes,'mapping':mapping,'bad':bad}
                    counts['physical_compiled_traces']+=1
                else:counts['exact_rank_trace_aliases']+=1
                item=cache[ranks]
                row={'case':case,'source':source['id'],'alphabet':aid,'offset':offset,
                     'crib_characters':len(text),'trace_id':item['trace_id']}
                if item['bad']:
                    counts['crib_contradictions']+=1
                    cases.append({**row,'status':'CONTRADICTION','certificate':item['bad']});continue
                counts['crib_partial_fits']+=1;mapping=item['mapping']
                all_maps.append({**row,'initial_node_card_bindings':sorted(mapping.items()),
                                 'unassigned_nodes':83-len(mapping)})
                invalid=[];unknown=[];complete=[];novel=0
                for name,wire in wires.items():
                    d=decode_partial(wire,mapping,alphabet,offset,h)
                    encoded,end=replay(d['text'],mapping,alphabet,offset,m,h)
                    assert encoded==wire[:len(d['text'])] and end==d['state']
                    counts['ordinary_identified_prefix_reencryptions']+=1
                    mask=len(text) if name=='east1' else 24 if name in ('west1','east2') else 2
                    extra=d['text'][mask:];novel+=len(extra)
                    if d['stop']:
                        (invalid if d['stop']['status'].startswith('INVALID') else unknown).append(name)
                    else:complete.append(name)
                    record={**row,'message':name,'text':d['text'],'source_echo_mask':mask,
                            'uncribbed_fragment':extra,'uncribbed_body':d['text'][max(15,mask):],
                            'stop':d['stop'],'later_unknown':d['later_unknown']}
                    emit(outputs,record)
                    if extra:
                        packet=packets.setdefault(extra,{'text':extra,'origins':[]})
                        packet['origins'].append({'case':case,'message':name,'canonical_start':mask+1,
                                                  'stop':d['stop'],'body_characters':len(record['uncribbed_body'])})
                counts['continuation_invalid_candidates']+=bool(invalid)
                cases.append({**row,'status':'INVALID_CONTINUATION' if invalid else 'PARTIAL_COMPATIBLE',
                              'bound_cards':len(mapping),'unassigned_cards':83-len(mapping),
                              'invalid_messages':invalid,'unknown_messages':unknown,
                              'complete_messages':complete,'novel_characters':novel})
    outputs.close()
    for name,rows in [('CASE_ROWS.jsonl',cases),('generated/PARTIAL_MAPS.jsonl',all_maps)]:
        with (OUT/name).open('w',encoding='ascii',newline='\n') as handle:
            for row in rows:emit(handle,row)
    with (OUT/'generated/POSITION_TRACES.jsonl').open('w',encoding='ascii',newline='\n') as handle:
        for ranks,row in cache.items():emit(handle,{'ranks':ranks,**row})
    with (OUT/'generated/READING_PACKET.jsonl').open('w',encoding='ascii',newline='\n') as handle:
        for i,row in enumerate(packets.values(),1):emit(handle,{'id':f'P{i:05d}',**row})
    save(OUT/'INPUTS.json',inputs)
    result={'status':'COMPLETED_AWAITING_READING','counts':dict(counts),
            'distinct_uncribbed_items':len(packets),'distinct_uncribbed_characters':sum(map(len,packets)),
            'longest_uncribbed_item':max(map(len,packets),default=0),'reading_credit':0,
            'elapsed_seconds':round(time.monotonic()-began,6),'source_sha256':sha(Path(__file__).read_bytes()),
            'scope':'Only E1 beginning, two declared greeting formats, four small inventories/all offsets, '
                    'fixed balanced splay topology, arbitrary initial labels with forced assignments only, '
                    'c0metadata/c1reset/header15carry. No free book completion, branching, key fitter or new gate credit.'}
    assert counts['logical_cases']==420
    save(OUT/'RESULT.json',result);print(json.dumps(result,ensure_ascii=True))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','actual'])
    a=p.parse_args();prepare() if a.stage=='prepare' else actual()
