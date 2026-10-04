"""Independent saved-result audit for the Latin homophonic actual run.
No producer imports and no native optimizer invocation.
"""
from collections import Counter
import hashlib, json, math, re, unicodedata
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
RESULT=ROOT/'results/latin_homophonic_actual_v1/result.json'
START=ROOT/'results/latin_homophonic_actual_v1/STARTED.json'
COMP=ROOT/'results/latin_homophonic_actual_v1/COMPLETION.json'
AUDIT=Path(__file__).resolve().parent/'audit_result.json'
ALPHABET='ABCDEFGHIKLMNOPQRSTVXYZ'
EXPECTED_REF_SHA='15ec3ef2a36352742ddb75d4f7da23a143899b6b60ee3a7ca3192d4917ca1568'
EXPECTED_SHUFFLE_SEED=4850204
EXPECTED_SEEDS={'forward':3850204,'reverse':3850205}

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def normalize(s):
    u=unicodedata.normalize('NFC',unicodedata.normalize('NFC',s).upper())
    return ''.join('V' if c=='U' else c for c in u if c in ALPHABET or c=='U')

def read_books(path):
    root=ET.fromstring(Path(path).read_bytes()); books={}; raw_j=0; raw_u=0
    for node in root.iter():
        if node.tag.endswith('}div') and node.get('subtype')=='book':
            num=int(node.get('n')); pars=[]
            for p in node.iter():
                if p.tag.endswith('}p'):
                    raw=''.join(p.itertext()); upper=unicodedata.normalize('NFC',unicodedata.normalize('NFC',raw).upper())
                    raw_j+=upper.count('J'); raw_u+=upper.count('U'); pars.append(normalize(raw))
            books[num]=''.join(pars)
    if sorted(books)!=list(range(1,9)): raise ValueError('book set')
    return books,raw_j,raw_u

def make_model(books):
    counts=Counter()
    for k in range(1,7):
        t=books[k]
        for i in range(len(t)-3): counts[t[i:i+4]]+=1
    index={c:i for i,c in enumerate(ALPHABET)}; A=23; weights=[0.0]*(A**4)
    for q,n in counts.items():
        a,b,c,d=(index[x] for x in q); weights[((a*A+b)*A+c)*A+d]=math.log(n+1.0)
    return weights,counts

def score(bodies,key,weights):
    A=23; counts=[0]*A; total=0.0; positions=0
    for body in bodies:
        text=[key[x] for x in body]; positions+=len(text)
        for x in text: counts[x]+=1
        for i in range(len(text)-3):
            a,b,c,d=text[i:i+4]; total+=weights[((a*A+b)*A+c)*A+d]
    entropy=-sum((n/positions)*math.log(n/positions) for n in counts if n)/math.log(A) if positions else 0.0
    return {'quad_sum':total,'entropy':entropy,'score':total*entropy,'counts':counts}

def same_score(got,want,tag):
    for f in ('quad_sum','entropy','score'):
        if not math.isclose(got[f],want[f],rel_tol=1e-9,abs_tol=1e-8): raise ValueError(f'{tag} {f} mismatch')
    if got['counts']!=want['counts']: raise ValueError(f'{tag} counts mismatch')
    return max(abs(got[f]-want[f]) for f in ('quad_sum','entropy','score'))

def same_native(got,want,prefix,tag):
    for f in ('quad_sum','entropy','score'):
        if not math.isclose(got[prefix+f],want[f],rel_tol=1e-9,abs_tol=1e-8): raise ValueError(f'{tag} {f} mismatch')
    if got[prefix+'counts']!=want['counts']: raise ValueError(f'{tag} counts mismatch')
    return max(abs(got[prefix+f]-want[f]) for f in ('quad_sum','entropy','score'))

def seeded_shuffle(bodies,seed):
    import random
    rng=random.Random(seed); out=[]; attempts=[]
    for body in bodies:
        for n in range(1,10001):
            candidate=list(body); rng.shuffle(candidate)
            if all(a!=b for a,b in zip(candidate,candidate[1:])):
                out.append(candidate); attempts.append(n); break
        else: raise ValueError('shuffle cap')
    return out,attempts

