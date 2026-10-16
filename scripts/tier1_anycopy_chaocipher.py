#!/usr/bin/env python3
"""89: unknown repeated RIGHT faces with ANY matching copy, no first-match law."""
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
OUT=ROOT/'results/tier1_anycopy_chaocipher_20261016'
LIB='scripts/tier1_small_chaocipher.py'
PACK='results/tier1_tablet_affine_20261016/generated/MODELS.json'
OLD_PREP='results/tier1_homophonic_right_20261016/PREPARE.json'
OLD_TRIALS='results/tier1_homophonic_right_20261016/TRIALS.json'
OLD_BULK='results/tier1_homophonic_right_20261016/generated/GRAPHS_READINGS.json.gz'
PINS={LIB:'f8dde816c5b7026fdbe747d0dd6655c85fdd489bec768832f1828fa4276afb63',
      PACK:'d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
      OLD_PREP:'45e2fc083354ceb8c372d64ae87a120f95f24d16cfd861c0b6bedff79648ba96',
      OLD_TRIALS:'9d88a38636224a990137f8ad102664b24def2e491f1650db5afe2519a925e34a',
      OLD_BULK:'2a9ee999a4f3e5eae2e253f6c18808a38faf2f900d13b9edefa33af05b2392a6'}
WORDS=['LUMIKKI','KOLMISILMÄ','NOITA','SAMPO','KALEVALA','VÄINÄMÖINEN','ILMARINEN','LOUHI']
ALPHABETS=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ',
           'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?']
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
MASKS=[98,24,24,15,15,15,20,20,20]
EN='THESE ARE THE SECRETS OF THE WORLD THE EYES SEE THE LIGHT AND THE DARK THE WORDS ARE HIDDEN IN THE BOOK READ THEM AND REMEMBER THE WAY HOME '
FI='TÄMÄ ON MAAILMAN SALAISUUS SILMÄT NÄKEVÄT VALON JA PIMEYDEN SANAT OVAT KIRJASSA LUE NE JA MUISTA TIE KOTIIN '
DEADLINE=datetime(2026,10,16,16,30,tzinfo=timezone.utc)


def sha(raw): return hashlib.sha256(raw).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()


def save(name,value):
    p=OUT/name; assert not p.exists(),p
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())


def load(path,inputs):
    raw=(ROOT/path).read_bytes(); assert sha(raw)==PINS[path],path
    inputs.append({'path':path,'bytes':len(raw),'SHA256':sha(raw)})
    return raw


def library(inputs):
    tree=ast.parse(load(LIB,inputs).decode('utf-8-sig'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='standard_update']
    assert len(nodes)==1
    env={'MID':41}
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),LIB+':pure89','exec'),env)
    return env['standard_update']


def oracle(left,right,j):
    # Explicit pull slots, separately from rotate/pop/insert implementation.
    def move(values,rotation,removed):
        slots=[i for i in range(83) if i!=removed]
        gather=slots[:41]+[removed]+slots[41:]
        return [values[(i+rotation)%83] for i in gather]
    return move(left,j,1),move(right,j+1,2)


def pin(values,reserved):
    result=list(values); at=result.index(reserved)
    result[0],result[at]=result[at],result[0]
    return result


def base(word): return list(dict.fromkeys([ord(c)%83 for c in word]+list(range(83))))
def rotate(values,k): return values[k:]+values[:k]
def canonical_left(book): return rotate(book,(book.index(66)-1)%83)


def canonical_faces(faces,j):
    assert faces[0] is None and j>0
    uj=pin(oracle(list(range(83)),list(range(83)),j)[1],0)
    u1=pin(oracle(list(range(83)),list(range(83)),1)[1],0)
    answer=[None]*83
    for i in range(83): answer[u1[i]]=faces[uj[i]]
    assert answer[0] is None and answer[1]==faces[j] and Counter(answer)==Counter(faces)
    return answer


def encode(text,left,faces,update,seed,force_first=None):
    rng=random.Random(seed); left=list(left); faces=list(faces); wire=[]; ranks=[]
    for t,ch in enumerate(text):
        faces=pin(faces,None); choices=[j for j in range(1,83) if faces[j]==ch]
        assert choices
        j=force_first if t==0 and force_first is not None else rng.choice(choices)
        assert j in choices
        ranks.append(j); wire.append(left[j]); left,faces=update(left,faces,j)
    return wire,ranks


def replay(text,left,faces,ranks,update):
    left=list(left); faces=list(faces); wire=[]
    assert len(text)==len(ranks)
    for ch,j in zip(text,ranks,strict=True):
        faces=pin(faces,None); assert 0<j<83 and faces[j]==ch
        wire.append(left[j]); left,faces=update(left,faces,j)
    return wire,left,pin(faces,None)


