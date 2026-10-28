"""Exact-model controls and bounded prefix-feasibility jobs; single CP worker."""
import sys
sys.dont_write_bytecode = True
import json,sys,time,os
from pathlib import Path
from anchor_site_crib_run_20261028 import ROOT,OUT,GEN,clock,pin,ENV
from anchor_site_crib_exact_20261028 import solve
from anchor_site_crib_audit_20261028 import legal,encrypt,decrypt

def controls():
    clock('Before exact moving-card model controls');rows=[]
    for i in range(2):
        truth=json.loads((GEN/'answers'/f'development_{i}.json').read_text());p=json.loads((GEN/'inputs'/f'development_{i}_opening.json').read_text())
        r=solve(p,30,'full',truth['key'],fixed_key=True)
        assert r['status']=='OPTIMAL';k=r['solutions'][0];assert legal(k,p['A']) and encrypt(k,k['plaintext'])==p['ciphertext'] and k['plaintext']==truth['plaintext']
        r.pop('solutions');rows.append(dict(case=i,test='fixed true key with latent suffix',**r))
        bad=json.loads(json.dumps(p));bad['known'][1][0]=(bad['known'][1][0]+1)%p['A']
        r=solve(bad,30,'prefix');assert r['status']=='INFEASIBLE';r.pop('solutions');rows.append(dict(case=i,test='reset contradiction',**r))
    with (OUT/'EXACT_CONTROLS.json').open('x') as f:json.dump(dict(rows=rows,clock=clock('Exact controls checkpoint')),f,indent=2)
    print(json.dumps(rows),flush=True)

def batch(tag,seconds,names,mode='prefix',limit=1):
    clock('Before '+tag);rows=[]
    for name in names:
        assert clock(tag+' before '+name)['remaining_s']>seconds+120
        p=json.loads((GEN/'inputs'/f'{name}.json').read_text());r=solve(p,seconds,mode,enumerate_limit=limit)
        op=GEN/'outputs'/f'{tag}_{name}.json'
        with op.open('x') as f:json.dump(r,f,separators=(',',':'))
        q=r.pop('solutions');rows.append(dict(name=name,found_keys=len(q),output=pin(op),**r));print(json.dumps(rows[-1]),flush=True)
        clock(tag+' '+name+' checkpoint')
    with (OUT/(tag.upper()+'.json')).open('x') as f:json.dump(dict(rows=rows,seconds_per_case=seconds,mode=mode,clock=clock(tag+' checkpoint')),f,indent=2)

if __name__=='__main__':
    if sys.argv[1]=='controls':controls()
    else:batch(sys.argv[1],float(sys.argv[2]),sys.argv[3:])
