"""Independent cube-language model, quotient, decode, and score audit helpers.
Does not import or execute any producer. No input is read unless explicitly
passed with --input and --allow-pinned-input; a fresh audit STARTED is written
before the first input byte is opened or hashed.
"""
from collections import Counter, deque
from itertools import permutations
import argparse, hashlib, json, math, random, re, unicodedata
from pathlib import Path
import xml.etree.ElementTree as ET

ALPHABETS={'English':'ABCDEFGHIJKLMNOPQRSTUVWXYZ','Finnish':'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ','Latin':'ABCDEFGHIKLMNOPQRSTVXYZ'}
PUBLIC={
 'English':('data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017',870311),
 'Finnish':('data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',658382),
 'Latin':('scratch/latin_caesar_source_v1/data__phi0448__phi001__phi0448.phi001.perseus-lat2.xml','15ec3ef2a36352742ddb75d4f7da23a143899b6b60ee3a7ca3192d4917ca1568',691991),
}
ROOT=Path(__file__).resolve().parents[2]
PINNED_EIGHT_SHA='f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'
FACES=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)); FACE_ID={v:i for i,v in enumerate(FACES)}
EX=(1,0,0); EY=(0,1,0); EZ=(0,0,1)

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def apply_basis(basis,v): return tuple(sum(basis[j][i]*v[j] for j in range(3)) for i in range(3))
def face_perm(basis): return tuple(FACE_ID[apply_basis(basis,v)] for v in FACES)
def compose(p,q): return tuple(p[q[i]] for i in range(6))
def inverse(p):
    q=tuple(p.index(i) for i in range(6))
    if compose(p,q)!=IDENTITY or compose(q,p)!=IDENTITY: raise ValueError('not a rotation inverse')
    return q
IDENTITY=face_perm((EX,EY,EZ))

def cube_faces():
    group=set()
    for x in FACES:
        for y in FACES:
            if dot(x,y)==0: group.add(face_perm((x,y,cross(x,y))))
    if len(group)!=24 or IDENTITY not in group: raise ValueError('face-permutation group construction failed')
    if any(compose(a,b) not in group for a in group for b in group): raise ValueError('face-permutation group not closed')
    return tuple(sorted(group))
GROUP=cube_faces()

def matrix_from_basis(basis): return tuple(basis[c][r] for r in range(3) for c in range(3))
def matrix_mul(a,b): return tuple(sum(a[3*r+k]*b[3*k+c] for k in range(3)) for r in range(3) for c in range(3))
def determinant(m): return m[0]*(m[4]*m[8]-m[5]*m[7])-m[1]*(m[3]*m[8]-m[5]*m[6])+m[2]*(m[3]*m[7]-m[4]*m[6])
def matrix_oracle():
    ms=set()
    for x in FACES:
        for y in FACES:
            if dot(x,y)==0: ms.add(matrix_from_basis((x,y,cross(x,y))))
    if len(ms)!=24 or any(determinant(m)!=1 for m in ms): raise ValueError('matrix oracle')
    lookup={m:face_perm(tuple(tuple(m[3*r+c] for r in range(3)) for c in range(3))) for m in ms}
    if len(set(lookup.values()))!=24 or set(lookup.values())!=set(GROUP): raise ValueError('matrix/face indexing mismatch')
    return lookup

def producer_state_ids_by_face():
    """Reconstruct the producer's lexicographically sorted matrix state IDs."""
    matrices=[]
    for perm in permutations(range(3)):
        for signs in __import__('itertools').product((-1,1),repeat=3):
            rows=[[0,0,0] for _ in range(3)]
            for row,col in enumerate(perm): rows[row][col]=signs[row]
            m=tuple(v for row in rows for v in row)
            if determinant(m)==1: matrices.append(m)
    matrices=sorted(matrices)
    m2f=matrix_oracle()
    face_to_id={m2f[m]:i for i,m in enumerate(matrices)}
    if len(face_to_id)!=24 or set(face_to_id)!=set(GROUP): raise ValueError('matrix state-ID reconstruction mismatch')
    return face_to_id

