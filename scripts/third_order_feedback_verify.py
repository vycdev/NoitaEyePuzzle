"""Frozen exhaustive third-order F83 ciphertext-feedback support screen."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
CPP = ROOT / 'scripts/third_order_feedback.cpp'
INPUT = ROOT / 'results/breadth_first_eight_v1.json'
INPUT_SHA = 'f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'
COMPILER = Path('C:/Program Files/LLVM/bin/clang++.exe')
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
SEED = 2026100503


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def residual(c, b, p):
    return [(c[i]-sum(b[j]*c[i-j-1] for j in range(3))) % p for i in range(3,len(c))]


def run(kernel, p, cap, bodies):
    wire = f'{p} {cap} {len(bodies)}\n' + '\n'.join(
        str(len(c))+' '+' '.join(map(str,c)) for c in bodies)+'\n'
    started = time.monotonic()
    proc = subprocess.run([str(kernel)], input=wire, text=True, capture_output=True, timeout=60, check=True)
    result = json.loads(proc.stdout)
    if len(result)!=len(bodies):
        raise ValueError('body count mismatch')
    for c, row in zip(bodies,result):
        if row['accepted']+row['rejected']!=p*p*(p-1):
            raise ValueError('coefficient coverage mismatch')
        if sum(row['rejection_prefix_histogram'])!=row['rejected']:
            raise ValueError('histogram mismatch')
    return result, time.monotonic()-started


def oracle(c,p,cap):
    hist = [0]*(len(c)+1)
    survivors = []
    for b1,b2,b3 in itertools.product(range(p),range(p),range(1,p)):
        seen = set()
        for i,q in enumerate(residual(c,(b1,b2,b3),p),1):
            seen.add(q)
            if len(seen)>cap:
                hist[i]+=1
                break
        else:
            survivors.append([b1,b2,b3,len(seen)])
    return {'accepted':len(survivors),'rejected':sum(hist),
            'survivors_truncated':len(survivors)>1024,
            'rejection_prefix_histogram':hist,'survivors':survivors[:1024]}


def debruijn(k,n):
    a=[0]*(k*n)
    seq=[]
    def db(t,p):
        if t>n:
            if n%p==0:seq.extend(a[1:p+1])
        else:
            a[t]=a[t-p]
            db(t+1,p)
            for j in range(a[t-p]+1,k):
                a[t]=j
                db(t+1,t)
    db(1,1)
    return seq+seq[:n-1]


def controls(kernel):
    rng=random.Random(SEED)
    tiny=[]
    identities=0
    for p in (3,5,7):
        bodies=[[rng.randrange(p) for _ in range(n)] for n in (9,25,47)]
        for cap in (1,p-1):
            got,_=run(kernel,p,cap,bodies)
            expected=[oracle(c,p,cap) for c in bodies]
            if got!=expected:raise ValueError('native/oracle disagreement')
            tiny.append({'modulus':p,'cap':cap,'bodies':bodies,'result':got})
        c=bodies[-1]
        for b in itertools.product(range(p),range(p),range(1,p)):
            r=pow(b[2],-1,p)
            reverse_b=(-b[1]*r%p,-b[0]*r%p,r)
            q=residual(c,b,p)
            if residual(c[::-1],reverse_b,p)!=[(-r*x)%p for x in q[::-1]]:
                raise ValueError('reversal identity')
            for u in range(1,p):
                v=(b[0]+2*b[1]+b[2])%p
                other=residual([(u*x+v)%p for x in c],b,p)
                if other!=[(u*x+v*(1-sum(b)))%p for x in q]:
                    raise ValueError('affine relabel identity')
                identities+=1
    negative=debruijn(3,4)
    if len({tuple(negative[i:i+4]) for i in range(len(negative)-3)})!=81:
        raise ValueError('de Bruijn fixture')
    neg_result,_=run(kernel,3,2,[negative])
    if neg_result[0]['accepted'] or neg_result[0]!=oracle(negative,3,2):
        raise ValueError('negative control')
    plants=[]
    planted_b=(4,9,7)
    for k in (26,30,31):
        plain=list(range(k))+[rng.randrange(k) for _ in range(141-k)]
        rng.shuffle(plain)
        c=[rng.randrange(83) for _ in range(3)]
        for q in plain:
            c.append((q+sum(planted_b[j]*c[-j-1] for j in range(3)))%83)
        if residual(c,planted_b,83)!=plain:raise ValueError('plant mismatch')
        plants.append({'alphabet_size':k,'cipher':c,'residual':plain})
    results,seconds=run(kernel,83,30,[row['cipher'] for row in plants])
    for plant,row in zip(plants,results):
        if row['survivors_truncated']:raise ValueError('control record limit')
        expected=list(planted_b)+[plant['alphabet_size']]
        if (expected in row['survivors'])!=(plant['alphabet_size']<=30):
            raise ValueError('30/31 alphabet boundary')
        # The full oracle is deliberately restricted to tiny fields; verify all
        # stored F83 survivors independently without repeating a large screen.
        for b1,b2,b3,count in row['survivors']:
            if len(set(residual(plant['cipher'],(b1,b2,b3),83)))!=count:
                raise ValueError('positive survivor mismatch')
    return {'status':'PASS','seed':SEED,'tiny_native_oracle':tiny,
            'affine_identity_checks':identities,'negative_cipher':negative,
            'negative_result':neg_result,'planted_coefficients':planted_b,
            'plants':plants,'plant_results':results,'plant_seconds':seconds}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',required=True,type=Path)
    args=parser.parse_args()
    out=args.output_dir.resolve()
    out.mkdir(parents=True,exist_ok=False)
    spec={
        'sources':{str(p.relative_to(ROOT)):digest(p) for p in (Path(__file__),CPP)},
        'input':str(INPUT.relative_to(ROOT)),'input_sha256':INPUT_SHA,'lengths':LENGTHS,
        'modulus':83,'max_plaintext_codes':30,'seed':SEED,
        'coefficient_menu':{'b1':[0,82],'b2':[0,82],'b3':[1,82]},
        'filters_per_body':83*83*82,'first_outputs_discarded':3,
        'model':'c[i]=a*p[i]+b1*c[i-1]+b2*c[i-2]+b3*c[i-3]+k mod83; a!=0; at most30 plaintext codes',
        'relaxation':'Each body may choose independent coefficients, scale, offset, initial state and arbitrary nonconsecutive codebook.',
        'criterion':'At least one filter must give at most30 residual values for every body; no surviving filter for any body excludes stated model.',
        'direction':'Full token-order reversal covered by b->(-b2/b3,-b1/b3,1/b3); do not quotient the forward coefficient menu.',
        'label_scope':'Canonical numeric labels; global invertible affine relabelings preserve support. Nonlinear relabelings not covered.',
        'caps':{'native_process_seconds':60,'stored_survivors_per_body':1024},
        'cap_policy':'Timeout or incomplete survivor record is UNKNOWN, never exclusion.',
        'controls':'Seed2026100503; exact tiny-field oracle P3/5/7, caps1/P-1, lengths9/25/47; all tiny-field reversal and affine identities; deBruijn(3,4) cap2; F83 plants b=(4,9,7), length144, supports26/30/31.',
        'compiler':str(COMPILER),'compiler_flags':['-std=c++17','-O2'],
        'ninth_read':False,'first_eight_reused':True,
        'interpretation':'Exact scoped necessary-condition screen, no language identification or complete decryption.'}
    save(out/'STARTED.json',spec)
    try:
        # Binary lives only in ignored scratch, sources are frozen above.
        binary_dir=ROOT/'scratch/third_order_feedback_native_v1'
        binary_dir.mkdir(exist_ok=False)
        kernel=binary_dir/'third_order_feedback.exe'
        build=subprocess.run([str(COMPILER),'-std=c++17','-O2',str(CPP),'-o',str(kernel)],
                             capture_output=True,text=True,timeout=60,check=True)
        save(out/'build.json',{'binary_sha256':digest(kernel),'stdout':build.stdout,'stderr':build.stderr})
        checked=controls(kernel)
        save(out/'controls.json',checked)
        # No actual input read OR hash before the exclusive STARTED and controls.
        blob=INPUT.read_bytes()
        if hashlib.sha256(blob).hexdigest()!=INPUT_SHA:raise ValueError('input digest mismatch')
        rows=json.loads(blob)['body_rows']
        if [len(c) for _,c in rows]!=LENGTHS or any(type(x)!=int or not 0<=x<83 for _,c in rows for x in c):
            raise ValueError('input schema mismatch')
        result,seconds=run(kernel,83,30,[c for _,c in rows])
        for (name,_),row in zip(rows,result):row['name']=name
        incomplete=any(row['survivors_truncated'] for row in result)
        status='UNKNOWN_RECORD_LIMIT' if incomplete else ('SCOPED_EXCLUSION' if any(row['accepted']==0 for row in result) else 'COMPATIBLE_NOT_DECODED')
        output={'status':status,'rows':result,'filters_tested':8*83*83*82,'seconds':seconds,
                'warning':'Rejection histogram records first31-distinct prefix lengths, not exact minimum final support.'}
        save(out/'result.json',output)
        save(out/'COMPLETION.json',{'status':status,'result_sha256':digest(out/'result.json'),
                                   'controls_sha256':digest(out/'controls.json'),'goal':'UNSOLVED'})
        print(json.dumps({'status':status,'filters_tested':output['filters_tested'],
                          'accepted_per_body':[r['accepted'] for r in result],'seconds':seconds}))
    except Exception as exc:
        save(out/'FAILURE.json',{'status':'UNKNOWN','error':type(exc).__name__,'detail':str(exc)})
        raise


if __name__=='__main__':
    main()
