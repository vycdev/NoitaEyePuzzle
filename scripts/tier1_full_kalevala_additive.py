#!/usr/bin/env python3
"""81: complete fixed PG7000 crib hypothesis for the arbitrary additive wheel."""
import argparse
import ast
from datetime import datetime,timezone
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
import shutil
import subprocess
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/tier1_full_kalevala_additive_20261016'
GEN=OUT/'generated'
CPP='scripts/kalevala_additive_filter.cpp'
LIB='scripts/tier1_unshuffled_deck_cribs.py'
PACK='results/tier1_tablet_affine_20261016/generated/MODELS.json'
SOURCE='data/reference_texts/kalevala_finnish_pg7000.txt'
WIRE='data/derived/messages.json'
PINS={LIB:'2aef22c4657f9e29c2a7dd59fb4d390c817d52751e9d0d92c39480b11f02ae54',
      PACK:'d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
      SOURCE:'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',
      WIRE:'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
           'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?']
ALPHABET=ALPHABETS[1]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
DEADLINE=datetime(2026,10,16,15,15,tzinfo=timezone.utc)

def sha(raw): return hashlib.sha256(raw).hexdigest()
def save(path,value):
    path=OUT/path; assert not path.exists(),path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
def load(path,inputs):
    raw=(ROOT/path).read_bytes(); assert sha(raw)==PINS[path],path
    inputs.append({'path':path,'bytes':len(raw),'SHA256':sha(raw)}); return raw
def library(inputs):
    tree=ast.parse(load(LIB,inputs).decode()); env={'P':83,'itertools':itertools}
    names={'add','scale','rref','quotient','coordinates','analyze','decode','literal','scatter','compiled'}
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes}==names
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),LIB+':pure81','exec'),env)
    return env
def span_rows(chars,mask):
    result=[]; start=None
    for i in range(mask,len(chars)+1):
        ch=chars[i] if i<len(chars) else None
        if ch is not None and start is None: start=i
        if ch is None and start is not None:
            result.append({'start_c':start+1,'end_c':i,'text':''.join(chars[start:i])}); start=None
    return result
def fast(source,cipher,label,cap=30,step=1):
    a=GEN/(label+'.source.bin'); b=GEN/(label+'.cipher.bin')
    decisions=GEN/(label+'.decisions.bin'); survivors=GEN/(label+'.survivors.txt')
    assert not any(p.exists() for p in (a,b,decisions,survivors))
    a.write_bytes(bytes(source)); b.write_bytes(bytes(cipher))
    cmd=[str(GEN/'filter.exe'),str(a),str(b),str(decisions),str(survivors),str(cap),str(step)]
    ran=subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=cap+15)
    result=json.loads(ran.stdout); codes=decisions.read_bytes()
    offsets=[int(x) for x in survivors.read_text().splitlines()]
    assert len(codes)==result['visited'] and len(offsets)==result['survivors']
    assert offsets==[i*step for i,c in enumerate(codes) if c==0]
    return result,codes,offsets
def zero_cuts(env,text,cipher,alphabet):
    used=''.join(ch for ch in alphabet if ch in text); forms=env['coordinates'](text,used)
    first={}; rows=[]
    for c,f in zip(cipher,forms,strict=True):
        if c in first: rows.append(env['add'](f,first[c],-1))
        else: first[c]=f
    basis=env['rref'](rows,len(used))
    return [ch for i,ch in enumerate(used)
            if not any(env['quotient'](tuple(int(j==i) for j in range(len(used))),basis,len(used)))]
def ready():
    receipt=json.loads((OUT/'CONTROL.json').read_bytes()); assert receipt['status']=='PASS'
    for name,p in [('EXECUTED_SOURCE.py',Path(__file__)),('EXECUTED_FILTER.cpp',ROOT/CPP)]:
        assert (GEN/name).read_bytes()==p.read_bytes()
    assert receipt['source_SHA256']==sha(Path(__file__).read_bytes())
    assert receipt['filter_SHA256']==sha((ROOT/CPP).read_bytes())

