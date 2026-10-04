import hashlib, json, math, re, unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / 'results/prefix_language_actual_v1/result.json'
STARTED = ROOT / 'results/prefix_language_actual_v1/STARTED.json'
OUT = Path(__file__).resolve().parent / 'audit_result.json'
SHAPES = {(0, 3):(144,150,171,150,196,181,172,177), (1, 0):(144,150,170,147,199,180,172,173), (1, 3):(141,149,170,147,201,180,175,174), (4, 0):(145,152,171,150,200,182,173,174)}
REFS = {
    'English': ('data/reference_texts/kalevala_english_pg5186.txt', 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017', 870311),
    'Finnish': ('data/reference_texts/kalevala_finnish_pg7000.txt', '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631', 658382),
}

def pg_body(text):
    starts=list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    ends=list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    if len(starts)!=1 or len(ends)!=1 or starts[0].end()>=ends[0].start(): raise ValueError('PG envelope')
    return text[starts[0].end():ends[0].start()]

def make_model(language, expected_ref):
    rel, expected_sha, expected_size=expected_ref
    blob=(ROOT/rel).read_bytes()
    if len(blob)!=expected_size or hashlib.sha256(blob).hexdigest()!=expected_sha: raise ValueError('public reference identity')
    spaced=('ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if language=='English' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ')
    alphabet=spaced[:-1]
    t=unicodedata.normalize('NFC',unicodedata.normalize('NFC',pg_body(blob.decode('utf-8'))).upper())
    kept=''.join(c if c in spaced else ' ' if c.isspace() else '' for c in t)
    text=''.join(' '.join(kept.split()).split())
    n=len(text); cut1=3*n//5; cut2=4*n//5
    idx={c:i for i,c in enumerate(alphabet)}; A=len(alphabet)
    counts=Counter()
    for i in range(cut1-3):
        a,b,c,d=(idx[x] for x in text[i:i+4])
        counts[((a*A+b)*A+c)*A+d]+=1
    weights=[math.log(counts[i]+1.0) for i in range(A**4)]
    return alphabet,weights,{'ref_path':rel,'ref_sha256':expected_sha,'ref_bytes':len(blob),'text_length':n,'cut1':cut1,'cut2':cut2,'lm_codepoints':cut1,'fit_partition_codepoints':cut2-cut1-4,'holdout_partition_codepoints':n-cut2-4}

def score(bodies,key,weights,A):
    counts=[0]*A; total=0.0
    for body in bodies:
        plain=[key[x] for x in body]
        for p in plain: counts[p]+=1
        for i in range(len(plain)-3):
            a,b,c,d=plain[i:i+4]
            total += weights[((a*A+b)*A+c)*A+d]
    n=sum(counts)
    H=-sum((c/n)*math.log(c/n) for c in counts if c)/math.log(A) if n else 0.0
    return {'quad_sum':total,'entropy':H,'score':total*H,'counts':counts,'positions':n}

def close(got,want): return math.isclose(float(got),float(want),rel_tol=1e-11,abs_tol=1e-8)

def main():
    started=json.loads(STARTED.read_text(encoding='utf-8-sig'))
    result=json.loads(RESULT.read_text(encoding='utf-8-sig'))
    if result['status']!='COMPLETE_REQUIRES_PLAINTEXT_REVIEW' or result['positive_cases']!=0 or result['passing_cases']!=0: raise ValueError('unexpected run status')
    if result['authorities']!=started['authorities'] or result['scope']!=started: raise ValueError('started/result authority scope mismatch')
    models={lang:make_model(lang,ref) for lang,ref in REFS.items()}
    bykey={}
    case_audits=[]; maxerr={'train_quad_sum':0.0,'train_entropy':0.0,'train_score':0.0,'holdout_quad_sum':0.0,'holdout_entropy':0.0,'holdout_score':0.0}
    selected_hold=0; restart_n=0; winner_n=0; mismatch=[]
    for case in result['cases']:
        lang=case['language']; alphabet,weights,modelmeta=models[lang]; A=len(alphabet)
        bs=case['ciphertext']; key=case['native']['map']
        expected_shape=SHAPES[tuple(case['escape'])]
        if len(bs)!=8 or tuple(map(len,bs))!=expected_shape: raise ValueError('body count/shape')
        if any(not isinstance(x,int) or not 0<=x<29 for b in bs for x in b): raise ValueError('leaf ID domain')
        if len(key)!=83 or any(type(x) is not int or not 0<=x<A for x in key): raise ValueError('map domain')
        if case['control']=='actual':
            if len(bs)!=8 or case['body_names']!=['east1','west1','east2','west2','east3','west3','east4','west4']: raise ValueError('actual body order')
            bykey[(lang,tuple(case['escape']))]=case
        elif case['control']=='count_shuffle':
            actual=bykey.get((lang,tuple(case['escape'])))
            if actual is None: raise ValueError('shuffle before actual or no matching actual')
            if any(Counter(a)!=Counter(b) for a,b in zip(actual['ciphertext'],bs)): raise ValueError('shuffle changed body label counts')
            if any(a==b for a,b in zip(actual['ciphertext'],bs)): pass
        native=case['native']
        train=score(bs[:6],key,weights,A); hold=score(bs[6:],key,weights,A)
        for field,metric in [('quad_sum','quad_sum'),('entropy','entropy'),('score','score')]:
            for part,calc in [('train',train),('holdout',hold)]:
                label=f'{part}_{field}'; got=native[label]; want=calc[metric]
                maxerr[label]=max(maxerr[label],abs(got-want))
                if not close(got,want): mismatch.append({'case':(lang,case['control'],case.get('escape')),'field':label,'got':got,'want':want})
        for part,calc in [('train',train),('holdout',hold)]:
            if native[f'{part}_counts']!=calc['counts']: mismatch.append({'case':(lang,case['control'],case.get('escape')),'field':part+'_counts'})
        restarts=native['restart_results']
        if len(restarts)!=12: raise ValueError('restart count')
        scores=[]
        for r in restarts:
            restart_n+=1
            if len(r['map'])!=83 or any(type(x) is not int or not 0<=x<A for x in r['map']): raise ValueError('restart map domain')
            rs=score(bs[:6],r['map'],weights,A)
            for f in ('quad_sum','entropy','score'):
                label='train_'+f; got=r[label]; want=rs[f]
                maxerr[label]=max(maxerr[label],abs(got-want))
                if not close(got,want): mismatch.append({'case':(lang,case['control'],case.get('escape')),'restart':r['restart'],'field':label,'got':got,'want':want})
            if r['train_counts']!=rs['counts']: mismatch.append({'case':(lang,case['control'],case.get('escape')),'restart':r['restart'],'field':'train_counts'})
            scores.append(r['train_score'])
        win=max(range(len(restarts)),key=lambda i:scores[i])
        if restarts[win]['map']!=key: mismatch.append({'case':(lang,case['control'],case.get('escape')),'field':'winner_map','winner_index':win})
        else: winner_n+=1
        if not close(native['train_score'],scores[win]): mismatch.append({'case':(lang,case['control'],case.get('escape')),'field':'selected_fit_score'})
        decoded=[''.join(alphabet[key[x]] for x in b) for b in bs]
        if decoded!=case['decoded']: mismatch.append({'case':(lang,case['control'],case.get('escape')),'field':'decoded'})
        selected_hold+=1
        case_audits.append({'language':lang,'control':case['control'],'escape':case.get('escape'),'lengths':[len(b) for b in bs],
           'distinct_fit_labels':len(set(x for b in bs[:6] for x in b)),'distinct_holdout_labels':len(set(x for b in bs[6:] for x in b)),'holdout_only_labels':sorted(set(x for b in bs[6:] for x in b)-set(x for b in bs[:6] for x in b)),
           'per_body_distinct_label_counts':[len(set(b)) for b in bs], 'per_body_label_histograms':[dict(sorted(Counter(b).items())) for b in bs],
           'decoded':decoded,'fit_score':train['score'],'holdout_score':hold['score']})
    if len(result['cases'])!=16 or restart_n!=192 or selected_hold!=16 or winner_n!=16: raise ValueError('audit coverage')
    if mismatch: raise ValueError('AUDIT MISMATCH '+json.dumps(mismatch[:20]))
    audits={'status':'PASS','target':str(RESULT.relative_to(ROOT)).replace('\\','/'),'started_scope':started,
       'audit_source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'references':{k:v[2] for k,v in models.items()},'cases':case_audits,'counts':{'cases':16,'restart_fit_scores':restart_n,'selected_holdout_scores':selected_hold,'fit_only_winners':winner_n},
       'max_abs_score_differences':maxerr,'all_count_and_decoding_checks_passed':True,
       'coherent_full_plaintext_found':False,
       'interpretation':'All decoded full bodies were reviewed as unspaced alphabetic strings; no complete coherent plaintext. Some short letter/word-like fragments occur within otherwise incoherent sequences.',
       'limits':['Reused, postselected first-eight sample; last two are optimizer holdouts only.','One count-preserving shuffle per case is not a null distribution.','This audit verifies saved scoring/decoding, not the cipher hypothesis or language.','No raw input, ninth record, private fixture, or native rerun was used.']}
    OUT.write_text(json.dumps(audits,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','cases':16,'restarts':restart_n,'max_errors':maxerr,'audit':str(OUT)},ensure_ascii=False))

if __name__=='__main__': main()
