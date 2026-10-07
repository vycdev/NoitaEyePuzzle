"""Independent canonical frozen-dictionary encoder controls; generated data only."""
import hashlib
import itertools
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

OUT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,data):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(data,f,indent=2);f.write('\n')

def encode(text,m,cap):
    table={(c,):c for c in range(m)};out=[];inserted=[];i=0
    while i<len(text):
        j=i+1
        while j<len(text) and tuple(text[i:j+1]) in table:j+=1
        phrase=tuple(text[i:j]);out.append(table[phrase]);added=False
        if j<len(text) and len(table)<cap:
            extension=tuple(text[i:j+1]);assert extension not in table
            table[extension]=len(table);added=True
        inserted.append(added);i=j
    return out,inserted

def decode(codes,m,cap):
    table={c:(c,) for c in range(m)};old=None;out=[]
    for c in codes:
        if c in table:word=table[c]
        elif old is not None and c==len(table) and len(table)<cap:word=old+(old[0],)
        else:raise ValueError('Unavailable code')
        out.extend(word)
        if old is not None and len(table)<cap:table[len(table)]=old+(word[0],)
        old=word
    return tuple(out)

def repeated(codes):
    positions={}
    for i,pair in enumerate(zip(codes,codes[1:])):positions.setdefault(pair,[]).append(i)
    return [v for v in positions.values() if len(v)>1]

def check(text,m,cap):
    codes,insertion=encode(text,m,cap)
    assert decode(codes,m,cap)==tuple(text)
    assert all(0<=c<cap for c in codes)
    records=0
    for h in [0,1]:
        visible=codes[h:]
        for positions in repeated(visible):
            i=positions[0]
            assert cap-m<=h+i,(m,cap,codes,h,i)
            assert not insertion[h+i]
            records+=1
    return records

def main():
    menu={'exhaustive':[{'m':2,'lengths':[0,10],'capacities':[2,8]}, {'m':3,'lengths':[0,7],'capacities':[3,9]}],
        'h':[0,1],'random_seed':2026100719,'large':{'m':[60,79,83],'capacity':83,'texts_per_m':4,'length':2000},
        'fixed':'binary alternating repeated text with cap=m must exhibit repeated pairs; no-freeze equivalent large capacity must not.'}
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':sha(Path(__file__)),
        'menu':menu,'hypothesis':'A repeated pair with first zero-based start i after h hidden preceding codes requires C-m <= h+i in canonical LZW that appends at every nonterminal output until reaching C, then freezes permanently. No internal resets or relabeling. Generated data only.'})
    save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})
    checks=0;repeated_records=0
    for m,last in [(2,10),(3,7)]:
        for n in range(last+1):
            for text in itertools.product(range(m),repeat=n):
                for cap in range(m,m+7):
                    repeated_records+=check(text,m,cap);checks+=1
    rng=random.Random(2026100719);large=[]
    for m in [60,79,83]:
        bodies=[]
        for _ in range(4):
            text=[rng.randrange(m) for _ in range(2000)]
            repeated_records+=check(text,m,83)
            codes,_=encode(text,m,83);bodies.append(codes)
        labels=set(c for b in bodies for c in b)
        starts=[v[0] for b in bodies for v in repeated(b)]
        assert starts and m>=len(labels)-min(starts)
        large.append({'initial_entries':m,'capacity':83,'union_labels':len(labels),'earliest_repeated_pair_start':min(starts),'minimum_from_pair_and_support':max(1,len(labels)-min(starts))})
    text=tuple([0,1]*20)
    frozen,_=encode(text,2,2);growing,_=encode(text,2,100)
    assert repeated(frozen) and not repeated(growing)
    save('RESULT.json',{'status':'PASS','source_sha256':sha(Path(__file__)),
        'exhaustive_roundtrip_cases':checks,'checked_repeat_records_with_h0_h1':repeated_records,
        'large_generated_suites':large,'freeze_negative_control':'Repeated pairs exist when table is full initially; the unbounded no-repeat theorem would falsely reject this encoder.',
        'scope':'Generated canonical encoders, independently literal decoder; no Eye/source-book data. Pair/support lower bound is necessary only, not sufficient.'})
    print(json.dumps({'status':'PASS','cases':checks,'repeat_records':repeated_records}))

if __name__=='__main__':
    if sys.flags.optimize:raise ValueError('Optimized Python')
    main()