def check_case(case,bodies,weights,expected_direction):
    seed=EXPECTED_SEEDS[expected_direction]
    if case['direction']!=expected_direction or case['optimizer_seed']!=seed: raise ValueError('direction/seed')
    names=case['input_body_names']
    if names!=['east1','west1','east2','west2','east3','west3','east4','west4']: raise ValueError('body order')
    if len(bodies)!=8 or sum(map(len,bodies))!=914 or any(type(x) is not int or not 0<=x<83 for b in bodies for x in b): raise ValueError('input shape/domain')
    fitted=case['native']; key=fitted['map']
    if case['native_map']!=key or len(key)!=83 or any(type(x) is not int or not 0<=x<23 for x in key): raise ValueError('selected map')
    maxerr=0.0; restart_count=0
    for part,seq in (('train_',bodies[:6]),('holdout_',bodies[6:])):
        expected=score(seq,key,weights); maxerr=max(maxerr,same_native(fitted,expected,part,'native '+part))
    rows=fitted['restart_results']
    if len(rows)!=12: raise ValueError('restart count')
    for r in rows:
        if len(r['map'])!=83 or any(type(x) is not int or not 0<=x<23 for x in r['map']): raise ValueError('restart map')
        maxerr=max(maxerr,same_native(r,score(bodies[:6],r['map'],weights),'train_','restart fit'))
        restart_count+=1
    best=max(range(len(rows)),key=lambda i:rows[i]['train_score'])
    if rows[best]['map']!=key: raise ValueError('winner not earliest best fit')
    texts=[''.join(ALPHABET[key[x]] for x in b) for b in bodies]
    coverage={'fit_distinct':len({x for b in bodies[:6] for x in b}),
       'fit_labels':sorted({x for b in bodies[:6] for x in b}),
       'fit_missing':sorted(set(range(83))-{x for b in bodies[:6] for x in b}),
       'holdout_distinct':len({x for b in bodies[6:] for x in b}),
       'holdout_labels':sorted({x for b in bodies[6:] for x in b}),
       'holdout_missing':sorted(set(range(83))-{x for b in bodies[6:] for x in b})}
    assessment=case['assessment']
    if texts!=assessment['decoded_full_text'] or coverage!=assessment['label_coverage']: raise ValueError('assessment decoded/coverage')
    maxerr=max(maxerr,same_score(assessment['fit_independent_score'],score(bodies[:6],key,weights),'assessment fit'))
    maxerr=max(maxerr,same_score(assessment['holdout_independent_score'],score(bodies[6:],key,weights),'assessment holdout'))
    return maxerr,restart_count,texts,coverage