# Command values are face permutations generated from the same axis images,
# independently represented as six-face permutations rather than 3x3 matrices.
COMMAND_NAMES=('I','Rx+','Rx-','Ry+','Ry-')
COMMANDS=(face_perm((EX,EY,EZ)), face_perm((EX,(0,0,1),(0,-1,0))),
          face_perm((EX,(0,0,-1),(0,1,0))), face_perm(((0,0,-1),EY,EX)),
          face_perm(((0,0,1),EY,(-1,0,0))))

def conjugate(q,g): return compose(compose(q,g),inverse(q))
def command_normalizer():
    target=set(COMMANDS)
    return tuple(q for q in GROUP if {conjugate(q,g) for g in target}==target)
def generate(gens):
    seen={IDENTITY}; todo=deque([IDENTITY])
    while todo:
        s=todo.popleft()
        for g in gens:
            x=compose(s,g)
            if x not in seen: seen.add(x); todo.append(x)
    return seen
def all_assignments(): return tuple(permutations(COMMANDS))
def assignment_classes():
    norm=command_normalizer(); unseen=set(all_assignments()); classes=[]
    while unseen:
        seed=min(unseen); orb={tuple(conjugate(q,g) for g in seed) for q in norm}
        if not orb<=unseen: raise ValueError('assignment orbit overlap')
        classes.append(frozenset(orb)); unseen-=orb
    if len(classes)!=15 or any(len(c)!=8 for c in classes): raise ValueError('expected 15 classes of size8')
    return norm,tuple(classes)

def state_id_map(): return {state:i for i,state in enumerate(GROUP)}
def expand_trigram(n):
    if type(n) is not int or not 0<=n<83: raise ValueError('trigram label outside0..82')
    return (n//25,(n//5)%5,n%5)
def decoded_state_stream(body,assignment,reverse_physical=False):
    digits=[d for n in body for d in expand_trigram(n)]
    if reverse_physical: digits.reverse()
    if len(digits)%3: raise ValueError('physical digit count not divisible by3')
    ids=state_id_map(); state=IDENTITY; out=[]
    for i,d in enumerate(digits,1):
        state=compose(state,assignment[d])
        if i%3==0: out.append(ids[state])
    return out

def decoded_bodies(bodies,assignment,reverse_physical=False):
    # Identity reset is explicit for each body because decoded_state_stream starts at IDENTITY.
    return [decoded_state_stream(b,assignment,reverse_physical) for b in bodies]

def pg_body(text):
    starts=list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    ends=list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    if len(starts)!=1 or len(ends)!=1 or starts[0].end()>=ends[0].start(): raise ValueError('PG envelope')
    return text[starts[0].end():ends[0].start()]
def normalized_pg(text,alphabet):
    upper=unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper())
    kept=''.join(c if c in alphabet else ' ' if c.isspace() else '' for c in upper)
    return ''.join(' '.join(kept.split()).split())
def latin_norm(text):
    upper=unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper())
    return ''.join('V' if c=='U' else c for c in upper if c in ALPHABETS['Latin'] or c=='U')
