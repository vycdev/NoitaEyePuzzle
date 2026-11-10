"""Independent scalar implementation of the note's finite card-action puzzle.

Only serialized public known-key packets supply the fixed site/action tables;
the written notes supply chronology and the source-prefix interpretation.
No earlier encrypter, decoder or root implementation is used.
"""
from cr1242_io import *
from cr1242_stage0 import dump
import random

def split(a,lengths):
    out=[];p=0
    for n in lengths: out.append(a[p:p+n]);p+=n
    assert p==len(a)
    return out

def packet(i):
    a=list(map(int,read(f'generated/cr1242/known_{i}_input.txt','allowed known-key serialized model packet').split()))
    assert a[0]==1238
    lengths=a[1:10];n=sum(lengths);k=a[10];pos=14
    key=a[pos:pos+83];pos+=83
    supplied=a[pos:pos+k];pos+=k
    classes=split(a[pos:pos+n],lengths);pos+=n
    ct=split(a[pos:pos+n],lengths);pos+=n
    sites=[];actions=[]
    for z in range(27):
        sites.append(a[pos]);pos+=1
        actions.append(a[pos:pos+83]);pos+=83
    windows=[]
    if pos<len(a):
        count=a[pos];pos+=1
        for _ in range(count): windows.append(a[pos:pos+5]);pos+=5
    assert pos==len(a),(pos,len(a))
    assert sorted(key)==list(range(83))
    assert len(set(sites))==27
    assert all(sorted(v)==list(range(83)) for v in actions)
    output=read(f'generated/cr1242/known_{i}_output.txt','allowed known-key expected output data').decode().splitlines()
    assert output[0].split()[0]=='SAT'
    outkey=list(map(int,output[1].split()));class_values=list(map(int,output[2].split()))
    assert outkey==key and len(class_values)==k
    plain=[class_values[v] for row in classes for v in row]
    return dict(lengths=lengths,key=key,classes=classes,ct=ct,sites=sites,actions=actions,
                plain=split(plain,lengths),windows=windows,flags=a[10:14])

def encrypt(plain,key,sites,actions):
    result=[]
    for body in plain:
        h=key.copy();ct=[]
        for z in body:
            ct.append(h[sites[z]])
            h=[h[x] for x in actions[z]]
        result.append(ct)
    return result

def decrypt(ct,key,sites,actions):
    invsite={x:z for z,x in enumerate(sites)};result=[]
    for body in ct:
        h=key.copy();plain=[]
        for c in body:
            # A lookup among the 27 legal emissions rejects invalid symbols.
            emissions={h[s]:z for s,z in invsite.items()}
            if c not in emissions: raise ValueError('glyph outside legal reader bank')
            z=emissions[c];plain.append(z);h=[h[x] for x in actions[z]]
        result.append(plain)
    return result

def inverse_encrypt(plain,key,sites,actions):
    # Independent inverse-state route, rather than gathering an H row.
    invactions=[]
    for a in actions:
        inv=[0]*83
        for x,y in enumerate(a): inv[y]=x
        invactions.append(inv)
    out=[]
    for body in plain:
        locations=list(range(83));ct=[]
        for z in body:
            original=locations.index(sites[z]);ct.append(key[original])
            locations=[invactions[z][x] for x in locations]
        out.append(ct)
    return out

def products(plain,actions):
    rows=[]
    for body in plain:
        p=list(range(83));ps=[p]
        for z in body:
            p=[p[x] for x in actions[z]];ps.append(p)
        rows.append(ps)
    return rows

def legal(plain,classes,actions,bridge=True):
    values={}
    for body,row in zip(plain,classes):
        for z,k in zip(body,row):
            if k in values and values[k]!=z: return False
            values[k]=z
    if bridge:
        p=products(plain,actions)
        if p[5][54]!=p[7][58] or plain[5][54]!=plain[7][58]: return False
    return True

if __name__=='__main__':
    checkpoint('stage2_model_start')
    rows=[];tables={};packets=[]
    for i in range(28):
        p=packet(i);packets.append(p)
        dec=decrypt(p['ct'],p['key'],p['sites'],p['actions'])
        enc=encrypt(p['plain'],p['key'],p['sites'],p['actions'])
        inv=inverse_encrypt(p['plain'],p['key'],p['sites'],p['actions'])
        def raw(x): return bytes(v for b in x for v in b)
        assert raw(dec)==raw(p['plain']) and raw(enc)==raw(p['ct']) and raw(inv)==raw(p['ct'])
        assert legal(p['plain'],p['classes'],p['actions'])
        digest=hashlib.sha256(bytes(p['sites'])+bytes(v for a in p['actions'] for v in a)).hexdigest()
        tables[digest]=dict(sites=p['sites'],actions=p['actions'])
        rows.append(dict(case=i,characters=sum(p['lengths']),plaintext_agreement=True,ciphertext_agreement=True,independent_inverse_replay=True,source_and_full_bridge=True,table_sha256=digest))
    rng=random.Random(1242000000100);random_rows=[]
    for i in range(200):
        p=packets[i%28];key=list(range(83));rng.shuffle(key)
        ct=encrypt(p['plain'],key,p['sites'],p['actions'])
        assert decrypt(ct,key,p['sites'],p['actions'])==p['plain']
        assert inverse_encrypt(p['plain'],key,p['sites'],p['actions'])==ct
        random_rows.append(dict(case=i,packet=i%28,exact=True))
    faults=[]
    for i in range(4):
        p=packets[i];ct=[b.copy() for b in p['ct']]
        legal_first={p['key'][s] for s in p['sites']}
        ct[0][0]=next(c for c in range(83) if c not in legal_first)
        try: decrypt(ct,p['key'],p['sites'],p['actions']);rejected=False
        except ValueError: rejected=True
        assert rejected
        faults.append(dict(case=i,fault='first glyph moved outside known legal reader bank',rejected=True))
    dump('MODEL_CONTROLS1242.json',dict(utc=utc(),known_packets=rows,characters=sum(v['characters'] for v in rows),faults=faults,random_keys=random_rows,table_variants=len(tables),seed=1242000000100))
    (ROOT/'generated/cr1242/model_tables.json').write_text(json.dumps(tables))
    dump('MODEL_FREEZE1242.json',dict(utc=utc(),code_sha256=hashlib.sha256(read(__file__,'own independent model source freeze')).hexdigest(),chronology='Each body resets H=key. Emit H(site[z]), then H_new[x]=H_old[A[z][x]].',source='opening/mask and actual S3 inner-letter equality classes; complete 83-coordinate product equality before body5/cell54 and body7/cell58; equal inner entry letters',table_origin='Data-only serialized tables from 28 specified known-key packets. Neither note gives the 2241 table entries, so a note-only numeric reconstruction is underdetermined; this is explicitly separated from independent chronology and decoder implementation.',table_sha256s=sorted(tables),known_key_agreement=28,faults_rejected=4,random_roundtrips=200,gate_credit=0))
    print('Known packets28/28, characters',sum(v['characters'] for v in rows),'faults4/4, random200/200, table variants',len(tables))
    checkpoint('stage2_model_implementation_frozen')