def main():
    start=json.loads(START.read_text(encoding='utf-8-sig')); comp=json.loads(COMP.read_text(encoding='utf-8-sig')); result=json.loads(RESULT.read_text(encoding='utf-8-sig'))
    if result['schema']!='latin-native-portable-actual-experiment-v1' or result['status']!='COMPLETED_EXPLORATORY_NO_PLAINTEXT_CLAIM': raise ValueError('result status')
    if comp.get('status')!='COMPLETED' or comp.get('mode')!='actual' or comp.get('started_sha256')!=digest(START) or comp.get('result',{}).get('sha256')!=digest(RESULT): raise ValueError('completion receipt')
    if comp['result'].get('size_bytes')!=RESULT.stat().st_size: raise ValueError('result size receipt')
    ref=Path(start['identities']['reference_xml']['path']); src=Path(start['identities']['native_source']['path']); driver=Path(start['identities']['driver']['path']); kernel=Path(start['identities']['native_binary']['path'])
    for p,ident in ((ref,start['identities']['reference_xml']),(src,start['identities']['native_source']),(driver,start['identities']['driver']),(kernel,start['identities']['native_binary'])):
        if digest(p)!=ident['sha256'] or p.stat().st_size!=ident['size_bytes']: raise ValueError('STARTED source identity mismatch '+str(p))
    if digest(ref)!=EXPECTED_REF_SHA: raise ValueError('expected public XML digest mismatch')
    if start['mode']!='actual' or start['actual_design']['directions']!=['forward','reverse'] or start['native']['restarts']!=12 or start['native']['proposals_per_restart']!=200000: raise ValueError('fixed settings/directions')
    if start['scope']['ninth_accessed'] or start['actual_design']['input_expected_sha256']!=result['scope']['input_sha256'] or result['scope']['token_count']!=914 or result['scope']['body_count']!=8: raise ValueError('scope/input projection receipt')
    if start['calibration_receipt']['status']!='RECOVERY_THRESHOLD_MET': raise ValueError('calibration gate receipt')
    books,raw_j,raw_u=read_books(ref); weights,quad_counts=make_model(books)
    if result['model']['quad_table_entries']!=23**4 or result['model']['distinct_observed_quads']!=len(quad_counts): raise ValueError('model summary')
    cases={c['direction']:c for c in result['cases']}
    if set(cases)!=set(EXPECTED_SEEDS): raise ValueError('case directions')
    forward=cases['forward']['input_bodies']; reverse=cases['reverse']['input_bodies']
    if reverse!=[list(reversed(b)) for b in forward]: raise ValueError('reverse direction mismatch')
    if cases['forward']['paired_shuffle_bodies']!=[list(reversed(b)) for b in cases['reverse']['paired_shuffle_bodies']]: raise ValueError('reverse null is not same reversed shuffle')
    rebuilt_null,attempts=seeded_shuffle(forward,EXPECTED_SHUFFLE_SEED)
    if rebuilt_null!=cases['forward']['paired_shuffle_bodies'] or rebuilt_null!=cases['forward']['paired_shuffle_bodies'] or attempts!=cases['forward']['shuffle_attempts_per_body'] or attempts!=cases['reverse']['shuffle_attempts_per_body']: raise ValueError('seeded paired shuffle mismatch')
    for direction,case in cases.items():
        if any(Counter(b)!=Counter(n) for b,n in zip(case['input_bodies'],case['paired_shuffle_bodies'])): raise ValueError('null changed per-body label counts')
        if any(a==b for body in case['paired_shuffle_bodies'] for a,b in zip(body,body[1:])): raise ValueError('null adjacent-repeat control')
    errors=0.0; restarts=0; audits=[]
    for direction in ('forward','reverse'):
        case=cases[direction]; e,n,texts,cov=check_case(case,case['input_bodies'],weights,direction); errors=max(errors,e); restarts+=n
        null_case={'direction':direction,'optimizer_seed':case['optimizer_seed'],'input_body_names':case['input_body_names'],
                   'native_map':case['paired_shuffle_native_map'],'native':case['paired_shuffle_native'],
                   'assessment':case['paired_shuffle_assessment']}
        e,n,null_texts,null_cov=check_case(null_case,case['paired_shuffle_bodies'],weights,direction); errors=max(errors,e); restarts+=n
        audits.append({'direction':direction,'actual_fit_score':case['assessment']['fit_independent_score']['score'],
          'actual_holdout_score':case['assessment']['holdout_independent_score']['score'],'actual_coverage':cov,
          'actual_decoded_full_text':texts,'shuffle_fit_score':case['paired_shuffle_assessment']['fit_independent_score']['score'],
          'shuffle_holdout_score':case['paired_shuffle_assessment']['holdout_independent_score']['score'],
          'shuffle_coverage':null_cov,'shuffle_decoded_full_text':null_texts,
          'actual_vs_shuffle_body_label_counts_identical':True,'shuffle_attempts_per_body':attempts})
    if restarts!=48: raise ValueError('restart audit coverage')
    out={'status':'PASS','audit_source_sha256':digest(Path(__file__)),
      'target_result_sha256':digest(RESULT),'started_sha256':digest(START),'completion_sha256':digest(COMP),
      'public_reference_sha256':digest(ref),'reference_bytes':ref.stat().st_size,
      'model':{'alphabet':ALPHABET,'books_used':[1,2,3,4,5,6],'weight_entries':len(weights),'distinct_observed_quads':len(quad_counts),'raw_corpus_J_count':raw_j,'raw_corpus_U_count':raw_u,'normalization_note':'U maps to V; J is dropped because absent from the fixed alphabet.'},
      'counts':{'direction_and_control_cases':4,'restart_fit_scores_checked':restarts,'selected_holdout_scores_checked':4,'fit_only_winners_checked':4},
      'maximum_absolute_score_difference':errors,'cases':audits,'full_coherent_latin_plaintext_found':False,
      'limits':['Optimizer holdouts are the final two bodies of a reused, already studied first-eight sample.','One paired shuffle per direction is a sanity control, not a null distribution.','The score audit validates saved arithmetic and decoded text, not the Latin hypothesis.','No raw input bytes, ninth body, private fixture, or native rerun was used.']}
    AUDIT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','restarts':restarts,'max_error':errors,'audit':str(AUDIT)},ensure_ascii=False))
if __name__=='__main__':main()
