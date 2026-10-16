#!/usr/bin/env python3
"""82: noncommuting cubic83-state actions with fixed-point-free offsets."""
import argparse
import ast
from datetime import datetime,timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/tier1_cubic_state_actions_20261016'
CORE='scripts/tier1_lore_fixedhold3.py'
PACK='results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE='data/derived/messages.json'
PINS={CORE:'997f5a3554dd20d627867dc9556874e3c58688106b5f721d732111631e318ea3',
      PACK:'d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
      WIRE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZ .']
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
DEADLINE=datetime(2026,10,16,15,25,tzinfo=timezone.utc)

def sha(raw): return hashlib.sha256(raw).hexdigest()
def save(path,value):
    path=OUT/path; assert not path.exists(),path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
def load(path,inputs):
    raw=(ROOT/path).read_bytes(); assert sha(raw)==PINS[path],path
    inputs.append({'path':path,'bytes':len(raw),'SHA256':sha(raw)}); return raw
def books(inputs):
    tree=ast.parse(load(CORE,inputs).decode()); env={'hashlib':hashlib,'json':json,'unicodedata':unicodedata}
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='WORDS')
    env['WORDS']=ast.literal_eval(node.value)
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'sha','books'}]
    assert {n.name for n in nodes}=={'sha','books'}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),CORE+':pure82','exec'),env)
    return env['books']()
def allowed(): return sorted(set(range(83))-{(x-pow(x,3,83))%83 for x in range(83)})
def encode(text,book,table,initial,lookup=False):
    state=initial; result=[]; states=[]
    actions={b:[(x*x*x+b)%83 for x in range(83)] for b in set(table.values())} if lookup else None
    for ch in text:
        state=actions[table[ch]][state] if lookup else (pow(state,3,83)+table[ch])%83
        result.append(book[state]); states.append(state)
    return result,states
def actions(book,cipher):
    inverse={c:i for i,c in enumerate(book)}
    return [(inverse[b]-pow(inverse[a],3,83))%83 for a,b in zip(cipher,cipher[1:])]
def learn(text,book,cipher):
    table={}; byaction={}
    for ch,b in zip(text[1:],actions(book,cipher),strict=True):
        if ch in table and table[ch]!=b: return {'status':'SAME_LETTER_TWO_ACTIONS'}
        if b in byaction and byaction[b]!=ch: return {'status':'SAME_ACTION_TWO_LETTERS'}
        table[ch]=b; byaction[b]=ch
    initial=pow((book.index(cipher[0])-table[text[0]])%83,55,83) if text[0] in table else None
    return {'status':'PARTIAL_MEANING_TABLE','table':table,'byaction':byaction,'initial':initial}
def decode(book,cipher,model):
    byaction=model['byaction']; initial=model['initial']; inverse={c:i for i,c in enumerate(book)}
    first=None if initial is None else byaction.get((inverse[cipher[0]]-pow(initial,3,83))%83)
    return [first]+[byaction.get(b) for b in actions(book,cipher)]
def spans(chars,mask):
    result=[]; start=None
    for i in range(mask,len(chars)+1):
        ch=chars[i] if i<len(chars) else None
        if ch is not None and start is None: start=i
        if ch is None and start is not None:
            result.append({'start_c':start+1,'end_c':i,'text':''.join(chars[start:i])}); start=None
    return result