def controls():
    assert datetime.now(timezone.utc)<DEADLINE
    assert not OUT.exists(); GEN.mkdir(parents=True)
    (GEN/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    (GEN/'EXECUTED_FILTER.cpp').write_bytes((ROOT/CPP).read_bytes())
    compiler=shutil.which('clang++'); assert compiler
    version=subprocess.run([compiler,'--version'],capture_output=True,text=True,check=True).stdout
    cmd=[compiler,'-O3','-std=c++17',str(ROOT/CPP),'-o',str(GEN/'filter.exe')]
    subprocess.run(cmd,check=True,capture_output=True,text=True,timeout=60)
    inputs=[]; env=library(inputs); sources=json.loads(load(PACK,inputs))[:4]
    rows=[]; events=0
    for i,alphabet in enumerate(ALPHABETS):
        rng=random.Random(81300+i); deck=list(range(83)); rng.shuffle(deck)
        cuts=dict(zip(alphabet,rng.sample(range(1,83),len(alphabet))))
        text=sources[i]['text']; tail=' '.join(['THESE ARE THE SECRETS']*16)
        fmt={o['format'] for o in sources[i]['origins']}; assert len(fmt)==1
        if fmt=={'L'}: tail=tail.replace(' ','')
        assert set(tail)<=set(text)
        cipher,states=env['literal'](deck,cuts,text)
        assert env['scatter'](deck,cuts,text)==(cipher,states)
        assert env['compiled'](deck,cuts,text)==(cipher,states); events+=len(text)
        # Controls are all EN/FI letters and spaces, so the FI30 filter covers them.
        run,codes,offsets=fast([ALPHABET.index(ch) for ch in text],cipher,f'control{i}',step=98)
        assert run['visited']==1 and codes==b'\x00' and offsets==[0]
        assert not zero_cuts(env,text,cipher,alphabet)
        model=env['analyze'](alphabet,[{'text':text,'cipher':cipher}])
        assert not model['status'].startswith('IMPOSSIBLE_')
        target=text[:24]+tail; wire,target_states=env['literal'](deck,cuts,target)
        assert env['scatter'](deck,cuts,target)==(wire,target_states)
        assert env['compiled'](deck,cuts,target)==(wire,target_states); events+=len(target)
        chars=[r['letter'] for r in env['decode'](model,wire)['events']]
        assert all(ch is None or ch==truth for ch,truth in zip(chars,target,strict=True))
        assert chars[:24]==list(text[:24]); spans=span_rows(chars,24)
        novel=sum(len(s['text']) for s in spans); longest=max([len(s['text']) for s in spans] or [0])
        rows.append({'seed':81300+i,'alphabet':alphabet,'source':sources[i]['id'],
                     'observed_dimension':model['observed_dimension'],'novel_correct':novel,
                     'longest_correct_span':longest,'usefulness_pass':novel>=24 and longest>=8})
    rng=random.Random(81991); cipher=[rng.randrange(83)]
    for _ in range(97): cipher.append((cipher[-1]+rng.randrange(1,83))%83)
    texts=[''.join(rng.choice(ALPHABET) for _ in range(98)) for _ in range(256)]
    run,codes,_=fast([ALPHABET.index(ch) for text in texts for ch in text],cipher,'random256',step=98)
    assert run['visited']==256
    for text,code in zip(texts,codes,strict=True):
        zeros=zero_cuts(env,text,cipher,ALPHABET)
        assert (code==0)==(not zeros)
        if code: assert ALPHABET[code-1] in zeros
    # A constant plaintext cannot produce a repeat at a non-multiple83 gap.
    bad=[0,1,0]+list(range(3,98)); bad=[c%83 for c in bad]
    badrun,badcodes,_=fast([0]*98,bad,'constant',step=98)
    assert badcodes==b'\x01'
    passed=sum(r['usefulness_pass'] for r in rows)
    result={'status':'PASS' if passed>=3 else 'STOP_USEFULNESS_GATE','timestamp':datetime.now(timezone.utc).isoformat(),
            'source_SHA256':sha(Path(__file__).read_bytes()),'filter_SHA256':sha((ROOT/CPP).read_bytes()),
            'controls':rows,'usefulness_passes':passed,'required':3,'known_key_state_events':events,
            'genuine_nonzero_controls_retained':4,'random_window_oracle_matches':256,
            'contradictory_constant_rejected':True,'compiler':version,'compile_command':cmd,
            'inputs':inputs,'Eye_payload_accesses':0,'blind_full_recovery_credit':0}
    save('CONTROL.json',result); print(json.dumps(result,ensure_ascii=True),flush=True)

def actual():
    assert datetime.now(timezone.utc)<DEADLINE; ready()
    inputs=[]; env=library(inputs); packet=json.loads(load(WIRE,inputs))['messages']
    streams={name:packet[name]['values'][1:] for name in NAMES}; assert len(streams['east1'])==98
    upper=unicodedata.normalize('NFC',load(SOURCE,inputs).decode()).upper(); allowed=set(ALPHABET[:-1])
    sources={'L':''.join(ch for ch in upper if ch in allowed),
             'S':' '.join(''.join(ch if ch in allowed else ' ' for ch in upper).split())}
    start=time.monotonic(); scans=[]; samples=[]; candidates=[]
    for fmt,source in sources.items():
        remaining=min(300-(time.monotonic()-start),(DEADLINE-datetime.now(timezone.utc)).total_seconds())
        if remaining<=0:
            scans.append({'format':fmt,'total':len(source)-97,'visited':0,'survivors':0,'capped':True}); continue
        run,codes,offsets=fast([ALPHABET.index(ch) for ch in source],streams['east1'],fmt,cap=remaining)
        scans.append({'format':fmt,'source_length':len(source),'UTF8_SHA256':sha(source.encode()),**run})
        candidates.extend((fmt,pos) for pos in offsets)
        # Fixed evenly-spaced sample of the visited prefix; no search/selection by result.
        indices=sorted(set(i*(len(codes)-1)//63 for i in range(64))) if codes else []
        for pos in indices:
            text=source[pos:pos+98]; zeros=zero_cuts(env,text,streams['east1'],ALPHABET); code=codes[pos]
            assert (code==0)==(not zeros)
            if code: assert ALPHABET[code-1] in zeros
        samples.append({'format':fmt,'checked':len(indices),'positions':indices,'status':'PASS'})
    analyze_start=time.monotonic(); trials=[]; reading=[]; unknown=[]; arrays=0
    projection_path=GEN/'PROJECTIONS.jsonl.gz'; assert not projection_path.exists()
    with gzip.open(projection_path,'wt',encoding='utf-8') as full:
        for fmt,pos in candidates:
            if time.monotonic()-analyze_start>=120 or datetime.now(timezone.utc)>=DEADLINE:
                unknown.append({'format':fmt,'start':pos}); continue
            text=sources[fmt][pos:pos+98]
            model=env['analyze'](ALPHABET,[{'text':text,'cipher':streams['east1']}])
            trial={'format':fmt,'start':pos,'text_UTF8_SHA256':sha(text.encode()),
                   'status':model['status'],'dimension':model['observed_dimension'],
                   'active_letters':model['used_letters'],'certificate':model['certificate']}
            trials.append(trial)
            if model['status'].startswith('IMPOSSIBLE_'): continue
            # Complete shared opening constraints, not independent evidence.
            assert streams['west1'][:24]==streams['east1'][:24]==streams['east2'][:24]
            for name,cipher in streams.items():
                trace=env['decode'](model,cipher,name); arrays+=1
                chars=[r['letter'] for r in trace['events']]
                mask=98 if name=='east1' else 24 if name in ('west1','east2') else 15
                spans=span_rows(chars,mask)
                if spans: reading.append({'format':fmt,'start':pos,'message':name,'spans':spans})
                full.write(json.dumps({'format':fmt,'start':pos,'model':model,'message':name,
                                       'trace':trace},ensure_ascii=False,separators=(',',':'))+'\n')
    save('SCANS.json',scans); save('SAMPLE_CHECK.json',samples); save('SURVIVOR_TRIALS.json',trials)
    save('READING_SPANS.json',reading); save('UNPROCESSED.json',unknown)
    capped=any(r['capped'] for r in scans) or bool(unknown)
    result={'status':'CAPPED_INCOMPLETE' if capped else 'COMPLETE_CHECK_READING' if reading else 'COMPLETE_NO_READING',
            'timestamp':datetime.now(timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,
            'inputs':inputs,'source_formats':2,'windows_total':sum(r['total'] for r in scans),
            'windows_visited':sum(r['visited'] for r in scans),'zero_cut_filter_survivors':len(candidates),
            'analyzed_survivors':len(trials),'unprocessed_survivors':len(unknown),
            'compatible_partial_models':sum(not r['status'].startswith('IMPOSSIBLE_') for r in trials),
            'projection_arrays':arrays,'reading_items':len(reading),
            'reading_characters':sum(len(s['text']) for r in reading for s in r['spans']),
            'plaintext_full_reencryptions':0,'fitted_solver_runs':0,'SIGNAL':'PENDING_HUMAN_READING' if reading else False,
            'all_nine_exposed_no_holdout':True}
    save('RESULT.json',result); print(json.dumps(result),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['controls','actual'])
    {'controls':controls,'actual':actual}[parser.parse_args().mode]()