def decode(wire,left,faces,update):
    left=list(left); faces=list(faces); text=[]
    for c in wire:
        faces=pin(faces,None); j=left.index(c); assert j>0
        text.append(faces[j]); left,faces=update(left,faces,j)
    return ''.join(text)


def trace(wire,left,update):
    left=list(left); tokens=list(range(83)); selected=[]; ranks=[]
    for c in wire:
        tokens=pin(tokens,0); j=left.index(c)
        if j==0: return {'status':'FORBIDDEN_HEAD','at_c':len(ranks)+1}
        token=tokens[j]; assert token>0
        selected.append(token); ranks.append(j)
        left,tokens=update(left,tokens,j)
    return {'status':'COMPLETE','tokens':selected,'ranks':ranks}


def bind(text,tokens):
    assigned={}; origins={}
    assert len(text)==len(tokens)
    for t,(ch,token) in enumerate(zip(text,tokens,strict=True),1):
        if token in assigned and assigned[token]!=ch:
            return None,{'kind':'ONE_TOKEN_TWO_FACES','token':token,'source_positions':[origins[token],t],
                         'faces':[assigned[token],ch]}
        assigned[token]=ch; origins.setdefault(token,t)
    return assigned,None


def capacity(assigned,alphabet):
    assert set(assigned.values())<=set(alphabet)
    missing=set(alphabet)-set(assigned.values())
    return len(missing)<=82-len(assigned)


def spans(arrays):
    result=[]
    for m,array in enumerate(arrays):
        start=None
        for t in range(MASKS[m],len(array)+1):
            ch=array[t] if t<len(array) else None
            if ch is not None and start is None: start=t
            elif ch is None and start is not None:
                result.append({'message':NAMES[m],'start_c':start+1,'end_c':t,'text':''.join(array[start:t])}); start=None
    return result


def form_of(src):
    forms={r['format'] for r in src['origins']}; assert len(forms)==1 and forms<={'L','S'}
    return next(iter(forms))


def normalized(text,alphabet,form):
    keep=set(alphabet)&set('ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'+(' ' if form=='S' else ''))
    return ''.join(c for c in unicodedata.normalize('NFC',text).upper() if c in keep)


