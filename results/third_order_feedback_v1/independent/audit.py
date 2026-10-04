"""Independent full audit for the authorized third-order feedback screen."""
import hashlib, itertools, json, re, subprocess, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
BRIEF=ROOT/'scratch/luna_breadth_brief_v3.md'
CPP=HERE/'independent.cpp'
SOURCE=Path(__file__).resolve()
ROOT_CPP=ROOT/'scripts/third_order_feedback.cpp'
ROOT_VERIFY=ROOT/'scripts/third_order_feedback_verify.py'
EXPECTED_ROOT_INPUT_SHA='f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'
ROOT_OUT=ROOT/'results/third_order_feedback_v1'
LENGTHS=[98,102,117,101,136,123,118,119]
P=83; CAP=30; FILTERS=P*P*(P-1)
COMPILER=Path('C:/Program Files/LLVM/bin/clang++.exe')


def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save_exclusive(path,obj):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2); f.write('\n')
def readj(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def brief_binding():
    text=BRIEF.read_text(encoding='utf-8-sig')
    m=re.search(r'Exact path:\s*(scratch/luna_first_eight_input_v1\.json)\s*\nSHA256:\s*([0-9a-f]{64})',text)
    if not m: raise ValueError('could not parse isolated-input binding from brief')
    return m.group(1),m.group(2)

def started():
    rel,sha=brief_binding()
    src={p.resolve().relative_to(ROOT).as_posix():digest(p) for p in (SOURCE,CPP,ROOT_CPP,ROOT_VERIFY)}
    spec={'schema':'third-order-independent-audit-started-v1','input_path':rel,
          'input_sha256_from_brief':sha,'root_projection_path':'results/breadth_first_eight_v1.json',
          'root_projection_sha256_authorized':EXPECTED_ROOT_INPUT_SHA,
          'root_attempt_dir':'results/third_order_feedback_v1',
          'root_source_identities':{'scripts/third_order_feedback.cpp':src['scripts/third_order_feedback.cpp'],
                                    'scripts/third_order_feedback_verify.py':src['scripts/third_order_feedback_verify.py']},
          'own_source_identities':{'scratch/third_order_feedback_independent_v1/audit.py':src['scratch/third_order_feedback_independent_v1/audit.py'],
                                   'scratch/third_order_feedback_independent_v1/independent.cpp':src['scratch/third_order_feedback_independent_v1/independent.cpp']},
          'menu':{'modulus':83,'cap':30,'b1':[0,82],'b2':[0,82],'b3':[1,82],
                  'filters_per_body':FILTERS,'bodies':8,'total_filters':8*FILTERS,
                  'first_outputs_dropped':3,'rejection_rule':'stop at first 31st distinct residual'},
          'criterion':'independent complete coefficient census per body must match root totals, first-31 prefix histogram, survivor maps/supports, and body bindings; no surviving tuple for any body is only scoped exclusion.',
          'process_caps_seconds':{'compile':60,'independent_screen':60},
          'scope':'source/synthetic controls plus authorized exact first-eight projections; no ninth/private fixture',
          'sources':src}
    save_exclusive(HERE/'STARTED.json',spec)
    return spec

def wire(p,cap,bodies):
    return f'{p} {cap} {len(bodies)}\n'+'\n'.join(str(len(b))+' '+' '.join(map(str,b)) for b in bodies)+'\n'
def run(binary,p,cap,bodies):
    t=time.monotonic()
    proc=subprocess.run([str(binary)],input=wire(p,cap,bodies),text=True,capture_output=True,timeout=60,check=True)
    rows=json.loads(proc.stdout)
    if len(rows)!=len(bodies): raise ValueError('independent kernel body count mismatch')
    for b,r in zip(bodies,rows):
        if r['accepted']+r['rejected']!=p*p*(p-1): raise ValueError('independent coefficient census mismatch')
        if sum(r['rejection_prefix_histogram'])!=r['rejected']: raise ValueError('independent histogram sum mismatch')
        if r['survivors_truncated']!=(r['accepted']>1024): raise ValueError('independent survivor truncation flag mismatch')
    return rows,time.monotonic()-t

def oracle(c,p,cap):
    hist=[0]*(len(c)+1); survivors=[]
    for b1,b2,b3 in itertools.product(range(p),range(p),range(1,p)):
        seen=set()
        for step,i in enumerate(range(3,len(c)),1):
            seen.add((c[i]-b1*c[i-1]-b2*c[i-2]-b3*c[i-3])%p)
            if len(seen)>cap:
                hist[step]+=1; break
        else: survivors.append([b1,b2,b3,len(seen)])
    return {'accepted':len(survivors),'rejected':sum(hist),'survivors_truncated':len(survivors)>1024,
            'rejection_prefix_histogram':hist,'survivors':survivors[:1024]}

def residual(c,b,p): return [(c[i]-sum(b[j]*c[i-j-1] for j in range(3)))%p for i in range(3,len(c))]

def debruijn(k,n):
    a=[0]*(k*n); seq=[]
    def db(t,p):
        if t>n:
            if n%p==0:seq.extend(a[1:p+1])
        else:
            a[t]=a[t-p];db(t+1,p)
            for j in range(a[t-p]+1,k):a[t]=j;db(t+1,t)
    db(1,1);return seq+seq[:n-1]

def verify_tiny_and_synthetic(binary,controls):
    if controls.get('status')!='PASS': raise ValueError('producer synthetic controls did not pass')
    tiny=controls.get('tiny_native_oracle',[])
    if len(tiny)!=6: raise ValueError('expected six tiny-field/cap control batches')
    for item in tiny:
        want=[oracle(c,item['modulus'],item['cap']) for c in item['bodies']]
        got,_=run(binary,item['modulus'],item['cap'],item['bodies'])
        if got!=want or got!=item['result']: raise ValueError('tiny exhaustive oracle/control disagreement')
    negative=controls['negative_cipher']
    if len({tuple(negative[i:i+4]) for i in range(len(negative)-3)})!=81:
        raise ValueError('stored negative control is not de Bruijn(3,4)')
    neg,_=run(binary,3,2,[negative]); neg=neg[0]
    if neg!=controls['negative_result'] or neg!=oracle(negative,3,2) or neg['accepted']!=0:
        raise ValueError('negative-control agreement failure')
    if controls.get('affine_identity_checks')!=2200:
        raise ValueError('unexpected small-field affine/reversal identity count')
    # Independently redo all tiny coefficient identities, not just trust count.
    identity_count=0
    for p in (3,5,7):
        c=[(7*i*i+3*i+1)%p for i in range(47)]
        for b in itertools.product(range(p),range(p),range(1,p)):
            r=pow(b[2],-1,p); bp=(-b[1]*r%p,-b[0]*r%p,r)
            q=residual(c,b,p)
            if residual(c[::-1],bp,p)!=[(-r*x)%p for x in q[::-1]]: raise ValueError('tiny reversal identity failure')
            for u in range(1,p):
                v=(b[0]+2*b[1]+b[2])%p
                q2=residual([(u*x+v)%p for x in c],b,p)
                if q2!=[(u*x+v*(1-sum(b)))%p for x in q]: raise ValueError('tiny affine identity failure')
                identity_count+=1
    if identity_count!=2200: raise ValueError('independent identity menu count mismatch')
    plants=controls['plants']; plantrows=controls['plant_results']; b=(4,9,7)
    if len(plants)!=3 or len(plantrows)!=3: raise ValueError('missing F83 boundary plants')
    got,_=run(binary,83,30,[x['cipher'] for x in plants])
    if got!=plantrows: raise ValueError('independent F83 plant filter output mismatch')
    for plant,row in zip(plants,got):
        plain=plant['residual']; c=plant['cipher']; k=plant['alphabet_size']
        if len(c)!=144 or len(plain)!=141 or len(set(plain))!=k: raise ValueError('plant shape/support mismatch')
        if residual(c,b,83)!=plain: raise ValueError('planted coefficient does not regenerate residual')
        if row['survivors_truncated']: raise ValueError('control survivor list truncated')
        for b1,b2,b3,count in row['survivors']:
            if len(set(residual(c,(b1,b2,b3),83)))!=count: raise ValueError('stored control survivor support mismatch')
        planted=[4,9,7,k]
        if (planted in row['survivors'])!=(k<=30): raise ValueError('26/30/31 planted boundary mismatch')
    if sum(len(x['bodies']) for x in tiny)!=18: raise ValueError('expected 18 tiny body oracles')
    return {'tiny_controls_checked':len(tiny),'tiny_body_oracles_checked':sum(len(x['bodies']) for x in tiny),
            'identity_checks_recomputed':identity_count,'negative_control':'PASS',
            'F83_boundary_plants_checked':len(plants),'F83_stored_survivors_support_checked':sum(len(x['survivors']) for x in got)}

def main():
    spec=started()  # exclusive marker, before opening/hash of either actual projection/result
    out={}
    try:
        # All subsequent actual/result reads are restricted to the paths named in the assignment/brief.
        input_path=ROOT/spec['input_path']
        blob=input_path.read_bytes()
        input_sha=hashlib.sha256(blob).hexdigest()
        if input_sha!=spec['input_sha256_from_brief']: raise ValueError('brief-pinned isolated input digest mismatch')
        isolated=json.loads(blob); rows=isolated.get('body_rows')
        if not isinstance(rows,list) or len(rows)!=8: raise ValueError('isolated input must contain exactly eight body_rows')
        names=[x[0] for x in rows]; bodies=[x[1] for x in rows]
        if len(set(names))!=8 or [len(x) for x in bodies]!=LENGTHS: raise ValueError('brief snapshot body names/lengths mismatch')
        if any(type(v)!=int or not 0<=v<83 for body in bodies for v in body) or sum(map(len,bodies))!=914:
            raise ValueError('brief snapshot label schema/total mismatch')
        # Explicitly authorized root projection comparison is body_rows only.
        proj=ROOT/'results/breadth_first_eight_v1.json'
        proj_blob=proj.read_bytes()
        projection_sha=hashlib.sha256(proj_blob).hexdigest()
        if projection_sha!=EXPECTED_ROOT_INPUT_SHA: raise ValueError('root projection digest differs from coordinator-pinned value')
        projected=json.loads(proj_blob).get('body_rows')
        if projected!=rows: raise ValueError('root-used first-eight body_rows differ from brief-pinned isolated snapshot')
        root_started=readj(ROOT_OUT/'STARTED.json')
        root_build=readj(ROOT_OUT/'build.json')
        root_controls=readj(ROOT_OUT/'controls.json')
        root_result=readj(ROOT_OUT/'result.json')
        root_completion=readj(ROOT_OUT/'COMPLETION.json')
        root_source_map={Path(k).as_posix():v for k,v in root_started.get('sources',{}).items()}
        for rel,d in spec['root_source_identities'].items():
            if root_source_map.get(rel)!=d: raise ValueError(f'root STARTED source binding mismatch: {rel}')
        if root_started.get('input_sha256')!=EXPECTED_ROOT_INPUT_SHA or root_started.get('lengths')!=LENGTHS:
            raise ValueError('root STARTED input binding/menu mismatch')
        if root_completion.get('result_sha256')!=digest(ROOT_OUT/'result.json') or root_completion.get('controls_sha256')!=digest(ROOT_OUT/'controls.json'):
            raise ValueError('root completion receipt hash mismatch')
        if root_completion.get('status')!=root_result.get('status'):
            raise ValueError('root completion/result status mismatch')
        bin_dir=ROOT/'scratch/third_order_feedback_independent_v1'
        binary=bin_dir/'independent.exe'
        build=subprocess.run([str(COMPILER),'-std=c++17','-O2',str(CPP),'-o',str(binary)],
                             capture_output=True,text=True,timeout=60,check=True)
        build_hash=digest(binary)
        control_audit=verify_tiny_and_synthetic(binary,root_controls)
        independent_rows,seconds=run(binary,83,CAP,bodies)
        for name,row in zip(names,independent_rows): row['name']=name
        if independent_rows!=root_result.get('rows'): raise ValueError('independent actual row classification/histogram/survivors mismatch')
        if root_result.get('filters_tested')!=8*FILTERS: raise ValueError('root total filter count mismatch')
        if root_result.get('seconds') is None: raise ValueError('root actual timing field missing')
        actual_status=('SCOPED_EXCLUSION' if any(x['accepted']==0 for x in independent_rows) else 'COMPATIBLE_NOT_DECODED')
        if any(x['survivors_truncated'] for x in independent_rows): actual_status='UNKNOWN_RECORD_LIMIT'
        if actual_status!=root_result.get('status'): raise ValueError('independent status differs from root')
        result={'schema':'third-order-independent-audit-v1','status':'PASS',
                'scope':'independent exact full coefficient audit; no language/general feedback exclusion',
                'input':{'path':spec['input_path'],'sha256':input_sha,'bodies':len(bodies),'total_labels':914,
                         'lengths':LENGTHS,'matches_authorized_root_projection_body_rows':True,
                         'root_projection_sha256':projection_sha},
                'root_attempt':{'status':root_result['status'],'source_hashes_match':True,
                                'completion_receipt_verified':True,'root_input_hash':root_started['input_sha256']},
                'independent_kernel':{'source_sha256':digest(CPP),'binary_sha256':build_hash,
                                      'compiler_stdout':build.stdout,'compiler_stderr':build.stderr,
                                      'filters_per_body':FILTERS,'filters_total':8*FILTERS,
                                      'elapsed_seconds':seconds},
                'synthetic_controls':control_audit,
                'rows':independent_rows,
                'interpretation':'Only the stated numeric third-order linear input-driven family with at most 30 affine plaintext codes is excluded if any row has zero survivors. This does not exclude nonlinear relabeling, homophony, position keys, other state or readout mechanisms.'}
        save_exclusive(HERE/'result.json',result)
        save_exclusive(HERE/'COMPLETION.json',{'status':'PASS','result_sha256':digest(HERE/'result.json'),
                                               'started_sha256':digest(HERE/'STARTED.json'),
                                               'input_sha256':input_sha,'kernel_source_sha256':digest(CPP)})
        print(json.dumps({'status':'PASS','filters':8*FILTERS,'accepted':[x['accepted'] for x in independent_rows],
                          'independent_seconds':seconds}))
    except Exception as e:
        save_exclusive(HERE/'FAILURE.json',{'status':'UNKNOWN','error':type(e).__name__,'detail':str(e),
                                             'started_sha256':digest(HERE/'STARTED.json')})
        raise

if __name__=='__main__': main()
