"""Physical census and exact source reduction; saved-case execution is gated.

The original saved census has a binding FAILED_CONTROL and cannot be resumed
under the original stop rule. This module's independent functions are useful
for synthetic development, but it deliberately exposes no saved-census CLI.
"""
from fractions import Fraction
from pathlib import Path
import json, subprocess, sys
import audit_route as route
P=Path(__file__).resolve().parent

def split(flat,lengths):
    out=[];i=0
    for n in lengths:out.append(flat[i:i+n]);i+=n
    if i!=len(flat):raise ValueError('body geometry')
    return out

def physical_validate(packet,row):
    n=packet['params']['n'];bank=row['bank'];s=row['shuffle'];pairs=row['pairs'];text=row['text']
    if sorted(s)!=list(range(n)) or len(set(bank))!=3 or bank!=sorted(bank):raise ValueError('key domain')
    if len(pairs)!=3:raise ValueError('action count')
    inv=[]
    for a,(x,y) in enumerate(pairs):
        if not 0<=x<y<n:raise ValueError('swap')
        u=s.copy();u[x],u[y]=u[y],u[x]
        if bank[a] in [u[r] for r in bank]:raise ValueError('double output restriction')
        v=[0]*n
        for dest,src in enumerate(u):v[src]=dest
        inv.append(v)
    bodies=split(text,[len(x) for x in packet['ciphertext']]);out=[]
    for body in bodies:
        pos=list(range(n));cs=[]
        for a in body:
            if a not in range(3):raise ValueError('symbol')
            cs.append(pos.index(bank[a]));pos=[inv[a][x] for x in pos]
        out.append(cs)
    if out!=packet['ciphertext'] or route.canonical(text)!=tuple(row['class']):raise ValueError('witness mismatch')

def enumerate_packet(packet,binary):
    c=packet['ciphertext'];n=packet['params']['n']
    if n not in (5,7) or not c or any(not b for b in c):raise ValueError('domain')
    x=f'{n} {len(c)}\n'+''.join(f'{len(b)} '+ ' '.join(map(str,b))+'\n' for b in c)
    p=subprocess.run([str(binary)],input=x,capture_output=True,text=True,check=True)
    if not p.stderr.startswith('complete classes='):raise RuntimeError('not exhausted')
    result={};witnesses={}
    for line in p.stdout.splitlines():
        row=json.loads(line);physical_validate(packet,row);t=tuple(row['class'])
        if t in result:raise ValueError('duplicate class')
        result[t]={tuple(r[:3]):r[3] for r in row['coefficients']};witnesses[t]=row
    return result,witnesses

def reduce_source(packet,classes,coefficient=route.tc_mass):
    sys.path.insert(0,str(P.parent/'language_prior_rung_c_n7_exhaustive_20261030'))
    from source_probability import probability # shared, not independent source validation
    lengths=packet['params']['lengths']
    return route.reduce_classes(classes,lambda text:probability(packet['params'],split(list(text),lengths)),coefficient)

def serialise(classes,reduced):
    return [{'plaintext':list(t),'coefficients':[[*state,count] for state,count in sorted(classes[t].items())],
             'class_mass':str(reduced[t][0]),'source_likelihood':str(reduced[t][1]),'A_weight':str(reduced[t][2])} for t in sorted(classes)]

def saved_census_authorized():
    receipt=json.loads((P/'CONTROL.json').read_text())
    if receipt['status']=='FAILED_CONTROL':raise RuntimeError('FAILED_CONTROL: frozen rule stops saved census')
    raise RuntimeError('no frozen end-to-end control/sealing protocol is implemented')
