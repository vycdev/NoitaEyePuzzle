"""49: fixed small plaintext palettes and crib-derived offsets in a known splay book."""
import argparse
import ast
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path
import random
from types import SimpleNamespace
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_small_splay_20261016'
TREE = 'scripts/tier1_splay_hold_tree.py'
TREE_SHA = '6f3467edaef21d47d7d5581a37469f1bb5f422324d3912b8fa5a4b2880e29656'
BOOKS = 'results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl'
BOOKS_SHA = 'cdd97e04cd30e3019fe0469ee60aa955f95ea05055e8521b6fdbe3d5d2057fbe'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
CRIBS = {
 'results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json': '192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3',
 'results/english_kalevala_small_cribs_20261015/COMPACT_PREFIXES.json': '73faaf796af2fff2b2a33dba4fce799c09aa57b391f635872278e31486d7801c',
 'results/riddle_opening_small_cribs_20261015/COMPACT_PREFIXES.json': 'f940f75abb361455bc259f27242149b66227b9bed1c3fbc959505d573f802958'}
ALPHABETS = {'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31':'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
NAMES = ('east1','west1','east2','west2','east3','west3','east4','west4','east5')
DEADLINE = dt.datetime(2026,10,16,9,30,tzinfo=dt.timezone.utc)
GLOBAL_DEADLINE = dt.datetime(2026,10,17,5,46,59,tzinfo=dt.timezone.utc)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return {'path':path.relative_to(ROOT).as_posix(),'bytes':len(data),'sha256':sha(data)}


def save(path, obj):
    path.write_bytes((json.dumps(obj,ensure_ascii=True,indent=2)+'\n').encode('ascii'))


def read_pin(path, wanted, inputs):
    data = (ROOT/path).read_bytes()
    assert sha(data)==wanted, path
    inputs.append(pin(ROOT/path))
    return data


def check_clock():
    assert dt.datetime.now(dt.timezone.utc)<min(DEADLINE,GLOBAL_DEADLINE),'Authorized time cap reached'


def tree_helpers(inputs):
    raw=read_pin(TREE,TREE_SHA,inputs)
    wanted={'initial','copy','preorder','check','replace_parent','rotate_right','rotate_left',
            'splay','nested','o_right','o_left','o_path','o_at','o_put','o_splay'}
    nodes=[x for x in ast.parse(raw.decode('utf-8-sig')).body
           if isinstance(x,ast.FunctionDef) and x.name in wanted]
    assert {x.name for x in nodes}==wanted
    assert not any(isinstance(x,(ast.Import,ast.ImportFrom)) for n in nodes for x in ast.walk(n))
    env={}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),TREE+':pure-tree-only','exec'),env)
    return SimpleNamespace(**{name:env[name] for name in wanted})


def crc_bzip2(data):
    value=0xffffffff
    for byte in data:
        value ^= byte<<24
        for _ in range(8):
            value=((value<<1) ^ (0x04c11db7 if value&0x80000000 else 0))&0xffffffff
    return value^0xffffffff


def book(seed):
    pool=list(range(83)); result=[]; state=seed
    while pool:
        state=16807*state%2147483647
        index=-int(float(len(pool))*(float(state)*-4.656612875e-10))
        result.append(pool.pop(index))
    return result,state


def encode(text, start, alphabet, offset, h, oracle=False):
    state=h.copy(start); wire=[]; boundary=None
    for i,ch in enumerate(text):
        rank=alphabet.index(ch)+offset+1
        assert 1<=rank<=82
        node=h.preorder(state)[rank]
        before=h.nested(state) if oracle else None
        wire.append(state['labels'][node]); h.splay(state,node)
        if oracle:
            assert h.nested(state)==h.o_splay(before,node) and h.check(state)
        if i==14: boundary=h.copy(state)
    return wire,state,boundary


def decode(wire,start,alphabet,offset,h):
    state=h.copy(start); chars=[]; ranks=[]; boundary=None; invalid=None
    lookup={card:i for i,card in enumerate(state['labels'])}
    for index,card in enumerate(wire):
        node=lookup[card]; rank=h.preorder(state).index(node)
        q=rank-offset-1
        if rank==0 or not 0<=q<len(alphabet):
            invalid={'event':index,'canonical_position':index+1,'card':card,'rank':rank,
                     'status':'INVALID_ROOT' if rank==0 else 'INVALID_PALETTE'}
            break
        chars.append(alphabet[q]);ranks.append(rank);h.splay(state,node)
        if index==14: boundary=h.copy(state)
    return {'text':''.join(chars),'ranks':ranks,'invalid':invalid,
            'state':state,'boundary':boundary,'later_unknown':max(0,len(wire)-len(chars)-1) if invalid else 0}


