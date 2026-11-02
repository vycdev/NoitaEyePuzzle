from nulls898 import *
import subprocess, statistics

def generate(stage):
    assert (ROOT/'SCORE.md').exists(),'SCORE_NOT_FROZEN'
    assert stage!='gate' or (ROOT/'GATE_PROTOCOL.md').exists(),'GATE_NOT_FROZEN'
    checkpoint(stage+'_generation_before');t=time.monotonic();manifest=[]
    for d in [f'{stage}_inputs',f'{stage}_answers',f'{stage}_outputs']:(G/d).mkdir(exist_ok=True)
    cases=8 if stage=='pilot' else 4
    for i in range(cases):
        A=27 if i<cases//2 else 30;seed=(89805000 if stage=='pilot' else read('REPLACEMENT_SETTINGS.json')['seed_base'])+i
        p=drawplant(A,seed,0 if stage=='pilot' else .85,.2 if stage=='pilot' else 1.)
        for kind,q in [('PLANT',p),('NONE',none(A,seed+1000)),('759',output759(p,seed+2000)),('UNIFORM',uniform(A,seed+3000))]:
            case=f'{stage}_{i}_{kind}';fixed=q['key']['w'][:4]+[-1]*2 if stage=='pilot' else [-1]*6
            inp={'case':case,'A':A,'kind':kind,'ciphertext':q['ciphertext'],'fixed':fixed}
            dump(f'generated/{stage}_inputs/{case}.json',inp)
            dump(f'generated/{stage}_answers/{case}.json',q)
            manifest.append({'case':case,'path':f'generated/{stage}_inputs/{case}.json','hash':digest(inp)})
    # Corpus provenance and independent book ranges are frozen before solving.
    dump(f'generated/{stage}_INPUTS.json',manifest)
    dump(f'{stage.upper()}_INPUT_COMMITMENT.json',{'count':len(manifest),'manifest_hash':digest(manifest),'score_protocol_hash':hashlib.sha256((ROOT/'SCORE.md').read_bytes()).hexdigest(),'input_hashes':manifest,'answer_hashes':[{'case':x['case'],'sha256':hashlib.sha256((G/f'{stage}_answers/{x["case"]}.json').read_bytes()).hexdigest()} for x in manifest]})
    machine(stage+'_generation',time.monotonic()-t);checkpoint(stage+'_generation_complete',seconds=time.monotonic()-t)

def evaluate_cohort(stage):
    seal=read(f'{stage.upper()}_SEAL.json');rows=[];t=time.monotonic()
    for x in seal['outputs']:
        case=x['case'];op=f'generated/{stage}_outputs/{case}.json';assert hashlib.sha256((ROOT/op).read_bytes()).hexdigest()==x['output_sha256']
        s=read(op);p=read(f'generated/{stage}_answers/{case}.json');k=s['best_key'];threshold=read(f'SCORE{s["A"]}.json')['threshold']
        reencrypt=k is not None and encode(s['plaintext'],**k)==p['ciphertext']
        legal_key=k is not None and all(0<=a<s['A'] for a in k['w']) and 1<=k['mul']<=82 and 0<=k['off']<83
        above=s['score'] is not None and s['score']>=threshold
        r={a:b for a,b in s.items() if a not in ['plaintext','labelset']};r.update(threshold=threshold,margin=None if s['score'] is None else s['score']-threshold,reencrypt=reencrypt,legal_key=legal_key,above_threshold=above,output_hash=x['output_sha256'])
        if s['kind']=='PLANT':
            correct=0 if k is None else sum(a==b for a,b in zip(sum(s['plaintext'],[]),sum(p['plaintext'],[])))
            r.update(correct=correct,accuracy=correct/1027,exact_key=k==p['key'],exact_plaintext=correct==1027,equivalence_certified=reencrypt and legal_key,true_key_score=lm_score(p['plaintext'],model(s['A']),s['A']),source=p['source'])
            r['pass']=not s['capped'] and correct>=1007 and reencrypt and legal_key and above
            r['true_key_rank']=1 if k==p['key'] else None
        else:r.update({'readable_by_frozen_rule':reencrypt and above,'pass':not s['capped'] and not(above and reencrypt)})
        assert k is None or reencrypt,'RE_ENCRYPTION_MISMATCH'
        rows.append(r)
    plants=[r for r in rows if r['kind']=='PLANT'];nulls=[r for r in rows if r['kind']!='PLANT']
    passed=sum(r['pass'] for r in plants)>= (7 if stage=='pilot' else 3) and all(r['pass'] for r in nulls)
    dump(f'{stage.upper()}.json',{'complete':True,'stage':stage,'rows':rows,'plant_successes':sum(r['pass'] for r in plants),'plant_count':len(plants),'null_above_threshold':sum(r['readable_by_frozen_rule'] for r in nulls),'null_count':len(nulls),'pass':passed,'label':('GATE_PASSED' if passed else 'GATE_FAILED') if stage=='gate' else ('PILOT_PASSED' if passed else 'LANGUAGE_FAILS'),'seconds':seal['seconds'],'blinding':'Input-only solver subprocess; all cohort outputs hash-sealed before evaluator opens answers. Same executor, procedural separation, no OS-enforced experimenter blindness.'})
    if stage=='pilot':landscape(rows)
    machine(stage+'_evaluation',time.monotonic()-t);checkpoint(stage+'_evaluation_complete',plant_successes=sum(r['pass'] for r in plants),null_positive=sum(r['readable_by_frozen_rule'] for r in nulls))

def landscape(rows):
    out=[]
    for r in rows:
        if r['kind']!='PLANT':continue
        p=read(f'generated/pilot_answers/{r["case"]}.json');k=p['key'];A=k['A'];lp=model(A);ts=lm_score(p['plaintext'],lp,A);rs=[]
        for j in range(6):
            for a in range(A):
                if a==k['w'][j]:continue
                w=k['w'][:];w[j]=a;alt=dict(k,w=w);e=evaluate(p['ciphertext'],alt,lp)
                rs.append({'position':j,'value':a,'legal':e['legal'],'score':e['score'],'decoded_prefix':e['matched'],'rank_within_neighborhood':None})
        scores=sorted({ts,*[x['score'] for x in rs if x['legal']]},reverse=True)
        for x in rs:x['rank_within_neighborhood']=scores.index(x['score'])+1 if x['legal'] else len(scores)+1
        out.append({'case':r['case'],'A':A,'true_score':ts,'neighbors':rs,'legal_neighbors':sum(x['legal'] for x in rs),'better_than_truth':sum(x['legal'] and x['score']>ts for x in rs),'median_decoded_prefix':statistics.median(x['decoded_prefix'] for x in rs)})
    dump('LANDSCAPE.json',{'rows':out,'scope':'One keyword symbol changed, affine multiplier/offset held true. Full-score illegal ties have rank after all finite neighborhood scores; not a global full-space rank.'})

if __name__=='__main__':
    if sys.argv[1]=='generate':generate(sys.argv[2])
    else:evaluate_cohort(sys.argv[2])
