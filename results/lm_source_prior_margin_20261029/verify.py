"""Independent card-position replay and source-coordinate audit."""
import itertools
from common import *
from language import read_books, mapped, build
from analysis import decision
from objective import SourcePrior
import classes170 as C

def physical(key,text):
    n=key['n'];reads=key['read'];assert len(set(reads))==key['a'];assert sorted(key['S'])==list(range(n));assert key['m']==2
    for a,pairs in enumerate(key['pairs']):
        assert len(pairs)==2;U=key['S'].copy()
        for x,y in pairs:assert 0<=x<n and 0<=y<n and x!=y;U[x],U[y]=U[y],U[x]
        assert U==key['actions'][a] and reads[a] not in [U[x] for x in reads]
    out=[]
    for row in text:
        positions=list(range(n));ct=[]
        for a in row:
            ct.append(positions.index(reads[a]));U=key['actions'][a];inv=[U.index(p) for p in range(n)];positions=[inv[p] for p in positions]
        out.append(ct)
    return out

def rehearsal():
    saved=json.loads((HIST/'generated/calibration/answer_170000102.json').read_text());packet=json.loads((HIST/'generated/calibration/input_170000102.json').read_text())
    assert physical(saved['key'],saved['plaintext'])==packet['ciphertext']
    bad=json.loads(json.dumps(saved['key']));bad['actions'][0][0]=-1
    try:physical(bad,saved['plaintext'])
    except (AssertionError,ValueError):pass
    else:raise AssertionError('bad-key branch did not reject')
    save('VERIFIER_REHEARSAL.json',dict(passed=True,branches=['historical_physical_replay','illegal_key_rejection']))

def main():
    clock('before_independent_verification');verify_seal();books=read_books();maps=load('MAPS.json')['maps'];lms={a:build(books,maps,a)[0] for a in (6,4)}
    margin=load('STAGE3_MARGIN.json') if (ROOT/'STAGE3_MARGIN.json').exists() else None
    count=characters=0;cases=[];max_lm_error=0.
    if margin:
        from experiment import nulltext
        for r in margin['cases']:
            x=load(f"generated/case_{r['id']}.json");p=x['params'];truth=x['truth'];key=x['key'];ct=x['ciphertext'];prior=SourcePrior(p);lm=lms[r['a']]
            assert physical(key,truth)==ct
            b=next(b for b in books if b['book']==r['source']['book']);s=mapped(b,maps,r['a']);natural=[s[at:at+L].tolist() for at,L in zip(r['source']['starts'],p['lengths'])]
            assert truth==(nulltext(natural,p,r['id']) if r['kind']=='null' else natural)
            assert math.isclose(prior.score_text(tuple(map(tuple,truth))),float(r['true_base']),abs_tol=1e-12)
            def canon(rows):
                names={};return [[names.setdefault(c,len(names)) for c in row] for row in rows]
            for alt in x['alternatives']:
                q=alt['plaintext'];assert physical(alt['key'],q)==ct;assert canon(q)!=canon(truth);assert canon(q)==[list(row) for row in C.canonical(q)]
                assert math.isclose(prior.score_text(tuple(map(tuple,q))),float(alt['base']),abs_tol=1e-12)
                error=abs(lm.anonymous(q)-alt['lm']);assert error<1e-10;max_lm_error=max(error,max_lm_error)
                count+=1;characters+=sum(map(len,q))
            count+=1;characters+=sum(map(len,truth));cases.append(r)
        for a in (6,4):
            actual=decision([r for r in cases if r['a']==a]);assert all(margin['summaries'][str(a)][k]==v for k,v in actual.items())
    # Scalar probability loop is independent of vectorized named scoring.
    scalar_checks=0
    for a,lm in lms.items():
        for row in ([i%a for i in range(137)],list(reversed(range(a)))):
            log=math.log(lm.p1[row[0]])+math.log(lm.p2[row[0],row[1]])
            for i in range(2,len(row)):log+=math.log(lm.p3[row[i-2],row[i-1],row[i]])
            assert abs(log-lm.named([row]))<1e-10;scalar_checks+=1
    save('VERIFICATION.json',dict(passed=True,independent_physical_witnesses=count,characters=characters,cases=len(cases),all_source_coordinates_exact=True,all_nulls_exact=True,all_base_scores_exact=True,max_lm_replay_error=max_lm_error,scalar_kn_checks=scalar_checks,seals_unchanged=True,checkpoint=clock('independent_verification_checkpoint')))
    print(json.dumps(load('VERIFICATION.json')))
if __name__=='__main__':main()
