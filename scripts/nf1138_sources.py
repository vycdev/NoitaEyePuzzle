"""Fresh synthetic A27 puzzle plants and pinned strict block-shuffle nulls."""
from nf1138_circuit import *
import ctypes
import numpy as np
# Extract pure functions only: the old common modules create/write old paths.
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/rj1130_sources.py',{'base_source','strict_null'},globals())

def plant(case,seed):
    (pt,windows),copies=base_source(seed,None);k=case%4
    witness=next(r['strong']['first49_plaintext']for r in read(ROOT/'results/rejoin93_1130_20261106/REJOIN1130.json')['rows']if r['model']=='STABLE_EXTRACT'and r['mechanical']==k)
    for j in [0,1]:pt[j][:49]=witness[j]
    pt[2][:24]=pt[0][:24];pt[2][24]=next(a for a in range(27)if a not in [pt[0][24],pt[1][24]])
    for j in range(3,9):pt[j][:2]=pt[0][:2];pt[j][2]=next(a for a in range(27)if a!=pt[0][2])
    assert all(lcp(pt[i],pt[j])==f for i,j,f in TREE)
    naming=list(range(83));random.Random(seed).shuffle(naming);ct=literal_encode('STABLE_EXTRACT',k,naming,pt)
    assert literal_decode('STABLE_EXTRACT',k,naming,ct)==pt
    assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
    assert all(pt[i][s:s+n]==pt[j][t:t+n]for i,s,j,t,n in copies)
    return dict(seed=seed,case=case,model='STABLE_EXTRACT',key=dict(mechanical=k,naming=naming),plaintext=pt,ciphertext=ct,copies=copies,windows=windows,source_law='Uniform synthetic A27 with inherited1054opening/copy geometry plus fixed1130first49rejoin witness and disclosed opening repairs. No natural-language recovery calibration.')

def generate():
    subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
    parents=[]
    for c in range(2):
        p=plant(c,1138100000+c);parents.append(p);write(G/f'answers/plant_{c}.json',p);write(G/f'inputs/plant_{c}.json',dict(ciphertext=p['ciphertext']))
    nulls=[]
    for c in range(4):
        nc,prov=strict_null(parents[c%2]['ciphertext'],1138150000+c)
        write(G/f'inputs/null_{c}.json',dict(ciphertext=nc));write(G/f'answers/null_{c}.json',dict(seed=1138150000+c,parent=c%2,provenance=prov));nulls.append(dict(seed=1138150000+c,parent=c%2,input=pin(G/f'inputs/null_{c}.json'),changes=prov['changes'],fixed_positions=prov['fixed_positions']))
    write(R/'SYNTHETIC_INPUTS1138.json',dict(plants=[dict(seed=p['seed'],input=pin(G/f'inputs/plant_{c}.json'),answer=pin(G/f'answers/plant_{c}.json'))for c,p in enumerate(parents)],nulls=nulls,used_ids=[],no_public_source_consumed=True))
