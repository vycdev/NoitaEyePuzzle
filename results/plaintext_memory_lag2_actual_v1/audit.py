"""Exact lag-2 plaintext-memory support screen and synthetic controls."""
import hashlib,itertools,json,re,random,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
SRC=Path(__file__).resolve()
PRIOR=ROOT/'scratch/feedback_model_gap_v1/lagged_memory.py'
BRIEF=ROOT/'scratch/luna_breadth_brief_v3.md'
INPUT_REL='scratch/luna_first_eight_input_v1.json'
LENGTHS=[98,102,117,101,136,123,118,119]
M=83; CAP=30; REP_PER_BETA=M*M; REP_TOTAL=M**3
DEADLINE=None

class AuditTimeout(RuntimeError): pass

def explicit(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save_exclusive(path,obj):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,indent=2); f.write('\n')
def expected_input_sha():
    text=BRIEF.read_text(encoding='utf-8-sig')
    match=re.search(r'Exact path:\s*scratch/luna_first_eight_input_v1\.json\s*\nSHA256:\s*([0-9a-f]{64})',text)
    if not match: raise ValueError('could not parse input digest from brief')
    return match.group(1)
def freeze_started():
    expected=expected_input_sha()
    sources={p.resolve().relative_to(ROOT).as_posix():sha(p) for p in (SRC,PRIOR)}
    record={'schema':'plaintext-memory-lag2-actual-started-v1','input_path':INPUT_REL,
        'input_sha256_from_brief':expected,'sources':sources,
        'model':'q[i]=c[i]+beta*q[i-2]+delta mod83, i>=2; plaintext support counts q0,q1 and every generated q',
        'menu':{'directions':['forward','full_token_order_reverse'],
                'beta':[0,82],'beta_not_1_reps_per_body_direction':82*M*M,
                'beta_1_gauge_reps_per_body_direction':M*M,'total_reps_per_body_direction':REP_TOTAL,
                'support_cap':CAP,'max_saved_survivor_records':1024,
                'codebook_policy':'each body and direction may independently choose its <=30 numeric code set and beta; necessary relaxed screen',
                'beta_not_1_gauge':'common q translation sets delta=0; enumerate all q0,q1',
                'beta_1_gauge':'common q translation fixes q0=0; enumerate relative q1 and delta',
                'support_policy':'include q0,q1; histogram support size over all representative parameter cases; retain per-beta minimum and one witness'},
        'criteria':{'direction_viable':'every body has at least one beta with <=30 support and complete saved survivors',
                    'direction_excluded':'at least one body has zero <=30 survivors in that direction, with no record cap',
                    'record_cap':'more than 1024 survivors in any body-direction means UNKNOWN_RECORD_CAP, even though exact counts/histograms are retained',
                    'interpretation':'necessary scoped test only; no general plaintext-memory or decoder claim'},
        'process_cap_seconds':60,'random_seed':850603,'randomness':'synthetic controls only; actual menu deterministic'}
    record['source_sha256']=sources
    save_exclusive(HERE/'STARTED.json',record)
    return record

def masks(cipher,beta,modulus,parity,seed,delta=0):
    q=seed%modulus; mask=1<<q
    for i in range(parity+2,len(cipher),2):
        q=(cipher[i]+beta*q+delta)%modulus; mask|=1<<q
    return mask

def exact_fixed(cipher,beta,modulus):
    beta%=modulus; best=None
    hist=[0]*(modulus+1); witness=None
    if beta!=1:
        even=[masks(cipher,beta,modulus,0,s,0) for s in range(modulus)]
        odd=[masks(cipher,beta,modulus,1,s,0) for s in range(modulus)]
        for q0,me in enumerate(even):
            for q1,mo in enumerate(odd):
                u=me|mo; size=u.bit_count(); hist[size]+=1
                if best is None or size<best[0]: best=(size,q0,q1,0,u)
    else:
        for delta in range(modulus):
            me=masks(cipher,1,modulus,0,0,delta)
            for q1 in range(modulus):
                mo=masks(cipher,1,modulus,1,q1,delta)
                u=me|mo; size=u.bit_count(); hist[size]+=1
                if best is None or size<best[0]: best=(size,0,q1,delta,u)
    witness={'q0':best[1],'q1_or_relative':best[2],'delta':best[3],
             'support_values':[x for x in range(modulus) if (best[4]>>x)&1]}
    return {'minimum_support':best[0],'minimizer':witness,'support_histogram':hist,
            'representatives':REP_PER_BETA}