def build_model(language):
    if language not in PUBLIC: raise ValueError('language must be English, Finnish, or Latin')
    rel,expected,size=PUBLIC[language]; path=ROOT/rel; blob=path.read_bytes()
    if len(blob)!=size or sha(path)!=expected: raise ValueError('pinned public reference mismatch')
    alphabet=ALPHABETS[language]; A=len(alphabet); idx={x:i for i,x in enumerate(alphabet)}; counts=Counter(); partitions={}
    if language in ('English','Finnish'):
        text=normalized_pg(pg_body(blob.decode('utf-8')),alphabet)
        cut=3*len(text)//5; train=text[:cut]
        for i in range(len(train)-3): counts[train[i:i+4]]+=1
        partitions={'lm_text_length':cut,'full_text_length':len(text),'fit_text':text[cut+4:4*len(text)//5], 'holdout_text':text[4*len(text)//5+4:]}
    else:
        root=ET.fromstring(blob); books={}
        for node in root.iter():
            if node.tag.endswith('}div') and node.get('subtype')=='book':
                books[int(node.get('n'))]=''.join(latin_norm(''.join(p.itertext())) for p in node.iter() if p.tag.endswith('}p'))
        if set(books)!=set(range(1,9)): raise ValueError('Latin edition must have books1..8')
        for k in range(1,7):
            t=books[k]
            for i in range(len(t)-3): counts[t[i:i+4]]+=1
        partitions={'book_lengths':[len(books[i]) for i in range(1,9)],'fit_book':7,'holdout_book':8}
    weights=[0.0]*(A**4)
    for quad,n in counts.items():
        a,b,c,d=(idx[x] for x in quad); weights[((a*A+b)*A+c)*A+d]=math.log(n+1.0)
    return {'language':language,'alphabet':alphabet,'weights':weights,'distinct_quads':len(counts),'reference':{'path':rel,'sha256':expected,'size_bytes':size},'partitions':partitions}

def score(bodies,key,weights,A):
    counts=[0]*A; total=0.0; positions=0
    for body in bodies:
        txt=[key[x] for x in body]; positions+=len(txt)
        for x in txt: counts[x]+=1
        for i in range(len(txt)-3):
            a,b,c,d=txt[i:i+4]; total+=weights[((a*A+b)*A+c)*A+d]
    ent=-sum((x/positions)*math.log(x/positions) for x in counts if x)/math.log(A) if positions else 0.0
    return {'quad_sum':total,'entropy':ent,'score':total*ent,'counts':counts,'positions':positions}

def shuffle_bodies(bodies,seed,no_adjacent_repeat=False,max_attempts=10000):
    rng=random.Random(seed); out=[]; attempts=[]
    for body in bodies:
        for n in range(1,max_attempts+1):
            x=list(body); rng.shuffle(x)
            if not no_adjacent_repeat or all(a!=b for a,b in zip(x,x[1:])):
                out.append(x); attempts.append(n); break
        else: raise RuntimeError('fixed shuffle cap exhausted')
    return out,attempts

def check_native(native,bodies,weights,A):
    if len(bodies)!=8 or any(type(x) is not int or not 0<=x<24 for b in bodies for x in b): raise ValueError('cube state IDs must be 0..23 across eight bodies')
    key=native['map']
    if len(key)!=83 or any(type(x) is not int or not 0<=x<A for x in key): raise ValueError('native map range')
    errors=[]
    for prefix,partition in (('train_',bodies[:6]),('holdout_',bodies[6:])):
        got=native; want=score(partition,key,weights,A)
        for f in ('quad_sum','entropy','score'):
            if not math.isclose(got[prefix+f],want[f],rel_tol=1e-9,abs_tol=1e-8): raise ValueError(prefix+f+' mismatch')
            errors.append(abs(got[prefix+f]-want[f]))
        if got[prefix+'counts']!=want['counts']: raise ValueError(prefix+'counts mismatch')
    restarts=native['restart_results']
    if len(restarts)!=12: raise ValueError('expected12 restarts')
    for row in restarts:
        if len(row['map'])!=83 or any(type(x) is not int or not 0<=x<A for x in row['map']): raise ValueError('restart map range')
        fit=score(bodies[:6],row['map'],weights,A)
        for f in ('quad_sum','entropy','score'):
            if not math.isclose(row['train_'+f],fit[f],rel_tol=1e-9,abs_tol=1e-8): raise ValueError('restart fit '+f)
        if row['train_counts']!=fit['counts']: raise ValueError('restart fit counts')
    winner=max(restarts,key=lambda r:r['train_score'])
    if winner['map']!=key: raise ValueError('not earliest fit-only winner')
    return max(errors,default=0.0)

def create_audit_started(outdir, result_path, started_path, input_path=None, expected_sha=None):
    outdir.mkdir(parents=True,exist_ok=False)
    source=Path(__file__)
    rec={'status':'STARTED','scope':'independent cube-language audit; no producer imports or native rerun',
         'source_sha256':sha(source),'result_path':str(result_path.resolve()),'producer_started_path':str(started_path.resolve()),
         'input_path':str(input_path.resolve()) if input_path else None,'input_expected_sha256':expected_sha,
         'input_read_authorized':bool(input_path),'checks':['group quotient','state decoding','public model rebuild','native maps/scores/winners','counts and full decoded strings'],
         'native_rerun':False}
    with (outdir/'STARTED.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(rec,f,indent=2); f.write('\n')
    return rec

def audit_cube_actual(result_path, producer_started_path, outdir, input_path=None):
    """Independent saved-result audit; call only after explicit result authorization.

    Writes this audit's exclusive STARTED receipt before opening either producer
    receipt. Does not import producer code, run the native optimizer, or read the
    pinned trigram input.
    """
    result_path=Path(result_path).resolve(); producer_started_path=Path(producer_started_path).resolve()
    outdir=Path(outdir).resolve()
    if input_path is not None:
        input_path=Path(input_path).resolve()
    started=create_audit_started(outdir,result_path,producer_started_path,input_path,PINNED_EIGHT_SHA if input_path else None)
    result=json.loads(result_path.read_text(encoding='utf-8'))
    producer_started=json.loads(producer_started_path.read_text(encoding='utf-8'))
    if result.get('schema')!='cumulative-cube-language-actual-v1' or result.get('status')!='COMPLETED_EXPLORATORY_NO_PLAINTEXT_CLAIM':
        raise ValueError('unexpected cumulative cube actual result schema/status')
    if producer_started.get('schema')!='cumulative-cube-language-started-v1' or producer_started.get('mode')!='actual':
        raise ValueError('producer STARTED receipt is not actual mode')
    if result.get('authorities')!=producer_started.get('authorities') or result.get('settings')!=producer_started.get('actual_settings'):
        raise ValueError('actual result/STARTED authority or settings mismatch')
    if result.get('scope',{}).get('ninth_accessed') is not False or result.get('scope',{}).get('private_fixture_used') is not False:
        raise ValueError('actual result scope does not exclude ninth/private fixture')
    expected_input=producer_started.get('input_expected',{})
    recorded_input=result.get('scope',{}).get('input',{})
    if (recorded_input.get('path')!=expected_input.get('path') or
        recorded_input.get('sha256')!=expected_input.get('sha256') or
        recorded_input.get('sha256') is None):
        raise ValueError('actual result input identity differs from STARTED expected projection')
    pinned_labels=pinned_names=None
    if input_path is not None:
        blob=input_path.read_bytes()
        digest=hashlib.sha256(blob).hexdigest()
        if digest!=PINNED_EIGHT_SHA or digest!=recorded_input.get('sha256') or str(input_path)!=recorded_input.get('path'):
            raise ValueError('authorized pinned first-eight projection identity mismatch')
        value=json.loads(blob); rows=value.get('body_rows')
        if not isinstance(rows,list) or len(rows)!=8: raise ValueError('pinned projection body_rows schema mismatch')
        pinned_names=[row[0] for row in rows]; pinned_labels=[row[1] for row in rows]
        if any(not isinstance(name,str) or not isinstance(body,list) or not body for name,body in rows):
            raise ValueError('pinned projection body row malformed')
    if result.get('menu_settings_completed')!=90 or result.get('expected_menu_settings')!=90 or result.get('native_cases_including_shuffles')!=180:
        raise ValueError('actual case counts differ from frozen design')
    models={name:build_model(name) for name in ('English','Finnish','Latin')}
    cases=result.get('case_summaries',[]); artifacts=result.get('case_artifacts',[])
    if len(cases)!=90 or len(artifacts)!=180 or len(set(artifacts))!=180:
        raise ValueError('case summary/artifact cardinality or uniqueness mismatch')
    reps=producer_started['quotient']['representatives_lexicographically_sorted']
    if len(reps)!=15 or reps!=result['settings']['assignment_representatives']:
        raise ValueError('assignment representative settings mismatch')
    classes=assignment_classes()[1]
    face_to_producer_id=producer_state_ids_by_face()
    chosen=[]
    for rep in reps:
        if len(rep)!=5 or sorted(rep)!=list(range(5)):
            raise ValueError('digit-to-command assignment is not a permutation')
        assignment=tuple(COMMANDS[i] for i in rep)
        hit=[c for c in classes if assignment in c]
        if len(hit)!=1: raise ValueError('assignment is not in exactly one independent conjugacy class')
        chosen.append(hit[0])
    if len(set(chosen))!=15: raise ValueError('representatives do not cover all 15 independent classes')
    if result.get('languages')!=['English','Finnish','Latin']:
        raise ValueError('language order mismatch')
    if expected_input.get('body_count')!=8 or expected_input.get('trigram_count')!=914:
        raise ValueError('producer STARTED does not declare expected eight-body shape')
    artifact_set=set(artifacts)
    inputs=None; input_names=None; decoded_summary={}; check_totals=Counter(); max_score_error=0.0
    expected_directions=('forward','reverse_full_digit_stream')
    for row in cases:
        lang=row['language']; li=row['language_index']; ri=row['representative_index']; di=row['direction_index']; direction=row['direction']
        if lang not in models or li!=('English','Finnish','Latin').index(lang): raise ValueError('case language index mismatch')
        if not 0<=ri<15 or di not in (0,1) or direction!=expected_directions[di]: raise ValueError('case representative/direction mismatch')
        if row['digit_to_command_index']!=reps[ri]: raise ValueError('case command assignment mismatch')
        seed=1860500+10000*li+100*ri+di
        if row['seed']!=seed or row['optimizer_seed']!=seed+2000000 or row['shuffle_seed']!=seed+1000000:
            raise ValueError('case seed derivation mismatch')
        real_name=row['real_artifact']; shuffle_name=row['shuffle_artifact']
        if real_name not in artifact_set or shuffle_name not in artifact_set: raise ValueError('case points outside artifact list')
        casekey=(lang,ri,di)
        if casekey in decoded_summary: raise ValueError('duplicate menu case')
        pair=[]
        for name,kind in ((real_name,'actual_state_stream'),(shuffle_name,'actual_state_count_shuffle')):
            rec=json.loads((result_path.parent/name).read_text(encoding='utf-8'))
            if rec.get('case')!=kind or rec.get('language')!=lang or rec.get('language_index')!=li or rec.get('representative_index')!=ri or rec.get('direction')!=direction or rec.get('direction_index')!=di:
                raise ValueError('artifact metadata does not match menu case')
            if rec.get('digit_to_command_index')!=reps[ri] or rec.get('base_seed')!=seed or rec.get('optimizer_seed')!=seed+2000000:
                raise ValueError('artifact assignment/seed metadata mismatch')
            labels=rec['input_trigram_bodies']
            if len(labels)!=8 or [len(x) for x in labels]!=[98,102,117,101,136,123,118,119] or any(type(v) is not int or not 0<=v<83 for b in labels for v in b):
                raise ValueError('saved input trigram bodies have invalid shape/range')
            if inputs is None: inputs=labels
            elif labels!=inputs: raise ValueError('saved trigram bodies differ across artifacts')
            names=rec['input_body_names']
            if input_names is None: input_names=names
            elif names!=input_names: raise ValueError('saved input body names differ across artifacts')
            if pinned_labels is not None and (labels!=pinned_labels or names!=pinned_names):
                raise ValueError('saved case-file trigram input differs from authorized pinned projection')
            bodies=rec['state_bodies']
            if len(bodies)!=8 or any(len(a)!=len(b) for a,b in zip(bodies,labels)) or any(type(v) is not int or not 0<=v<24 for b in bodies for v in b):
                raise ValueError('state body shape/range invalid')
            expected_faces=decoded_bodies(labels,tuple(COMMANDS[i] for i in reps[ri]),direction=='reverse_full_digit_stream')
            expected=[[face_to_producer_id[GROUP[state]] for state in body] for body in expected_faces]
            if kind=='actual_state_stream' and bodies!=expected: raise ValueError('saved state stream differs from independent cube transform')
            if kind=='actual_state_count_shuffle':
                if rec.get('shuffle_seed')!=seed+1000000: raise ValueError('shuffle seed mismatch')
                regenerated,_=shuffle_bodies(expected,seed+1000000)
                if bodies!=regenerated: raise ValueError('count-shuffle stream differs from independent seeded shuffle')
            model=models[lang]; alphabet=model['alphabet']; A=len(alphabet); native=rec['native']; key=rec['native_map_83']
            if native.get('map')!=key or rec.get('state_to_letter_map_24')!=key[:24]: raise ValueError('saved map copies disagree')
            if len(key)!=83 or any(type(v) is not int or not 0<=v<A for v in key): raise ValueError('native map range/length invalid')
            error=check_native(native,bodies,model['weights'],A); max_score_error=max(max_score_error,error)
            check_totals['restart_maps']+=len(native['restart_results']); check_totals['selected_holdout']+=1
            coverage={'distinct_fit_states':len({x for b in bodies[:6] for x in b}),
                      'distinct_holdout_states':len({x for b in bodies[6:] for x in b})}
            if rec.get('coverage')!=coverage: raise ValueError('saved state-label coverage mismatch')
            plain=[''.join(alphabet[key[x]] for x in b) for b in bodies]
            if rec.get('decoded_full_bodies')!=plain: raise ValueError('saved full decoded bodies mismatch independent decode')
            if kind=='actual_state_stream': decoded_summary[casekey]=plain
            pair.append(native)
        if not math.isclose(row['real_fit_score'],pair[0]['train_score'],rel_tol=1e-9,abs_tol=1e-8) or not math.isclose(row['real_holdout_score'],pair[0]['holdout_score'],rel_tol=1e-9,abs_tol=1e-8):
            raise ValueError('real summary scores differ from selected native scores')
        if not math.isclose(row['shuffle_fit_score'],pair[1]['train_score'],rel_tol=1e-9,abs_tol=1e-8) or not math.isclose(row['shuffle_holdout_score'],pair[1]['holdout_score'],rel_tol=1e-9,abs_tol=1e-8):
            raise ValueError('shuffle summary scores differ from selected native scores')
    if len(decoded_summary)!=90 or check_totals['restart_maps']!=2160 or check_totals['selected_holdout']!=180:
        raise ValueError('independent score audit cardinality mismatch')
    if inputs is None or sum(map(len,inputs))!=914: raise ValueError('saved projection body total mismatch')
    if len(artifact_set)!=len({row[k] for row in cases for k in ('real_artifact','shuffle_artifact')}): raise ValueError('unreferenced or duplicate artifacts')
    # Exact complete-string outputs are placed in a separate file for human review;
    # the compact receipt contains only length and label coverage metadata.
    texts=[]
    for key,plain in sorted(decoded_summary.items()): texts.append({'case':list(key),'decoded_full_bodies':plain})
    (outdir/'decoded_full_texts.json').write_text(json.dumps(texts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    summary={'status':'PASS','scope':'saved actual artifacts audited independently; no raw input opened; no native rerun',
       'source_audit_sha256':sha(__file__),'producer_result_sha256':sha(result_path),'producer_started_sha256':sha(producer_started_path),
       'menu_cases':len(cases),'artifacts':len(artifacts),'restart_fit_maps_checked':check_totals['restart_maps'],
       'selected_holdout_scores_checked':check_totals['selected_holdout'],'independent_quotient_classes':len(set(chosen)),
       'state_id_conventions':{'producer':'lexicographically sorted row-major proper signed-permutation matrices',
         'independent':'sorted six-face permutations; group index identifies state',
         'producer_matrix_id_to_independent_face_group_id':[GROUP.index(next(face for face,pid in face_to_producer_id.items() if pid==i)) for i in range(24)]},
       'decoded_full_body_sets':len(decoded_summary),'input_projection_shape_from_saved_artifacts':[len(x) for x in inputs],
       'max_abs_score_roundoff':max_score_error,'decoded_text_file':'decoded_full_texts.json',
       'raw_input_compared':input_path is not None,'pinned_input_sha256':PINNED_EIGHT_SHA if input_path else None}
    (outdir/'RESULT.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    return summary

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--result',type=Path); ap.add_argument('--producer-started',type=Path); ap.add_argument('--input',type=Path)
    ap.add_argument('--output-dir',type=Path,required=True)
    a=ap.parse_args()
    if a.result is None or a.producer_started is None: ap.error('both --result and --producer-started are required after root authorization')
    print(json.dumps(audit_cube_actual(a.result,a.producer_started,a.output_dir,a.input),sort_keys=True))
if __name__=='__main__':main()