def controls():
    assert datetime.now(timezone.utc)<DEADLINE
    assert not OUT.exists(); (OUT/'generated').mkdir(parents=True)
    (OUT/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    shifts=allowed(); fixed=[{'b':b,'fixed_points':[x for x in range(83) if (x*x*x+b)%83==x]} for b in range(83)]
    save('ARITHMETIC.json',{'allowed_shifts':shifts,'allowed_count':len(shifts),'all_shift_fixed_points':fixed})
    if len(shifts)!=28:
        save('CONTROL.json',{'status':'STOP_ARITHMETIC_COUNT','allowed_count':len(shifts),'Eye_payload_accesses':0})
        print(json.dumps({'status':'STOP_ARITHMETIC_COUNT','allowed_count':len(shifts)})); return
    checks=0
    for x in range(83): assert pow(pow(x,3,83),55,83)==x
    for b in range(83):
        values=[(x*x*x+b)%83 for x in range(83)]; assert sorted(values)==list(range(83))
        assert (not any(x==y for x,y in enumerate(values)))==(b in shifts)
        for x,y in enumerate(values): assert pow((y-b)%83,55,83)==x; checks+=1
    witness=next((a,b,x) for a in shifts for b in shifts for x in range(83)
                 if (pow((pow(x,3,83)+a)%83,3,83)+b)%83 != (pow((pow(x,3,83)+b)%83,3,83)+a)%83)
    reachable={0}
    while True:
        more=reachable|{(pow(x,3,83)+b)%83 for x in reachable for b in shifts}
        if more==reachable: break
        reachable=more
    assert len(reachable)==83
    inputs=[]; source=json.loads(load(PACK,inputs))[:4]; rows=[]; events=0
    for i in range(4):
        alphabet=ALPHABETS[i%2]; rng=random.Random(82300+i)
        book=list(range(83)); rng.shuffle(book); initial=rng.randrange(83)
        table=dict(zip(alphabet,rng.sample(shifts,len(alphabet)))); text=source[i]['text']
        tail=' '.join(['THESE ARE THE SECRETS']*16); fmt={o['format'] for o in source[i]['origins']}
        assert len(fmt)==1
        if fmt=={'L'}: tail=tail.replace(' ','')
        assert set(tail)<=set(text)<=set(alphabet)
        cipher,states=encode(text,book,table,initial)
        assert encode(text,book,table,initial,True)==(cipher,states); events+=len(text)
        assert all(a!=b for a,b in zip(cipher,cipher[1:])); assert set(actions(book,cipher))<=set(shifts)
        model=learn(text,book,cipher); assert model['status']=='PARTIAL_MEANING_TABLE'
        assert model['initial']==initial and all(table[ch]==b for ch,b in model['table'].items())
        target=text[:24]+tail; wire,target_states=encode(target,book,table,initial)
        assert encode(target,book,table,initial,True)==(wire,target_states); events+=len(target)
        chars=decode(book,wire,model)
        assert all(ch is None or ch==truth for ch,truth in zip(chars,target,strict=True))
        assert all(ch is not None for ch in chars)
        assert encode(''.join(chars),book,model['table'],initial)[0]==wire
        parts=spans(chars,24); novel=sum(len(p['text']) for p in parts); longest=max([len(p['text']) for p in parts] or [0])
        # Full inverse sanity on a long random text using all declared meanings.
        randomtext=''.join(rng.choice(alphabet) for _ in range(4096))
        rw,rs=encode(randomtext,book,table,initial); assert encode(randomtext,book,table,initial,True)==(rw,rs)
        full={'byaction':{v:k for k,v in table.items()},'initial':initial}
        assert decode(book,rw,full)==list(randomtext); events+=len(randomtext)
        rows.append({'seed':82300+i,'alphabet':alphabet,'source':source[i]['id'],
                     'known_meanings':len(model['table']),'novel_correct':novel,'longest_correct_span':longest,
                     'usefulness_pass':novel>=24 and longest>=8})
    toybook=list(range(83)); toytable={'A':shifts[0],'B':shifts[1]}
    toy,_=encode('AB',toybook,toytable,0); partial=learn('AB',toybook,toy)
    assert partial['initial'] is None and decode(toybook,toy,partial)==[None,'B']
    # A missing meaning leaves only that event unknown; the visible next state resynchronizes.
    toy2,_=encode('ABAB',toybook,toytable,0)
    assert decode(toybook,toy2,partial)==[None,'B',None,'B']
    passed=sum(r['usefulness_pass'] for r in rows)
    save('CONTROL.json',{'status':'PASS' if passed>=3 else 'STOP_USEFULNESS_GATE','timestamp':datetime.now(timezone.utc).isoformat(),
                         'source_SHA256':sha(Path(__file__).read_bytes()),'allowed_shifts':shifts,'allowed_count':len(shifts),
                         'all_shift_inverse_events':checks,'noncommutativity_witness':witness,'reachable_states':len(reachable),
                         'controls':rows,'usefulness_passes':passed,'required':3,'known_key_lookup_inverse_events':events,
                         'missing_primer_and_meaning_toys':2,'inputs':inputs,'Eye_payload_accesses':0,'blind_full_key_credit':0})
    print((OUT/'CONTROL.json').read_text(encoding='utf-8'))

def ready():
    control=json.loads((OUT/'CONTROL.json').read_bytes()); assert control['status']=='PASS'
    assert control['source_SHA256']==sha(Path(__file__).read_bytes())
    assert (OUT/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()

def actual():
    assert datetime.now(timezone.utc)<DEADLINE; ready(); inputs=[]; keys=books(inputs)
    streams={n:r['values'][1:] for n,r in json.loads(load(WIRE,inputs))['messages'].items()}
    permitted=set(allowed()); results=[]; trials=[]; reading=[]; projections=[]; source=None
    started=time.monotonic()
    for key in keys:
        bvalues=actions(key['deck'],streams['east1'])
        bad=next((i+2 for i,b in enumerate(bvalues) if b not in permitted),None)
        row={'key':key['id'],'word':key['word'],'deck_SHA256':key['deck_SHA256'],
             'status':'FORBIDDEN_ACTION' if bad else 'E1_ACTIONS_COMPATIBLE','first_invalid_c':bad,
             'first_invalid_action':bvalues[bad-2] if bad else None,'E1_forced_actions':bvalues}
        results.append(row)
        if bad: continue
        failures=[]
        for name in NAMES[1:]:
            values=actions(key['deck'],streams[name]); first=next((i+2 for i,b in enumerate(values) if b not in permitted),None)
            if first: failures.append({'message':name,'first_invalid_c':first})
        if failures: row.update(status='OTHER_MESSAGE_FORBIDDEN_ACTION',failures=failures); continue
        row['status']='ALL_NINE_ACTIONS_COMPATIBLE'
        if source is None: source=json.loads(load(PACK,inputs))
        for item in source:
            text=item['text']; model=learn(text,key['deck'],streams['east1'])
            trial={'key':key['id'],'source':item['id'],'status':model['status']}; trials.append(trial)
            if model['status']!='PARTIAL_MEANING_TABLE': continue
            trial.update(known_meanings=len(model['table']),initial=model['initial'])
            for name in NAMES:
                chars=decode(key['deck'],streams[name],model)
                mask=98 if name=='east1' else 24 if name in ('west1','east2') else 15
                parts=spans(chars,mask)
                if parts: reading.append({'key':key['id'],'source':item['id'],'message':name,'spans':parts})
                projections.append({'key':key['id'],'source':item['id'],'message':name,'chars':chars,'model':model})
        assert time.monotonic()-started<60
    save('ACTION_TRACES.json',results); save('SOURCE_TRIALS.json',trials); save('READING_SPANS.json',reading)
    (OUT/'generated/PROJECTIONS.json.gz').write_bytes(gzip.compress(json.dumps(projections,ensure_ascii=False).encode(),mtime=0))
    save('RESULT.json',{'status':'ALL_EIGHT_OUTPUT_ORDERS_FAIL' if all(r['status']=='FORBIDDEN_ACTION' for r in results) else 'CHECK_READING_AND_SCOPE',
                        'timestamp':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-started,
                        'inputs':inputs,'literal_output_orders':8,'E1_events_inspected':98,'E1_transitions_per_order':97,
                        'first_invalid_positions':[r['first_invalid_c'] for r in results],
                        'other_message_trajectories':sum(r['status']!='FORBIDDEN_ACTION' for r in results)*8,
                        'source_trials':len(trials),'projection_arrays':len(projections),'reading_items':len(reading),
                        'fitted_solver_runs':0,'SIGNAL':'PENDING_READING' if reading else False,'no_holdout_claim':True})
    print((OUT/'RESULT.json').read_text())

def check():
    ready(); inputs=[]; keys=books(inputs); wire=json.loads(load(WIRE,inputs))['messages']['east1']['values'][1:]
    # Independent multiplication and full83-state fixed-point enumeration.
    badset={b for b in range(83) if any((x*x*x+b)%83==x for x in range(83))}
    rows=json.loads((OUT/'ACTION_TRACES.json').read_bytes()); count=0
    for key,row in zip(keys,rows,strict=True):
        inverse=[key['deck'].index(c) for c in range(83)]; values=[]
        for a,b in zip(wire,wire[1:]):
            x=inverse[a]; values.append((inverse[b]-x*x*x)%83); count+=1
        assert values==row['E1_forced_actions']
        first=next((i+2 for i,b in enumerate(values) if b in badset),None)
        assert first==row['first_invalid_c'] and first is not None
    save('ROOT_CHECK.json',{'status':'PASS','independent_cube_transitions':count,'output_order_certificates':8,
                            'fixed_point_bad_offsets':len(badset),'new_key_or_source_trials':0})
    print((OUT/'ROOT_CHECK.json').read_text())

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['controls','actual','check'])
    {'controls':controls,'actual':actual,'check':check}[parser.parse_args().mode]()
