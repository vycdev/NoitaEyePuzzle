"""Independent replay, exact-uniform source comparison and toy output sums."""
import itertools,json,math
import numpy as np
from common import ROOT,save,clock,digest,history
from source448 import Source,markov_evidence
from experiment448 import OLD,read,logfraction

def toy_output_sum():
    # Direct DP probability for a manufactured toy output:
    # common first base x; latent next base y observed through two edits u,v;
    # motif copied twice; BE copy; distinct fork pair. Sum every possible
    # observed output (3**7) and compare direct latent enumeration.
    tables=[np.asarray([.2,.5,.3]),np.asarray([.1,.2,.7,.4,.5,.1,.3,.2,.5])]
    total=0.;maximum=0.
    for x,u,v,m,be,f0,f1 in itertools.product(range(3),repeat=7):
        emission=np.zeros((1,2,3));emission[0,0,x]=1.
        for y in range(3):emission[0,1,y]=(.88 if u==y else .06)*(.88 if v==y else .06)
        evidence=markov_evidence(tables,emission)[0]
        result=evidence*tables[0][m]*tables[0][be]/6 if f0!=f1 else 0.
        direct=sum(tables[0][x]*tables[1][3*x+y]*(.88 if u==y else .06)*(.88 if v==y else .06) for y in range(3))*tables[0][m]*tables[0][be]/6 if f0!=f1 else 0.
        maximum=max(maximum,abs(result-direct));total+=result
    assert abs(total-1)<1e-12 and maximum<1e-15
    return dict(outputs=3**7,normalizer=total,max_DP_vs_latent_abs_error=maximum)

def independent_reencrypt(key,bodies):
    # Card array and explicit cycle assignment; no imported encoder/scatter.
    output=[]
    for body in bodies:
        deck=list(key['deck']);row=[]
        for token in body:
            row.append(deck[key['read'][token]])
            new=[None]*key['n']
            for destination,source in enumerate(key['actions'][token]):new[destination]=deck[source]
            deck=new
        output.append(row)
    return output

def main():
    clock('AUDIT_before');hist=history();uniform=Source(dict(log2_tables=[[math.log2(1/3)]*3**n for n in range(1,6)]));errors=[];cases=0
    for tag in (436100000,436100001):
        res=json.loads((OLD/f'generated/solver/case{tag}.output.json').read_text());p=json.loads((OLD/f'generated/solver/packet{tag}.input.json').read_text())['params']
        for row in res['classes']:
            got=uniform.score(p,hist.split(row['plaintext'],p['lengths']));want=logfraction(row['source'])
            assert got==want or abs(got-want)<1e-9
            if math.isfinite(got):errors.append(abs(got-want))
            cases+=1
    certificates=[];emitted=0
    certroot=ROOT/'generated/certificates'
    for path in sorted(certroot.glob('*.json')) if certroot.exists() else []:
        row=json.loads(path.read_text());ct=row['ciphertext']
        for field in ('planted','returned'):
            witness=row[field];assert independent_reencrypt(witness['key'],witness['plaintext'])==ct
            emitted+=sum(map(len,witness['plaintext']))
        difference=[(b,t) for b,(x,y) in enumerate(zip(row['planted']['plaintext'],row['returned']['plaintext'])) for t,(a,c) in enumerate(zip(x,y)) if a!=c]
        assert difference==[tuple(x) for x in row['residual']]
        certificates.append(dict(path=str(path.relative_to(ROOT)),sha256=digest(path)))
    seals=0
    for sealpath in list(ROOT.glob('*_SEAL.json'))+list((ROOT/'generated/solver').glob('*_SEAL.json')):
        row=json.loads(sealpath.read_text())
        for f,h in row['files'].items():assert digest(ROOT/f)==h,(sealpath.name,f)
        seals+=1
    for name in ('KERNEL_PINS','P0_PLAN','FREEZE'):
        path=ROOT/(name+'.json')
        if not path.exists():continue
        row=json.loads(path.read_text())
        if row.get('status')=='NOT RUN':continue
        for f,h in row['files'].items():assert digest(ROOT/f)==h,(name,f)
    original=read('FROZEN_REFERENCE_PINS.json')
    assert digest(OLD/'FREEZE.json')==original['original436_freeze_sha256']
    for row in original['files']:assert digest(OLD/row['path'])==row['sha256'],row['path']
    save('FINAL_AUDIT.json',dict(status='PASS',uniform_classes=cases,uniform_positive_classes=len(errors),uniform_max_log2_error=max(errors),
        toy=toy_output_sum(),independent_certificates=len(certificates),independent_emitted_characters=emitted,certificate_files=certificates,seals_verified=seals,
        checkpoint=clock('AUDIT_checkpoint')))

if __name__=='__main__':main()
