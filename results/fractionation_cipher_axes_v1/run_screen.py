"""Common within-trigram base-five axis permutations before fractionation.

Synthetic controls are run first. The first-eight input is opened only after an
exclusive STARTED marker freezes the source, menu, expected digest and criterion.
"""
import argparse, hashlib, itertools, json, random, re, subprocess, sys, time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
BASE_SOURCE = ROOT / 'scripts/breadth_fractionation.py'
NOTE_SOURCE = ROOT / 'notes/BREADTH_SCREEN.md'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
INPUT = ROOT / 'scratch/luna_first_eight_input_v1.json'
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
PERIODS = tuple(range(1, 137))
PERMS = tuple(itertools.permutations(range(3)))
IDENTITY = (0, 1, 2)
NEW_PERMS = tuple(p for p in PERMS if p != IDENTITY)
SUPPORT_CAP = 30
SYNTHETIC_SEED_START = 910000
PROCESS_TIMEOUT_SECONDS = 60
INPUT_SHA_PATTERN = re.compile(r'^SHA256: ([0-9a-f]{64})$', re.M)


def sha(raw): return hashlib.sha256(raw).hexdigest()

def require(condition, message):
    if not condition: raise RuntimeError(message)

def digits_for(values):
    out=[]
    for v in values:
        require(type(v) is int and 0 <= v < 125, 'base-five label out of range')
        out.extend((v//25,(v//5)%5,v%5))
    return out

def prod_transform(values, perm, period, reverse=False):
    """Apply perm inside each input trigram, reverse full digits if asked, then unmix blocks."""
    flat=[]
    for v in values:
        trip=(v//25,(v//5)%5,v%5)
        flat.extend(trip[k] for k in perm)
    if reverse: flat.reverse()
    out=[]
    width_digits=3*period
    for start in range(0,len(flat),width_digits):
        block=flat[start:start+width_digits]
        width=len(block)//3
        for j in range(width):
            out.append(25*block[j]+5*block[width+j]+block[2*width+j])
    return out

def oracle_matrix(values, perm, period, reverse=False):
    """Independent route: tuples, full reversal by token+coordinate, then literal block matrices."""
    token_rows=[]
    for v in values:
        t=(v//25,(v//5)%5,v%5)
        token_rows.append(tuple(t[k] for k in perm))
    if reverse:
        token_rows=[tuple(reversed(t)) for t in reversed(token_rows)]
    digit_rows=[x for t in token_rows for x in t]
    output=[]
    block_digit_width=3*period
    for block_at in range(0,len(digit_rows),block_digit_width):
        block=digit_rows[block_at:block_at+block_digit_width]
        w=len(block)//3
        matrix=[(block[i],block[w+i],block[2*w+i]) for i in range(w)]
        output.extend(25*a+5*b+c for a,b,c in matrix)
    return output

def fractionate(values, period):
    """Synthetic inverse fractionator: coordinate rows then regroup into triplets."""
    out=[]
    for at in range(0,len(values),period):
        triples=[(v//25,(v//5)%5,v%5) for v in values[at:at+period]]
        flat=[t[axis] for axis in range(3) for t in triples]
        out.extend(tuple(flat[i:i+3]) for i in range(0,len(flat),3))
    return out

def pack(triples):
    return [25*a+5*b+c for a,b,c in triples]

def synthetic_controls():
    # Direct matrix oracle over exhaustive tiny sequences, all six axes, directions,
    # every period through len+1 (including the final short block).
    checks=0
    vals=(0,1,24,26,31,82,124)
    for n in range(1,5):
        for seq in itertools.product(vals, repeat=n):
            for perm in PERMS:
                for reverse in (False,True):
                    for period in range(1,n+2):
                        got=prod_transform(seq,perm,period,reverse)
                        want=oracle_matrix(seq,perm,period,reverse)
                        require(got==want, 'production transform disagrees with matrix oracle')
                        checks+=1
    # Counterexample to quotienting the input-axis permutation into a mere output-axis rename.
    p=(1,0,2); inv=tuple(p.index(i) for i in range(3)); period=4
    witness=None
    for seed in range(SYNTHETIC_SEED_START,SYNTHETIC_SEED_START+128):
        rng=random.Random(seed)
        alphabet_size=20
        key=rng.sample(range(125),alphabet_size)
        plains=[]
        for n in (61,53,47,59,43,67,41,37):
            state_seq=[rng.randrange(alphabet_size) for _ in range(n)]
            plains.append([key[s] for s in state_seq])
        plains[0][:alphabet_size]=key[:alphabet_size]
        observed=[]
        for plain in plains:
            permuted=fractionate(plain,period)
            observed.append(pack([tuple(t[inv[k]] for k in range(3)) for t in permuted]))
        recovered=[prod_transform(b,p,period,False) for b in observed]
        identity=[prod_transform(b,IDENTITY,period,False) for b in observed]
        correct_support=len(set(v for body in recovered[:6] for v in body))
        identity_support=len(set(v for body in identity for v in body))
        if recovered==plains and correct_support==alphabet_size and identity_support>SUPPORT_CAP:
            witness={'seed':seed,'period':period,'alphabet_size':alphabet_size,
                     'correct_support':correct_support,'identity_full_support':identity_support,
                     'permutation':list(p),'all_bodies_roundtrip':True}
            break
    require(witness is not None,'did not find fixed synthetic non-quotient witness')
    # Within-trigram common permutations are exactly six group elements; the menu
    # is the five nonidentity elements, never 6^83 per-label choices.
    return {'status':'PASS_SYNTHETIC_CONTROLS','actual_input_read':False,
            'direct_oracle_comparisons':checks,'synthetic_nonquotient_witness':witness,
            'menu_size':len(NEW_PERMS),'menu': [list(p) for p in NEW_PERMS],
            'identity_actual_screen_repeated':False}

def save_exclusive(path, obj):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,ensure_ascii=False,sort_keys=True,indent=2); f.write('\n')

def actual_screen(body_rows):
    cases=[]
    for perm in NEW_PERMS:
        for direction in ('forward','reverse_full_digit_stream'):
            for period in PERIODS:
                outputs=[prod_transform(vals,perm,period,
                                         direction=='reverse_full_digit_stream')
                         for _,vals in body_rows]
                fit=set(v for body in outputs[:6] for v in body)
                held=set(v for body in outputs[6:] for v in body)
                full=fit|held
                cases.append({'permutation':list(perm),'direction':direction,'period':period,
                              'fit_support':len(fit),'held_support':len(held),
                              'full_support':len(full),'passes_support_le_30':len(full)<=SUPPORT_CAP})
    histogram=dict(sorted(Counter(c['full_support'] for c in cases).items()))
    grouped={}
    for p in NEW_PERMS:
        for direction in ('forward','reverse_full_digit_stream'):
            rows=[c for c in cases if tuple(c['permutation'])==p and c['direction']==direction]
            grouped[f'{"".join(map(str,p))}:{direction}']={
                'minimum_full_support':min(c['full_support'] for c in rows),
                'fit_minimum':min(c['fit_support'] for c in rows),
                'held_minimum':min(c['held_support'] for c in rows),
                'passing_periods':[c['period'] for c in rows if c['passes_support_le_30']],
                'histogram':dict(sorted(Counter(c['full_support'] for c in rows).items()))}
    return {'status':'COMPLETED_SCOPED_SUPPORT_SCREEN','cases':cases,
            'case_count':len(cases),'expected_case_count':1360,
            'full_support_histogram':histogram,
            'minimum_full_support':min(c['full_support'] for c in cases),
            'passing_count':sum(c['passes_support_le_30'] for c in cases),
            'passing_cases':[c for c in cases if c['passes_support_le_30']],
            'permutation_direction_summary':grouped,
            'identity_settings_rerun':False,'support_only_not_plaintext':True}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--worker',action='store_true'); ap.add_argument('--body-file',type=Path)
    args=ap.parse_args()
    if args.worker:
        rows=json.loads(args.body_file.read_text(encoding='utf-8'))['body_rows']
        res=actual_screen(rows)
        save_exclusive(HERE/'actual_worker_result.json',res)
        print(json.dumps({k:res[k] for k in ('status','case_count','minimum_full_support','passing_count')},sort_keys=True))
        return
    controls=synthetic_controls()
    control_path=HERE/'synthetic_controls.json'
    if control_path.exists():
        prior=json.loads(control_path.read_text(encoding='utf-8'))
        require(prior==controls,'existing synthetic control record differs from frozen control rerun')
    else:
        save_exclusive(control_path,controls)
    producer=Path(__file__).resolve(); base=BASE_SOURCE; note=NOTE_SOURCE; brief=BRIEF
    brief_text=brief.read_text(encoding='utf-8')
    m=INPUT_SHA_PATTERN.search(brief_text)
    require(m is not None,'could not parse exact SHA256 literal from v3 brief')
    expected_input_sha=m.group(1)
    authorities={'producer':{'path':str(producer),'sha256':sha(producer.read_bytes())},
                 'existing_fractionation_source':{'path':str(base),'sha256':sha(base.read_bytes())},
                 'scope_note':{'path':str(note),'sha256':sha(note.read_bytes())},
                 'synthetic_controls':{'path':str(HERE/'synthetic_controls.json'),
                                       'sha256':sha((HERE/'synthetic_controls.json').read_bytes())},
                 'brief':{'path':str(brief),'sha256':sha(brief_text.encode('utf-8'))}}
    started={'schema':'fractionation-cipher-axis-permutation-started-v1',
        'hypothesis':'One common S3 permutation is applied inside every canonical base-five cipher trigram before period-block unfractionation. It is global, not one of 6^83 label-specific permutations.',
        'design':{'new_menu':[list(p) for p in NEW_PERMS], 'identity_excluded_because_prior_screen_closed':True,
                  'periods':list(PERIODS),'directions':['forward','reverse_full_digit_stream'],
                  'order':'permute each trigram, flatten, optionally reverse the full resulting digit stream independently per body, then reset period blocks per body and deinterleave; final short block uses its actual width.',
                  'body_lengths':list(LENGTHS),'fit_bodies':[0,1,2,3,4,5],'held_bodies':[6,7],
                  'criterion':'pooled reconstructed triple support <=30; retain complete per-setting support counts, histogram and minima; support is necessary only, not decoding.',
                  'case_count':len(NEW_PERMS)*len(PERIODS)*2,'process_timeout_seconds':PROCESS_TIMEOUT_SECONDS,
                  'periods_above_136_equivalent_to_136':True,'no plaintext/model selection claim':True,
                  'ninth_accessed':False,'private_data_accessed':False},
        'input':{'path':str(INPUT),'sha256_from_brief':expected_input_sha,'expected_bodies':8,'expected_labels':914},
        'authorities':authorities,'synthetic_controls_passed_before_marker':True,
        'input_read_or_hashed_only_after_marker':True}
    marker=HERE/'STARTED.json'
    save_exclusive(marker,started)
    raw=INPUT.read_bytes()
    observed_sha=sha(raw)
    require(observed_sha==expected_input_sha,'isolated input digest does not match brief')
    data=json.loads(raw.decode('utf-8'))
    rows=data.get('body_rows')
    require(isinstance(rows,list) and len(rows)==8,'input must contain exactly eight body rows')
    require(tuple(len(v) for _,v in rows)==LENGTHS,'body lengths differ from frozen menu')
    require(sum(len(v) for _,v in rows)==914,'cipher event count mismatch')
    require(all(type(x) is int and 0<=x<=82 for _,v in rows for x in v),'label outside0..82')
    input_binding={'path':str(INPUT),'sha256':observed_sha,'body_names':[n for n,_ in rows],
                   'body_lengths':[len(v) for _,v in rows],'event_count':sum(len(v) for _,v in rows)}
    save_exclusive(HERE/'input_binding.json',input_binding)
    body_file=HERE/'body_rows.json'
    save_exclusive(body_file,{'body_rows':rows})
    start=time.monotonic()
    try:
        child=subprocess.run([sys.executable,str(producer),'--worker','--body-file',str(body_file.resolve())],
                             capture_output=True,text=True,timeout=PROCESS_TIMEOUT_SECONDS,check=False)
        elapsed=time.monotonic()-start
        if child.returncode!=0 or not (HERE/'actual_worker_result.json').exists():
            status='UNKNOWN_WORKER_EXCEPTION'; detail=(child.stderr or child.stdout)[-2000:]
        else:
            result=json.loads((HERE/'actual_worker_result.json').read_text(encoding='utf-8'))
            status=result['status']; detail=child.stdout[-1000:]
    except subprocess.TimeoutExpired:
        elapsed=time.monotonic()-start; status='UNKNOWN_TIMEOUT'; detail='60 second process cap; no partial rejection claim'
    completion={'schema':'fractionation-cipher-axis-permutation-completion-v1','status':status,
                'elapsed_seconds':round(elapsed,3),'started_sha256':sha(marker.read_bytes()),
                'input_binding_sha256':sha((HERE/'input_binding.json').read_bytes()),
                'actual_worker_result_present':(HERE/'actual_worker_result.json').exists(),
                'stdout_or_exception_tail':detail,'ninth_accessed':False,
                'plaintext_or_generating_mechanism_recovered':False}
    save_exclusive(HERE/'completion.json',completion)
    print(json.dumps(completion,sort_keys=True))

if __name__=='__main__': main()