def texts_for(source,alphabet,fi):
    prefix=source['text']; form=form_of(source)
    assert len(prefix)==98 and normalized(prefix,alphabet,form)==prefix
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
    started=time.monotonic(); inputs=[]; update=library(inputs); models=json.loads(load(PACK,inputs))
    generated=OUT/'generated'; generated.mkdir(parents=True,exist_ok=True)
    snapshot=generated/'EXECUTED_SOURCE.py'; assert not snapshot.exists(); snapshot.write_bytes(Path(__file__).read_bytes())
    rows=[]; good=events=canonical_checks=choice_checks=0
    for index,(seed,alphabet,src,word) in enumerate(zip(range(89300,89304),ALPHABETS,models[:4],WORDS[:4],strict=True)):
        rng=random.Random(seed); ordinary=list((alphabet*4)[:82]); rng.shuffle(ordinary)
        faces=[None]+ordinary; first=src['text'][0]; first_j=rng.choice([j for j in range(1,83) if faces[j]==first])
        book=base(word); original_left=rotate(book,(book.index(66)-first_j)%83)
        left=canonical_left(book); canonical=canonical_faces(faces,first_j)
        texts=texts_for(src,alphabet,index%2==1); tapes=[]; traces=[]
        for text in texts:
            wire,ranks=encode(text,left,canonical,update,seed+1000,1)
            assert decode(wire,left,canonical,oracle)==text
            a=replay(text,left,canonical,ranks,update); b=replay(text,left,canonical,ranks,oracle)
            assert a==b and a[0]==wire and all(x!=y for x,y in zip(wire,wire[1:]))
            original=replay(text,original_left,faces,[first_j]+ranks[1:],oracle)
            assert original==a
            route=trace(wire,left,update); assert route==trace(wire,left,oracle)
            assert route['status']=='COMPLETE' and route['ranks']==ranks
            assert ''.join(canonical[t] for t in route['tokens'])==text
            tapes.append(wire); traces.append(route); events+=len(text); choice_checks+=len(ranks)
        assert tapes[0][:24]==tapes[1][:24]==tapes[2][:24]
        assert tapes[6][:20]==tapes[7][:20]==tapes[8][:20]
        assigned,conflict=bind(src['text'],traces[0]['tokens']); assert conflict is None and capacity(assigned,alphabet)
        arrays=[[assigned.get(t) for t in route['tokens']] for route in traces]
        assert all(ch is None or ch==texts[m][t] for m,array in enumerate(arrays) for t,ch in enumerate(array))
        assert ''.join(arrays[0])==src['text']
        fragments=spans(arrays); count=sum(len(s['text']) for s in fragments)
        longest=max((len(s['text']) for s in fragments),default=0); passed=count>=24 and longest>=12; good+=passed
        # Any original first rank, with its actual face, can be reduced in BOTH directions.
        for j in range(1,83):
            key=canonical_faces(faces,j); original_left=rotate(book,(book.index(66)-j)%83)
            text=faces[j]+alphabet*2
            wire,ranks=encode(text,left,key,update,seed+2000+j,1)
            target=replay(text,left,key,ranks,oracle)
            assert replay(text,original_left,faces,[j]+ranks[1:],oracle)==target
            assert decode(wire,original_left,faces,oracle)==text
            canonical_checks+=1
        rows.append({'seed':seed,'alphabet':alphabet,'source':src['id'],'global_format':form_of(src),
                     'LEFT_word':word,'known_faces':len(assigned),'unknown_faces':82-len(assigned),
                     'correct_novel_characters':count,'longest_novel_span':longest,'usefulness_pass':passed})
        assert time.monotonic()-started<120
    # A later matching copy is legal; one physical token with two faces is not.
    assert bind('AA',[1,2])==({1:'A',2:'A'},None)
    assert bind('AB',[1,1])[1]['kind']=='ONE_TOKEN_TWO_FACES'
    assert not capacity(dict.fromkeys(range(1,83),'A'),'AB')
    assert capacity(dict.fromkeys(range(1,82),'A'),'AB')
    assert {1:'A'}.get(2) is None
    status='PASS' if good>=3 else 'STOP_USEFULNESS_GATE'
    save('CONTROL.json',{'status':status,'timestamp':now(),'elapsed_seconds':time.monotonic()-started,
                         'inputs':inputs,'controls':rows,'full_given_key_plaintext_copy_reencrypted_events':events,
                         'explicit_valid_copy_choices':choice_checks,'all_first_rank_canonicalization_checks':canonical_checks,
                         'negative_and_unknown_toys':5,'usefulness_passes':good,'required_passes':3,
                         'Eye_payload_accesses':0,'blind_full_key_recovery_credit':0,'SIGNAL':False})
    save('PREPARE.json',{'status':status,'timestamp':now(),'source_SHA256':sha(Path(__file__).read_bytes())})
    if status!='PASS': save('RESULT.json',{'status':status,'Eye_payload_accesses':0,'actual_source_trials':0,'SIGNAL':False})
    print(json.dumps({'status':status,'controls':rows,'events':events,'canonical_checks':canonical_checks},ensure_ascii=False))


def null_messages(seed):
    rng=random.Random(seed)
    def extend(prefix,n):
        out=list(prefix)
        while len(out)<n: out.append(rng.choice([c for c in range(83) if c!=out[-1]]))
        return out
    header=extend([66],15); a=extend(header,24); b=extend(header,20)
    return [extend(a if m<3 else b if m>=6 else header,n) for m,n in enumerate(LENGTHS)]