def raw_decode(cipher,beta,delta,q0,q1,modulus):
    q=[q0%modulus,q1%modulus]
    for i in range(2,len(cipher)): q.append((cipher[i]+beta*q[i-2]+delta)%modulus)
    return q
def full_oracle_min(cipher,beta,modulus):
    return min(len(set(raw_decode(cipher,beta,d,x,y,modulus)))
               for d in range(modulus) for x in range(modulus) for y in range(modulus))
def all_beta(cipher,modulus,cap,deadline=None):
    beta_rows=[]; total_hist=[0]*(modulus+1); survivors=[]; survivor_count=0
    for beta in range(modulus):
        if deadline is not None and time.monotonic()>deadline: raise AuditTimeout('60s process cap reached during actual scan')
        row=exact_fixed(cipher,beta,modulus); beta_rows.append({'beta':beta,'minimum_support':row['minimum_support'],'minimizer':row['minimizer']})
        for i,n in enumerate(row['support_histogram']): total_hist[i]+=n
        if row['minimum_support']<=cap:
            # Keep every representative attaining <= cap, with fixed beta-major ordering.
            if beta!=1:
                even=[masks(cipher,beta,modulus,0,s) for s in range(modulus)]
                odd=[masks(cipher,beta,modulus,1,s) for s in range(modulus)]
                for q0,me in enumerate(even):
                    for q1,mo in enumerate(odd):
                        u=me|mo; size=u.bit_count()
                        if size<=cap:
                            survivor_count+=1
                            if len(survivors)<1024: survivors.append({'beta':beta,'q0':q0,'q1':q1,'delta':0,'support':size})
            else:
                for delta in range(modulus):
                    me=masks(cipher,1,modulus,0,0,delta)
                    for q1 in range(modulus):
                        size=(me|masks(cipher,1,modulus,1,q1,delta)).bit_count()
                        if size<=cap:
                            survivor_count+=1
                            if len(survivors)<1024: survivors.append({'beta':1,'q0':0,'q1_relative':q1,'delta':delta,'support':size})
    return {'reps_total':sum(r['representatives'] for r in beta_rows),
            'minimum_by_beta':beta_rows,'global_support_histogram':total_hist,
            'survivor_count':survivor_count,'survivors':survivors,
            'survivors_truncated':survivor_count>1024}

def tiny_controls():
    # Exact raw enumeration oracle against gauge-reduced exact union support.
    checked={}
    for mod,length in ((3,5),(5,4)):
        streams=0; comparisons=0
        for c in itertools.product(range(mod),repeat=length):
            c=list(c); streams+=1
            for beta in range(mod):
                raw=full_oracle_min(c,beta,mod)
                reduced=exact_fixed(c,beta,mod)['minimum_support']
                explicit(raw==reduced,f'gauge/oracle mismatch M={mod}, beta={beta}, c={c}, {raw}!={reduced}')
                comparisons+=1
        checked[str(mod)]={'all_cipher_streams':streams,'beta_comparisons':comparisons}
    fixture=[0,3,0,3,1,4]
    mins=[min(masks(fixture,0,5,r,s).bit_count() for s in range(5)) for r in (0,1)]
    exact=exact_fixed(fixture,0,5)['minimum_support']
    explicit(mins==[2,2] and exact==4 and exact>3,'union fixture failed')
    rng=random.Random(850603); positives=[]
    for beta,delta,k,n in ((0,22,13,63),(1,17,15,64),(19,32,30,65),(82,5,11,67)):
        q=[rng.randrange(k) for _ in range(n)]
        inv=1
        c=q[:2]+[(q[i]-beta*q[i-2]-delta)%83 for i in range(2,n)]
        row=exact_fixed(c,beta,83)
        explicit(row['minimum_support']<=k,'M83 plant not feasible')
        positives.append({'beta':beta,'K':k,'support_minimum':row['minimum_support']})
    # Complete coefficient menu on a short planted positive; confirms rep arithmetic.
    q=[rng.randrange(9) for _ in range(24)]; c=q[:2]+[(q[i]-7*q[i-2]-12)%83 for i in range(2,len(q))]
    menu=all_beta(c,83,9)
    explicit(menu['reps_total']==83**3==571787 and menu['minimum_by_beta'][7]['minimum_support']<=9,
             'full mod83 synthetic menu failed')
    return {'status':'PASS','tiny_oracle_comparisons':checked,
            'union_fixture':{'chain_minima':mins,'old_max_bound':max(mins),'exact_union_minimum':exact,'K_rejected':3},
            'M83_plant_positives':positives,'full_beta_menu_reps':menu['reps_total'],
            'full_menu_feasible_betas':[i for i,r in enumerate(menu['minimum_by_beta']) if r['minimum_support']<=9]}

