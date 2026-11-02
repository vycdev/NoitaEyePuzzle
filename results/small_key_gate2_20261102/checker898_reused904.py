"""Separately written physical checker. No encoder or native solver imports.

Only task-owned synthetic serialized files and frozen model arrays are inputs.
"""
import os,sys,json,hashlib,time,math,collections
from pathlib import Path
for x in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[x]='1'
import numpy as np
R=Path(__file__).resolve().parent;G=R/'generated';L=[98,102,117,101,136,123,118,119,113]
def load(p):return json.loads((R/p).read_text())
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def setup(key):
    A=key['A'];word=key['w'];bank=[83*j//A for j in range(A)];non=[p for p in range(83) if p not in set(bank)]
    ordered=sorted(enumerate(word),key=lambda x:(x[1],x[0]));faces=[]
    for col,_ in ordered:
        for rank in range(col,83,6):faces.append((key['mul']*rank+key['off'])%83)
    swaps=[]
    for a in range(A):
        exchange={}
        for sites in [bank[:14],non[:13]]:
            n=len(sites);pairs=[];remaining=set(range(n))
            for at in range(word[(a+1)%6],word[(a+1)%6]+n):
                x=at%n;y=(a+word[a%6]-x)%n
                if x!=y and x in remaining and y in remaining:
                    pairs.append((sites[x],sites[y]));remaining.remove(x);remaining.remove(y)
                    if len(pairs)==3:break
            for x,y in pairs:exchange[x]=y;exchange[y]=x
        swaps.append(exchange)
    return bank,faces,swaps
def physical(packet,key,decrypt=False):
    bank,faces,swaps=setup(key);A=key['A'];index={p:j for j,p in enumerate(bank)};out=[]
    for body in packet:
        loc={c:p for p,c in enumerate(faces)};text=[];observed=[]
        for i,value in enumerate(body):
            name=sum(v+1 for v in text[-3:])
            if decrypt:
                if loc[value] not in index:return None
                a=(index[loc[value]]-name)%A;emitted=value
            else:
                a=value;site=bank[(a+name)%A];emitted=next(c for c,p in loc.items() if p==site)
            observed.append(emitted);text.append(a)
            rule={} if i<3 else swaps[text[i-3]]
            loc={c:rule.get((p-1)%83,(p-1)%83) for c,p in loc.items()}
        out.append(text if decrypt else observed)
    return out
def score(pt,A):
    lp=np.load(G/f'lm{A}.npy');ans=[]
    for body in pt:
        for i in range(3,len(body)):
            a,b,c,d=body[i-3:i+1];ans.append(float(lp[((a*A+b)*A+c)*A+d]))
    return math.fsum(ans)
def verify(cipher,key,text=None):
    pt=physical(cipher,key,True);assert pt is not None
    assert physical(pt,key)==cipher
    if text is not None:assert pt==text
    return pt

def run():
    t=time.monotonic();counts=collections.Counter();rows=[]
    # Exact named keys do not depend on the production encoder's composition.
    r0=load('R0.json');plants=[json.loads(x) for x in (G/'R0_plants.jsonl').read_text().splitlines()]
    for r,p in zip(r0['rows'],plants):
        pt=verify(p['ciphertext'],r['best_key'],p['plaintext']);assert r['found']==1 and r['best_key']==p['key']
        counts['R0_reencryptions']+=1
    assert counts['R0_reencryptions']==r0['success']==16
    for r in load('PILOT_RANKS.json')['rows']:
        p=load(f'generated/pilot_answers/{r["case"]}.json');verify(p['ciphertext'],p['key'],p['plaintext']);assert abs(score(p['plaintext'],p['key']['A'])-r['score'])<1e-7
        counts['post_seal_rank_diagnostic_reencryptions']+=1
    # Recount every serialized calibration row and every selected key.
    cal=load('NULL_CALIBRATION.json');byseed={r['seed']:r for r in cal['rows']}
    seen=set();null_counts=collections.Counter()
    for line in (G/'score_nulls.jsonl').read_text().splitlines():
        p=json.loads(line);s=p['search'];r=byseed[p['seed']];assert p['seed'] not in seen;seen.add(p['seed']);assert digest(p['ciphertext'])==r['input_hash']
        assert (s['score'] is not None and s['score']>=r['threshold'])==r['above_threshold']
        if s['best_key']:
            pt=verify(p['ciphertext'],s['best_key'],s['plaintext']);assert abs(score(pt,r['A'])-s['score'])<1e-7
            counts['calibration_reencryptions']+=1
        if p['kind']=='NONE':
            assert p['search']['best_key']==p['key'] and p['search']['plaintext']==p['plaintext']
        if p['kind']=='759':
            for b,(old,new) in enumerate(zip(p['parent'],p['ciphertext'])):
                assert collections.Counter(old)==collections.Counter(new)
                assert all(x!=y for x,y in zip(new,new[1:]))
                for j in range(L[b]):
                    pos=sum(L[:b])+j
                    if p['fixed'][pos]:assert old[j]==new[j]
                    elif p['mask'][pos]:assert new[j]==p['null_receipt']['permutation'][old[j]]
            counts['759_preservation_checks']+=1
        null_counts[(r['A'],r['kind'])]+=r['above_threshold'];counts['calibration_rows']+=1
    assert counts['calibration_rows']==1536
    # Frozen whole-message FRR independently rescored from source offsets.
    for A in [27,30]:
        c=load(f'generated/CALIBRATION{A}.json');s=load(f'SCORE{A}.json');seq=np.load(G/f'plantbook{A}.npy')
        assert hashlib.sha256(np.load(G/f'lm{A}.npy').tobytes()).hexdigest()==s['model_hash']
        for name in ['calibration','heldout']:
            for r in c[name]:
                flat=seq[r['offset']:r['offset']+1027].tolist();pt=[flat[sum(L[:b]):sum(L[:b+1])] for b in range(9)]
                assert abs(score(pt,A)-r['score'])<1e-7;counts['score_passages']+=1
        floor=min(r['score'] for r in c['calibration']);rej=sum(r['score']<floor for r in c['heldout'])
        assert abs(floor-s['threshold'])<1e-9 and rej==s['heldout_rejections']
    # Recount pilot and optional gate only after each whole-cohort seal exists.
    for stage in ['pilot','gate','exposed_gate']:
        if not (R/f'{stage.upper()}.json').exists():continue
        suite=load(f'{stage.upper()}.json');seal=load(f'{stage.upper()}_SEAL.json');sealmap={x['case']:x for x in seal['outputs']};ps=0;npop=0;capped=0
        commitment=load(f'{stage.upper()}_INPUT_COMMITMENT.json');answer_hashes={x['case']:x['sha256'] for x in commitment['answer_hashes']}
        assert seal['inputs_manifest_hash']==commitment['manifest_hash']
        for r in suite['rows']:
            case=r['case'];p=load(f'generated/{stage}_answers/{case}.json');op=f'generated/{stage}_outputs/{case}.json';s=load(op)
            assert hashlib.sha256((G/f'{stage}_answers/{case}.json').read_bytes()).hexdigest()==answer_hashes[case]
            assert hashlib.sha256((R/op).read_bytes()).hexdigest()==sealmap[case]['output_sha256']==r['output_hash']
            assert s['input_hash']==digest(load(f'generated/{stage}_inputs/{case}.json'))
            above=s['score'] is not None and s['score']>=r['threshold'];assert above==r['above_threshold']
            if s['best_key']:
                pt=verify(p['ciphertext'],s['best_key'],s['plaintext']);assert abs(score(pt,r['A'])-s['score'])<1e-7;counts[stage+'_reencryptions']+=1
            else:pt=None
            if r['kind']=='PLANT':
                seq=np.load(G/f'plantbook{r["A"]}.npy');start=p['source']['offset'];assert sum(p['plaintext'],[])==seq[start:start+1027].tolist()
                correct=0 if pt is None else sum(x==y for a,b in zip(pt,p['plaintext']) for x,y in zip(a,b));assert correct==r['correct']
                passed=not s['capped'] and correct>=1007 and s['best_key'] is not None and above;assert passed==r['pass'];ps+=passed
            else:
                positive=s['best_key'] is not None and above;assert positive==r['readable_by_frozen_rule'];npop+=positive
                assert r['pass']==(not s['capped'] and not positive)
            capped+=bool(s['capped']);counts[stage+'_rows']+=1
        assert ps==suite['plant_successes'] and npop==suite['null_above_threshold']
        success=ps>=(7 if stage=='pilot' else 3) and all(r['pass'] for r in suite['rows'] if r['kind']!='PLANT');assert success==suite['pass']
        label=('GATE_PASSED' if success else 'GATE_FAILED') if stage in ['gate','exposed_gate'] else ('PILOT_PASSED' if success else 'LANGUAGE_FAILS');assert label==suite['label']
        rows.append({'stage':stage,'label':label,'plant_successes':ps,'null_positives':npop,'capped':capped,'credited':stage!='exposed_gate'})
    # Confirm production cap rejects exhaustion credit and all freeze pins hold.
    assert load('CAP_CONTROLS.json')['passed']
    if (R/'GATE_FREEZE.json').exists():
        freeze=load('GATE_FREEZE.json')
        for name,expected in freeze['pins'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==expected,('FREEZE_PIN',name)
        assert hashlib.sha256((R/'GATE_PROTOCOL.md').read_bytes()).hexdigest()==freeze['protocol_sha256']
    if (R/'EXPOSED_GATE_FREEZE.json').exists():
        old=load('EXPOSED_GATE_FREEZE.json')
        for name,expected in old['pins'].items():assert hashlib.sha256((G/'exposed_gate_frozen_sources'/name).read_bytes()).hexdigest()==expected,('ARCHIVED_FREEZE_PIN',name)
        assert hashlib.sha256((R/'EXPOSED_GATE_PROTOCOL.md').read_bytes()).hexdigest()==old['protocol_sha256']
    result={'passed':True,'counts':dict(counts),'cohort_recounts':rows,'null_positive_counts':{f'{a}_{k}':v for (a,k),v in null_counts.items()},'seconds':time.monotonic()-t,'independent':'Separate physical card-position checker, no import of independent898/runtime898/native solver. All selected keys re-encrypted and every calibration/pilot/gate row recounted.'}
    (R/'RECHECK.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':run()
