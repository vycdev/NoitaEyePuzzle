"""Independent explicit moving-deck replay and sealed synthetic evaluation."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json,hashlib,sys,math
from anchor_site_crib_run_20261028 import ROOT,OUT,GEN,clock,pin

def legal(k,A):
    r,z,phi=k['read'],k['dest'],k['phi']
    return (len(r)==A and len(z)==A and sorted(phi)==list(range(83)) and len(set(r))==A and
            all((x+1)%83 not in r for x in r) and all(0<=x<83 for x in r+z) and
            all(v not in r and v!=(x+1)%83 for x,v in zip(r,z)))
def encrypt(k,rows):
    outputs=[]
    for pt in rows:
        d=[-1]*83
        for c,x in enumerate(k['phi']):d[x]=c
        out=[]
        for a in pt:
            out.append(d[k['read'][a]]);d=d[-1:]+d[:-1]
            x,z=(k['read'][a]+1)%83,k['dest'][a];d[x],d[z]=d[z],d[x]
        outputs.append(out)
    return outputs

def decrypt(k,rows):
    outputs=[];bank={r:a for a,r in enumerate(k['read'])}
    for ct in rows:
        d=[-1]*83
        for c,x in enumerate(k['phi']):d[x]=c
        pt=[]
        for c in ct:
            x=d.index(c)
            if x not in bank:return None
            a=bank[x];pt.append(a);d=d[-1:]+d[:-1]
            x,z=(x+1)%83,k['dest'][a];d[x],d[z]=d[z],d[x]
        outputs.append(pt)
    return outputs

def audit(tags,outname):
    clock('Before '+outname+' sealing and evaluation')
    receipts=[json.loads((OUT/(tag.upper()+'.json')).read_text()) for tag in tags]
    entries=[r for receipt in receipts for r in receipt['rows']]
    seal=dict(outputs=[r['output'] for r in entries],clock=clock(outname+' outputs sealed before answer evaluation'))
    with (OUT/(outname.upper()+'_SEAL.json')).open('x') as f:json.dump(seal,f,indent=2)
    rows=[]
    for e in entries:
        name=e['name'];suite,ident,level=name.split('_');p=json.loads((GEN/'inputs'/f'{name}.json').read_text())
        r=json.loads((ROOT/e['output']['path']).read_text());truth=json.loads((GEN/'answers'/f'{suite}_{ident}.json').read_text())
        assert encrypt(truth['key'],truth['plaintext'])==p['ciphertext']
        verified=False;correct=None;components=None
        if r['status']=='SAT':
            assert legal(r,p['A']);pt=decrypt(r,p['ciphertext']);assert pt==r['plaintext'];assert encrypt(r,pt)==p['ciphertext']
            assert all(row[:len(k)]==k for row,k in zip(pt,p['known']))
            correct=sum(a==b for x,y in zip(pt,truth['plaintext']) for a,b in zip(x,y));verified=True
            off=r['phi'][0];offtrue=truth['key']['phi'][0]
            components={component:dict(correct=sum((x-off)%83==(y-offtrue)%83 for x,y in zip(r[component],truth['key'][component])),total=len(r[component])) for component in ['read','dest','phi']}
        anchored=set(a for row in p['known'] for a in row);unanchored=set(range(p['A']))-anchored;active=set(a for row in truth['plaintext'] for a in row)&unanchored
        U=len(unanchored);u=len(active)
        rows.append(dict(name=name,language=truth['language'],level=level,status=r['status'],seconds=r['seconds'],known=sum(map(len,p['known'])),
            correct_characters=correct,accuracy=correct/1027 if correct is not None else None,success_98=verified and correct>=1007,exact=correct==1027,
            equivalent_certificate='legal candidate and planted keys independently re-encrypt all9 ciphertexts exactly' if verified else None,
            normalized_component_agreement=components,unanchored_names=U,used_unanchored_names=u,
            certified_key_orbit_lower_bound=str(math.factorial(U)),certified_plaintext_orbit_lower_bound=str(math.factorial(U)//math.factorial(U-u)),
            counting_scope='post-answer planted witness; exact naming subgroup orbit lower bound, not exhaustive global count;83 rotations additional without gauge',
            global_counts='UNKNOWN',globally_forced_entries='UNKNOWN after phi0=0 gauge; no absolute coordinate fixed before gauge'))
    result=dict(rows=rows,independent_physical_replay='PASS',clock=clock(outname+' checkpoint'))
    with (OUT/(outname.upper()+'.json')).open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps([{k:r[k] for k in ['name','status','correct_characters','success_98','unanchored_names','certified_plaintext_orbit_lower_bound']} for r in rows]),flush=True)
if __name__=='__main__':audit(sys.argv[2:],sys.argv[1])