def actual():
    assert datetime.now(timezone.utc)<DEADLINE
    prep=json.loads((OUT/'PREPARE.json').read_bytes()); assert prep['status']=='PASS'
    assert prep['source_SHA256']==sha(Path(__file__).read_bytes())
    assert (OUT/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
    started=time.monotonic(); inputs=[]; update=library(inputs); models=json.loads(load(PACK,inputs))
    oldprep=json.loads(load(OLD_PREP,inputs)); oldtrials=json.loads(load(OLD_TRIALS,inputs))
    oldbulk=json.loads(gzip.decompress(load(OLD_BULK,inputs)))
    oldcases={c['words'][0]:c for c in oldprep['cases']}
    oldroutes={c['left']:c['routes'] for c in oldbulk['graphs']}
    transfers={(r['left'],r['source']):r['conflict'] for r in oldtrials
               if r.get('conflict',{}).get('kind')=='ONE_TOKEN_TWO_FACES'}
    assert len(transfers)==87
    corpora=[('EYE',None)]+[(f'N{i}',null_messages(89380+i)) for i in range(4)]
    trials=[]; routes=[]; projections=[]; readings=[]; event_checks=transferred=new_eye=0
    assert len({tuple(canonical_left(base(word))) for word in WORDS})==8
    for label,corpus in corpora:
        for word in WORDS:
            left=canonical_left(base(word)); traces=[]
            if label=='EYE':
                case=oldcases[word]; assert case['left']==left
                for name,n in zip(NAMES,LENGTHS,strict=True):
                    tokens=oldroutes[case['id']][name]; assert len(tokens)==n and all(0<t<83 for t in tokens)
                    traces.append({'status':'COMPLETE','tokens':tokens,'provenance':OLD_BULK})
            else:
                for wire in corpus:
                    route=trace(wire,left,update); assert route==trace(wire,left,oracle)
                    assert route['status']=='COMPLETE'; event_checks+=len(wire); traces.append(route)
            routes.append({'corpus':label,'LEFT_word':word,'traces':traces})
            for src in models:
                inherited=transfers.get((oldcases[word]['id'],src['id'])) if label=='EYE' else None
                if inherited is not None:
                    a,b=inherited['source_positions']; tokens=traces[0]['tokens']; text=src['text']
                    assert tokens[a-1]==tokens[b-1]==inherited['token'] and text[a-1]!=text[b-1]
                    assert [text[a-1],text[b-1]]==inherited['faces']
                    trials.append({'corpus':label,'LEFT_word':word,'source':src['id'],
                                   'status':'ONE_TOKEN_TWO_FACES','provenance':'TRANSFER64',
                                   'conflict':inherited}); transferred+=1
                    continue
                assigned,conflict=bind(src['text'],traces[0]['tokens'])
                row={'corpus':label,'LEFT_word':word,'source':src['id'],
                     'status':'ONE_TOKEN_TWO_FACES' if conflict else 'PARTIAL_FACE_MAP','conflict':conflict,
                     'provenance':'NEW89'}
                new_eye+=label=='EYE'
                if assigned is not None:
                    aliases=[a for a in ALPHABETS if set(src['text'])<=set(a) and capacity(assigned,a)]
                    row.update(membership_aliases=aliases,known_faces=len(assigned),unknown_faces=82-len(assigned))
                    if aliases:
                        arrays=[[assigned.get(t) for t in route['tokens']] for route in traces]
                        assert ''.join(arrays[0])==src['text']
                        assert arrays[1][:24]==arrays[2][:24]==list(src['text'][:24])
                        fragments=spans(arrays)
                        row.update(novel_characters=sum(len(s['text']) for s in fragments),
                                   longest_novel_span=max((len(s['text']) for s in fragments),default=0))
                        projections.append({'corpus':label,'LEFT_word':word,'source':src['id'],
                                            'assigned_faces':assigned,'arrays':arrays})
                        readings.extend({'corpus':label,'LEFT_word':word,'source':src['id'],**r} for r in fragments)
                    else: row['status']='MISSING_INVENTORY_CAPACITY'
                trials.append(row); assert time.monotonic()-started<120
    save('TRIALS.json',trials); save('READING_SPANS.json',readings)
    for name,value in [('TOKEN_TRACES.json.gz',routes),('PROJECTIONS.json.gz',projections)]:
        path=OUT/'generated'/name; assert not path.exists()
        path.write_bytes(gzip.compress(json.dumps(value,ensure_ascii=False).encode(),mtime=0))
    save('RESULT.json',{'status':'COMPLETED_SOURCE_MENU','timestamp':now(),'elapsed_seconds':time.monotonic()-started,
                        'inputs':inputs,'LEFT_classes':8,'logical_actual_source_cases':8*len(models),
                        'transferred64_token_conflicts':transferred,'new_actual_source_trials':new_eye,
                        'null_source_trials':4*8*len(models),'independent_token_events':event_checks,
                        'new_Eye_payload_reads':0,'new_Eye_transport_computations':0,
                        'status_counts':{c:dict(Counter(r['status'] for r in trials if r['corpus']==c)) for c,_ in corpora},
                        'Eye_reading_spans':sum(r['corpus']=='EYE' for r in readings),'all_reading_spans':len(readings),
                        'full_unknown_face_keys':0,'ordinary_deterministic_first_copy_reencryption_credit':0,'SIGNAL':False})
    print((OUT/'RESULT.json').read_text(encoding='utf-8'))


def manifest():
    paths=sorted(p for p in OUT.iterdir() if p.is_file() and p.name!='MANIFEST.json')
    paths+=sorted(p for p in (OUT/'generated').iterdir() if p.is_file())
    paths+=[Path(__file__),ROOT/'notes/ANY_COPY_CHAOCIPHER_PREFLIGHT_20261016.md']
    records=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'SHA256':sha(p.read_bytes())} for p in paths]
    save('MANIFEST.json',{'files':records,'dependencies':'Python standard library only',
                          'regeneration':'python scripts/tier1_anycopy_chaocipher.py controls; actual ONLY on PASS; manifest. Use a fresh output directory and explicitly declare historical deadline replay context.',
                          'control_seeds':list(range(89300,89304)),'null_seeds':list(range(89380,89384))})
    print(json.dumps({'files':len(records),'bytes':sum(r['bytes'] for r in records)}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['controls','actual','manifest'])
    globals()[parser.parse_args().mode]()