def controls(h):
    result=[]; comparisons=0
    for k,((aid,alphabet),offset) in enumerate(zip(ALPHABETS.items(),(0,17,51,48))):
        labels=list(range(83));random.Random(49000+k).shuffle(labels)
        start=h.initial(labels)
        tail=('VAINAMOINEN LAULAA KALEVALAA SAMPO JA ILMARINEN ' if aid.startswith('FI')
              else 'THE EYE HIDES WORDS IN THE FOREST AND THE SKY ')*3
        text=alphabet*2+tail
        wire,final,boundary=encode(text,start,alphabet,offset,h,oracle=True)
        comparisons+=len(text)
        recovered=labels.index(wire[0])-alphabet.index(text[0])-1
        assert recovered==offset
        decoded=decode(wire,start,alphabet,recovered,h)
        assert decoded['text']==text and decoded['invalid'] is None and decoded['state']==final
        assert all(a!=b for a,b in zip(wire,wire[1:]))
        assert encode(decoded['text'],start,alphabet,offset,h)[:2]==(wire,final)
        assert encode(text[15:],boundary,alphabet,offset,h)[:2]==(wire[15:],final)
        other=h.copy(start);other['labels']=[(77*x+11)%83 for x in labels]
        assert encode(text,other,alphabet,offset,h)[0]==[(77*x+11)%83 for x in wire]
        badrank=next(r for r in range(1,83) if not offset+1<=r<=offset+len(alphabet))
        node=h.preorder(boundary)[badrank]
        badwire=wire[:15]+[boundary['labels'][node]]+wire[16:]
        bad=decode(badwire,start,alphabet,offset,h)
        assert bad['text']==text[:15] and bad['invalid']['event']==15 and bad['state']==boundary
        rootbad=decode([labels[0],wire[0]],start,alphabet,offset,h)
        assert rootbad['invalid']['status']=='INVALID_ROOT' and rootbad['state']==start and not rootbad['text']
        result.append({'alphabet':aid,'offset':offset,'characters':len(text),'uncribbed_tail':len(text)-15,
                       'offset_recovered':True,'ordinary_full_and_carried_body_reencrypt':True,
                       'nonrepeat_label_equivariance_invalid_stop':True})
    assert crc_bzip2(b'123456789')==0xfc891918
    return {'status':'PASS','public_given_key_cases':result,'tuple_pointer_event_comparisons':comparisons,
            'blind_key_gate_credit':0,'actual_input_access':0}


def prepare():
    check_clock()
    assert not OUT.exists(),'Fresh output directory required'
    OUT.mkdir();(OUT/'generated').mkdir()
    inputs=[];h=tree_helpers(inputs)
    result=controls(h)
    raw=Path(__file__).read_bytes();(OUT/'generated/EXECUTED_SOURCE.py').write_bytes(raw)
    save(OUT/'CONTROLS.json',result)
    save(OUT/'PREPARE.json',{'source_sha256':sha(raw),'inputs':inputs,
                           'alphabets':ALPHABETS,'stage':'READY_NO_EYE_ACCESS'})
    print(json.dumps(result,ensure_ascii=True))


