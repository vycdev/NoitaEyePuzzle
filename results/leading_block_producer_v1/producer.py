"""Synthetic controls and bounded first-eight scanner for leading short-block framing."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, importlib.util, itertools, json, sys, time
import re

BASE=Path(__file__).resolve().parent
ATTEMPT=BASE/'attempt_03'
ROOT=BASE.parents[1]
ORACLE_PATH=ROOT/'results/variable_framing_design_v1/phase_screen_v2.py'
INPUT_PATH='scratch/luna_first_eight_input_v1.json'
INPUT_SHA='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4')
LENGTHS=(98,102,117,101,136,123,118,119)
PERMS=tuple(itertools.permutations(range(3)))
CAP_SECONDS=55.0

spec=importlib.util.spec_from_file_location('pinned_phase_scalar_oracle',ORACLE_PATH)
oracle=importlib.util.module_from_spec(spec); spec.loader.exec_module(oracle)

def sha_bytes(data): return hashlib.sha256(data).hexdigest()
def sha_file(path): return sha_bytes(Path(path).read_bytes())
def save(path,obj):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2); f.write('\n')

def _decode_stream(ds,n,B,q):
    out=[]; at=0
    widths=[]
    if q:
        widths.append(q)
        remain=n-q
        widths.extend(min(B,remain-i) for i in range(0,remain,B))
    else:
        widths.extend(min(B,n-i) for i in range(0,n,B))
    for w in widths:
        # Each 3w-digit block consists of x,y,z coordinate rows.
        for i in range(w):
            out.append(25*ds[at+i]+5*ds[at+w+i]+ds[at+2*w+i])
        at += 3*w
    if at!=3*n: raise ValueError('decoder did not consume full digit stream')
    return out

def scan(body, cap_seconds=CAP_SECONDS, compare_oracle=False):
    """Enumerate all settings; digest each arg+support+complete vector in loop order."""
    n=len(body); start=time.monotonic(); digest=hashlib.sha256()
    minimum=n+1; first=None; minvector=None; le30=0; completed=0
    for pi,perm in enumerate(PERMS):
      base=[]
      for token in body:
        xyz=(token//25,(token//5)%5,token%5)
        base.extend(xyz[j] for j in perm)
      for reverse in (False,True):
       ds=base[::-1] if reverse else base
       for B in range(1,n+1):
        for q in range(B):
         if time.monotonic()-start>=cap_seconds:
            return {'status':'UNKNOWN_CAP','n':n,'settings_completed':completed,'expected_settings':6*n*(n+1),
                    'partial_digest_sha256':digest.hexdigest(),'minimum_so_far':minimum if first else None,
                    'first_argmin_so_far':first,'support_le30_count_so_far':le30,
                    'elapsed_seconds':time.monotonic()-start}
         vector=_decode_stream(ds,n,B,q)
         support=len(set(vector))
         record=bytes((pi,int(reverse),B,q,support))+bytes(vector)
         digest.update(record); completed+=1
         if compare_oracle:
            independent=oracle.scalar_oracle(body,perm,reverse,B,q)
            if vector!=independent:
                raise AssertionError(('oracle_mismatch',pi,reverse,B,q,vector,independent))
         if support<=30: le30+=1
         if support<minimum:
            minimum=support; first={'permutation':list(perm),'reverse':reverse,'period':B,'q':q}
            minvector=vector
    return {'status':'COMPLETE','n':n,'settings_completed':completed,'expected_settings':6*n*(n+1),
            'vectors_digest_sha256':digest.hexdigest(),'minimum_support':minimum,
            'first_argmin':first,'minimum_vector':minvector,'support_le30_count':le30,
            'elapsed_seconds':time.monotonic()-start}

def encode_plant(values,perm,reverse,B,q):
    """Invert one setting to visible base-5 token values, for synthetic positives."""
    stream=[]; at=0; n=len(values)
    widths=([q] if q else [])
    if q:
        remain=n-q; widths.extend(min(B,remain-i) for i in range(0,remain,B))
    else: widths.extend(min(B,n-i) for i in range(0,n,B))
    for width in widths:
        block=values[at:at+width]; at+=width
        xyz=[(v//25,(v//5)%5,v%5) for v in block]
        stream.extend([xyz[i][j] for j in range(3) for i in range(width)])
    if at!=n: raise ValueError('plant blocks did not consume plaintext')
    if reverse: stream.reverse()
    body=[]
    for i in range(0,3*n,3):
        extracted=stream[i:i+3]; canonical=[0,0,0]
        for position,slot in enumerate(perm): canonical[slot]=extracted[position]
        body.append(25*canonical[0]+5*canonical[1]+canonical[2])
    return body

def controls(out):
    fixtures={5:[1,7,23,48,82],
              7:[124,3,91,16,57,106,39],
              9:[12,88,5,117,34,63,101,2,74]}
    scans=[]
    for n,body in fixtures.items():
        row=scan(body,compare_oracle=True)
        if row['status']!='COMPLETE' or row['settings_completed']!=6*n*(n+1):
            raise AssertionError(('incomplete_control',n,row))
        scans.append({'fixture_length':n,'settings':row['settings_completed'],
                      'candidate_oracle_all_vectors_equal':True,
                      'vectors_digest_sha256':row['vectors_digest_sha256'],
                      'minimum_support':row['minimum_support'],'support_le30_count':row['support_le30_count']})
    pairs=((1,0),(2,1),(3,1),(5,2),(8,4),(13,6),(25,12))
    values=list(range(125)); full_cases=0
    for B,q in pairs:
      for perm in PERMS:
       for reverse in (False,True):
        body=encode_plant(values,perm,reverse,B,q)
        # Check candidate's planted setting against the independent scalar oracle.
        stream=[]
        for token in body:
          xyz=(token//25,(token//5)%5,token%5); stream.extend(xyz[j] for j in perm)
        if reverse: stream.reverse()
        decoded=_decode_stream(stream,125,B,q)
        oracle_vec=oracle.scalar_oracle(body,perm,reverse,B,q)
        if decoded!=values or oracle_vec!=values: raise AssertionError(('full125_plant',B,q,perm,reverse))
        full_cases+=1
    # Exact digest plant: a smaller planted body is scanned by both implementations.
    values=list(range(9)); plant={'perm':(2,0,1),'reverse':True,'B':4,'q':2}
    body=encode_plant(values,plant['perm'],plant['reverse'],plant['B'],plant['q'])
    candidate_result=scan(body,compare_oracle=True)
    planted=oracle.scalar_oracle(body,plant['perm'],plant['reverse'],plant['B'],plant['q'])
    if planted!=values: raise AssertionError('exact_digest_plant_not_recovered')
    return {'status':'PASS_SYNTHETIC','scanner_fixtures':scans,
      'full125_roundtrips':full_cases,
      'full125_all_coordinate_values':True,'exact_digest_plant':{
       'body':body,'setting':{'perm':list(plant['perm']),'reverse':plant['reverse'],'B':plant['B'],'q':plant['q']},
       'expected_vector':values,'candidate_oracle_digest':candidate_result['vectors_digest_sha256'],
       'support':len(set(planted)),'whole_menu_candidate_oracle_equal':True},
      'actual_input_accessed':False,'scope':'synthetic transformation and complete-menu digest correctness only'}

def actual():
    """Only call after root confirms implementation freeze; creates markers before input access."""
    brief=(BASE.parents[1]/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    hashes=re.findall(r'^SHA256:\s*([0-9a-f]{64})\s*$',brief,re.M)
    if len(hashes)!=1 or hashes[0]!=INPUT_SHA: raise ValueError('brief input digest mismatch')
    target=ATTEMPT/'actual'
    target.mkdir(exist_ok=False)
    save(target/'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
      'producer_sha256':sha_file(__file__),'oracle_sha256':sha_file(ORACLE_PATH),
      'control_receipt_sha256':sha_file(ATTEMPT/'CONTROL_COMPLETION.json'),
      'input_path':INPUT_PATH,'input_sha256_from_brief':hashes[0],
      'body_names':NAMES,'body_lengths':LENGTHS,'label_domain':'0..82',
      'menu':'perm lexicographic; reverse false then true; B=1..n; q=0..B-1; each body independent.',
      'digest_record':'bytes([perm_index,int(reverse),B,q,support])+bytes(full decoded vector), streamed in loop order.',
      'decision':'support limit30. Any complete per-body minimum>30 excludes only the shared injective K<=30 codebook model; capped body is UNKNOWN.',
      'per_body_cap_seconds':CAP_SECONDS,'total_expected_settings':639132,
      'actual_input_accessed':False})
    save(target/'EXECUTION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
      'protocol_sha256':sha_file(target/'STARTED.json')})
    raw=(BASE.parents[1]/INPUT_PATH).read_bytes()
    observed=sha_bytes(raw)
    if observed!=hashes[0]: raise ValueError('input hash mismatch; no body parsing performed')
    data=json.loads(raw.decode('utf-8-sig'))
    rows=data.get('body_rows')
    if not isinstance(rows,list) or [x[0] for x in rows]!=list(NAMES): raise ValueError('body names/shape mismatch')
    if [len(x[1]) for x in rows]!=list(LENGTHS): raise ValueError('body lengths mismatch')
    if sum(map(lambda x:len(x[1]),rows))!=914: raise ValueError('aggregate length mismatch')
    if any(type(v) is not int or not 0<=v<83 for _,body in rows for v in body): raise ValueError('label domain/type mismatch')
    result_rows=[]; overall='COMPLETE_FINITE_MENU'
    for name,body in rows:
        row=scan(body,cap_seconds=CAP_SECONDS)
        save(target/(name+'.json'),row)
        result_rows.append({'name':name,**row})
        if row['status']!='COMPLETE': overall='UNKNOWN_CAP'
    summary={'status':overall,'input_sha256':observed,'body_results':result_rows,
      'scope':'first-eight reused sample; support necessary bound only; no shared codebook or plaintext claim'}
    save(target/'RESULT.json',summary)
    save(target/'COMPLETION.json',{'status':overall,'result_sha256':sha_file(target/'RESULT.json'),
      'complete_body_count':sum(r['status']=='COMPLETE' for r in result_rows),
      'unknown_body_count':sum(r['status']!='COMPLETE' for r in result_rows)})
    print(json.dumps(summary))

def freeze_controls():
    ATTEMPT.mkdir(exist_ok=False)
    save(ATTEMPT/'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
      'producer_sha256':sha_file(__file__),'pinned_scalar_oracle_sha256':sha_file(ORACLE_PATH),
      'control_source_sha256':sha_file(__file__),'menu':'permutation lexicographic; reverse False then True; B=1..n; q=0..B-1; body-local; hash record bytes [perm_index,reverse,B,q,support] followed by decoded vector bytes.',
      'scoped_actual_expected_path':INPUT_PATH,'expected_input_sha256_parsed_from_brief':INPUT_SHA,
      'actual_status':'NOT_STARTED; awaiting root confirmation that both implementations are frozen',
      'synthetic_work':'length5,7,9 exhaustive menus with full-vector scalar-oracle comparison; 84 full125 planted setting roundtrips; one length9 exact whole-menu digest comparison.',
      'decision':'K=30; any complete per-body minimum>30 excludes only this shared injective codebook model. Incomplete body => UNKNOWN.'})
    result=controls(ATTEMPT)
    save(ATTEMPT/'CONTROL_RESULT.json',result)
    save(ATTEMPT/'CONTROL_COMPLETION.json',{'status':result['status'],
      'result_sha256':sha_file(ATTEMPT/'CONTROL_RESULT.json'),
      'producer_sha256':sha_file(__file__),'pinned_scalar_oracle_sha256':sha_file(ORACLE_PATH)})
    print(json.dumps(result))

if __name__=='__main__':
    if sys.flags.optimize!=0: raise RuntimeError('assertion-independent run requires normal Python')
    if len(sys.argv)!=2 or sys.argv[1] not in ('freeze-controls','actual'):
        raise SystemExit('use freeze-controls or actual (requires explicit root go-ahead)')
    if sys.argv[1]=='freeze-controls': freeze_controls()
    else: actual()