def main():
    started=freeze_started()  # marker is exclusive and precedes input hash/read
    global DEADLINE
    clock0=time.monotonic(); DEADLINE=clock0+60
    controls=tiny_controls(); save_exclusive(HERE/'controls.json',controls)
    ipath=ROOT/started['input_path']; blob=ipath.read_bytes(); observed=hashlib.sha256(blob).hexdigest()
    if observed!=started['input_sha256_from_brief']: raise ValueError('input SHA does not match brief')
    data=json.loads(blob); rows=data.get('body_rows')
    if not isinstance(rows,list) or len(rows)!=8: raise ValueError('expected exactly eight body_rows')
    names=[r[0] for r in rows]; bodies=[r[1] for r in rows]
    if len(set(names))!=8 or [len(c) for c in bodies]!=LENGTHS: raise ValueError('input names/lengths differ from frozen menu')
    if sum(map(len,bodies))!=914 or any(type(x)!=int or not 0<=x<83 for c in bodies for x in c):
        raise ValueError('input labels or total count invalid')
    screens=[]
    for direction in ('forward','reverse_token_order'):
        for name,body in zip(names,bodies):
            stream=body if direction=='forward' else body[::-1]
            row=all_beta(stream,83,CAP,DEADLINE); row.update({'name':name,'direction':direction,'body_length':len(body)})
            screens.append(row)
    elapsed=time.monotonic()-clock0
    if elapsed>60: raise AuditTimeout(f'whole actual process exceeded 60 seconds ({elapsed:.3f})')
    direction_summary={}
    cap_any=any(x['survivors_truncated'] for x in screens)
    for direction in ('forward','reverse_token_order'):
        subset=[x for x in screens if x['direction']==direction]
        direction_summary[direction]={'every_body_feasible':all(x['survivor_count']>0 for x in subset),
            'any_body_has_zero_survivors':any(x['survivor_count']==0 for x in subset),
            'total_survivors':sum(x['survivor_count'] for x in subset),
            'record_cap_hit':any(x['survivors_truncated'] for x in subset)}
    result={'schema':'plaintext-memory-lag2-exact-support-v1','status':'UNKNOWN_RECORD_CAP' if cap_any else 'CLASSIFIED',
        'input':{'path':started['input_path'],'sha256':observed,'body_count':len(bodies),'total_labels':914,'lengths':LENGTHS},
        'model':started['model'],'menu':started['menu'],'controls_status':controls['status'],
        'process_elapsed_seconds':elapsed,'reps_total_per_body_direction':REP_TOTAL,
        'reps_total_all_bodies_directions':REP_TOTAL*8*2,
        'directions':direction_summary,'rows':screens,
        'interpretation':'Exact per-body necessary support feasibility for the stated lag-2 plaintext-memory model; bodies independently choose beta and <=30 codebook. No common-key fit is established; no broader plaintext-memory exclusion is claimed.'}
    save_exclusive(HERE/'result.json',result)
    save_exclusive(HERE/'COMPLETION.json',{'status':result['status'],'result_sha256':sha(HERE/'result.json'),
        'started_sha256':sha(HERE/'STARTED.json'),'controls_sha256':sha(HERE/'controls.json'),'input_sha256':observed})
    print(json.dumps({'status':result['status'],'reps':result['reps_total_all_bodies_directions'],
                      'seconds':elapsed,'survivors':{d:direction_summary[d]['total_survivors'] for d in direction_summary}}))

if __name__=='__main__':
    try: main()
    except Exception as exc:
        failure={'status':'UNKNOWN','error':type(exc).__name__,'detail':str(exc)}
        if (HERE/'STARTED.json').exists(): failure['started_sha256']=sha(HERE/'STARTED.json')
        try: save_exclusive(HERE/'FAILURE.json',failure)
        except FileExistsError: pass
        raise