def actual():
    check_clock(); began=time.monotonic(); inputs=[];h=tree_helpers(inputs)
    source=Path(__file__).read_bytes()
    assert source==(OUT/'generated/EXECUTED_SOURCE.py').read_bytes()
    assert json.loads((OUT/'CONTROLS.json').read_bytes())['status']=='PASS'
    assert not (OUT/'RESULT.json').exists(),'Preserve completed actual run'
    rows=[json.loads(line) for line in read_pin(BOOKS,BOOKS_SHA,inputs).splitlines()][:8]
    assert [x['id'] for x in rows]==[f'K{i:04d}' for i in range(1,9)]
    cribs=[]
    for path,wanted in CRIBS.items(): cribs+=json.loads(read_pin(path,wanted,inputs))['hypotheses']
    assert len(cribs)==518 and len({r['id'] for r in cribs})==518
    for r in cribs:
        assert sha(r['text'].encode('utf-8'))==r['UTF8_sha256']
    # Only this point opens actual, already-exposed ciphertext.
    data=json.loads(read_pin(EYE,EYE_SHA,inputs))['messages']
    assert tuple(data)==NAMES
    wires={name:data[name]['values'][1:] for name in NAMES}
    assert [len(w) for w in wires.values()]==[98,102,117,101,136,123,118,119,113]
    assert len({w[0] for w in wires.values()})==1
    counts=collections.Counter(); packets={};trials=[];hits=[]
    outputs=(OUT/'generated/OUTPUTS.jsonl').open('w',encoding='ascii',newline='\n')
    for key in rows:
        check_clock();assert time.monotonic()-began<300,'Actual cap reached; preserve incomplete state'
        crc=crc_bzip2(key['seed_spelling'].encode('utf-8'))
        assert crc==key['crc_unsigned'] and 1+crc%2147483646==key['seed']
        labels,terminal=book(key['seed'])
        assert sha(bytes(labels))==key['B_bytes_sha256'] and terminal==key['terminal_state']
        start=h.initial(labels);r0=labels.index(wires['east1'][0])
        models=[]
        for aid,alphabet in ALPHABETS.items():
            for q,first in enumerate(alphabet):
                offset=r0-q-1
                if not 0<=offset<=82-len(alphabet):
                    counts['first_letter_outside_allowed_offset']+=1;continue
                counts['complete_candidate_keys']+=1
                model=f"{key['id']}/{aid}/v{offset}"
                decoded={};longest=0;valid=[]
                for name,wire in wires.items():
                    d=decode(wire,start,alphabet,offset,h);decoded[name]=d
                    assert d['text'].startswith(first)
                    encoded,final,_=encode(d['text'],start,alphabet,offset,h)
                    assert encoded==wire[:len(d['text'])] and final==d['state']
                    counts['ordinary_identified_prefix_reencryptions']+=1
                    counts['message_executions']+=1
                    counts['known_characters']+=len(d['text'])
                    counts['invalid_slots']+=int(d['invalid'] is not None)
                    counts['later_state_unknown']+=d['later_unknown']
                    longest=max(longest,len(d['text']))
                    if d['invalid'] is None:valid.append(name);counts['complete_messages']+=1
                    record={'model':model,'key_word':key['word'],'alphabet':aid,'offset':offset,
                            'first_letter_crib':first,'message':name,'known_prefix':d['text'],
                            'invalid':d['invalid'],'later_state_unknown':d['later_unknown'],
                            'known_body':d['text'][15:],'modeled_events':len(wire)}
                    outputs.write(json.dumps(record,ensure_ascii=True,separators=(',',':'))+'\n')
                    if d['text']:
                        p=packets.setdefault(d['text'],{'text':d['text'],'origins':[]})
                        p['origins'].append({'model':model,'message':name,'known_invalid':d['invalid'] is not None,
                                             'supplied_first_character':True,'known_body_characters':max(0,len(d['text'])-15)})
                    if d['boundary'] is not None:
                        body=encode(d['text'][15:],d['boundary'],alphabet,offset,h)[0]
                        assert body==wire[15:len(d['text'])]
                        counts['ordinary_identified_body_reencryptions']+=1
                matches=[]
                for crib in cribs:
                    if any(ch not in alphabet for ch in crib['text']):
                        counts['unsupported_source_checks']+=1;continue
                    counts['eligible_source_checks']+=1
                    if all(decoded[name]['text'].startswith(crib['text']) for name in crib['members']):
                        counts['whole_source_fits']+=1;matches.append(crib['id'])
                        hits.append({'model':model,'source':crib['id'],'characters':len(crib['text']),
                                     'members':crib['members'],'full_group_capacity':len(crib['text'])==crib['capacity']})
                models.append({'model':model,'alphabet':aid,'offset':offset,'first_letter_crib':first,
                               'longest_known_prefix':longest,'complete_messages':valid,'source_fits':matches})
        trials.append({'key':key['id'],'word':key['word'],'seed_spelling':key['seed_spelling'],
                       'seed':key['seed'],'book_sha256':key['B_bytes_sha256'],'initial_c1_rank':r0,
                       'models':models,'status':'COMPLETE_TESTED_SCOPE'})
    outputs.close()
    with (OUT/'KEY_TRIAL_ROWS.jsonl').open('w',encoding='ascii',newline='\n') as handle:
        for x in trials:handle.write(json.dumps(x,ensure_ascii=True,separators=(',',':'))+'\n')
    with (OUT/'READING_PACKET.jsonl').open('w',encoding='ascii',newline='\n') as handle:
        for i,x in enumerate(packets.values(),1):
            handle.write(json.dumps({'id':f'P{i:05d}',**x},ensure_ascii=True,separators=(',',':'))+'\n')
    save(OUT/'SOURCE_FITS.json',hits)
    save(OUT/'INPUTS.json',inputs)
    result={'status':'COMPLETED_AWAITING_ACTUAL_READING','started_from':'8 supplied lore books; no unknown key fit',
            'counts':dict(counts),'literal_key_rows':len(trials),'distinct_reading_items':len(packets),
            'distinct_reading_characters':sum(len(x) for x in packets),'longest_reading_item':max(map(len,packets),default=0),
            'source_rows':len(cribs),'elapsed_seconds':round(time.monotonic()-began,6),
            'source_sha256':sha(source),'source_fit_count':len(hits),'reading_credit':0,
            'scope':'Only8 exact books, four fixed small palettes, contiguous rank offsets, c0 metadata/c1 reset/header15carry. '
                    'No other shape/book/rank mapping/frame exclusion. Prefix replay is not full-message recovery.'}
    save(OUT/'RESULT.json',result)
    print(json.dumps(result,ensure_ascii=True))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['prepare','actual'])
    args=parser.parse_args();prepare() if args.stage=='prepare' else actual()
