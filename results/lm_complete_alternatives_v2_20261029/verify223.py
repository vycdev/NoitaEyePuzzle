"""Independent card positions, scalar trie score, factor count, coordinate audit."""
import collections,itertools
from common223 import *
from model223 import *
from language223 import read_books,build,mapped
from bridge223 import certify
from analysis223 import generator_pass,decision,bits,line_fit

def scalar_score(lm,rows):
    terms=[];seen=set()
    for row in rows:
        for t,x in enumerate(row):
            prefix=tuple(row[:t+1])
            if prefix in seen:continue
            seen.add(prefix);terms.append(row[max(0,t-2):t+1])
    values=[]
    for perm in itertools.permutations(range(lm.a)):
        score=0
        for term in terms:
            xs=tuple(perm[x] for x in term);score+=float(lm.logs[len(xs)-1][xs])
        values.append(score)
    mx=max(values);return mx+math.log(sum(math.exp(x-mx) for x in values)/len(values))

def rehearsal(lms):
    x=load('generated/rehearsal_fixture.json');p=x['params'];key=x['key'];pt=x['truth'];ct=x['ciphertext'];assert physical(key,pt)==ct
    assert abs(scalar_score(lms[4],pt)-certify(key,pt,ct,x['raw'],lms[4])[2])<1e-10
    counts=collections.Counter();pairs=list(itertools.combinations(range(11),2))
    for p1,p2 in itertools.product(pairs,repeat=2):
        v=list(range(11))
        for a,b in (p1,p2):v[a],v[b]=v[b],v[a]
        counts[tuple(v)]+=1
    assert len(counts)==1321 and sum(counts.values())==3025
    for v,n in counts.items():
        support=sum(i!=x for i,x in enumerate(v));assert n==({0:55,3:3,4:2}[support])
    save('VERIFIER_REHEARSAL.json',dict(passed=True,finite_two_factor_permutations=len(counts),ordered_pair_representations=sum(counts.values()),physical_fixture=True,scalar_score_branch=True))

def main():
    clock('before_independent_verification');verify_seal();books=read_books();maps=load('MAPS.json')['maps'];lms={a:build(books,maps,a)[0] for a in (4,6)}
    cases=[]
    if (ROOT/'STAGE2_GENERATOR.json').exists():cases+=load('STAGE2_GENERATOR.json')['cases']
    if (ROOT/'STAGE3_MARGIN.json').exists():cases+=load('STAGE3_MARGIN.json')['cases']
    if (ROOT/'STAGE4_BITS_SCALING.json').exists():cases+=load('STAGE4_BITS_SCALING.json')['cases']
    total_witnesses=characters=0;maxerr=0;actual=[]
    from natural223 import nulltext
    for c in cases:
        x=load(f"generated/case_{c['id']}.json");pt=x['truth'];ct=x['ciphertext'];key=x['key'];p=x['params'];lm=lms[c['a']]
        rows,verification,score=certify(key,pt,ct,x['raw'],lm)
        assert verification==c['verification'] and rows==x['alternatives'] and score==c['true_lm']
        err=abs(scalar_score(lm,pt)-score);assert err<1e-10;maxerr=max(maxerr,err)
        b=next(b for b in books if b['book']==c['source']['book']);s=mapped(b,maps,c['a']);natural=[s[start:start+L].tolist() for start,L in zip(c['source']['starts'],p['lengths'])]
        assert pt==(nulltext(natural,p,c['id']) if c['kind']=='null' else natural)
        total_witnesses+=verification['physical_witnesses'];characters+=verification['characters'];actual.append(c)
    if (ROOT/'STAGE2_GENERATOR.json').exists():
        g=load('STAGE2_GENERATOR.json');calc=generator_pass([c for c in actual if c['kind']=='pilot_generator']);assert all(g[k]==v for k,v in calc.items())
    if (ROOT/'STAGE2_POWER.json').exists():
        from natural223 import Source
        source=Source(books,maps);rows=load('generated/power_pairs.json')
        for r in rows:
            p,pt,meta=source.natural(r['a'],r['id']);q=nulltext(pt,p,r['id']);err=abs((scalar_score(lms[r['a']],pt)-scalar_score(lms[r['a']],q))-r['llr_nats']);assert err<1e-10;maxerr=max(maxerr,err)
        pw=load('STAGE2_POWER.json');assert pw['passed']==(pw['scores']['4']['wins']>=52)
        for a in (4,6):assert pw['scores'][str(a)]['wins']==sum(r['llr_nats']>1e-10 for r in rows if r['a']==a)
    if (ROOT/'STAGE3_MARGIN.json').exists():
        m=load('STAGE3_MARGIN.json')
        for a in (4,6):assert m['summaries'][str(a)]==decision([c for c in actual if c['a']==a and c['kind'] in ('plant','null')])
    save('VERIFICATION.json',dict(passed=True,cases=len(cases),independent_physical_witnesses=total_witnesses,characters=characters,max_scalar_LM_error=maxerr,full_ciphertexts=True,source_coordinates_exact=True,seals_unchanged=True,checkpoint=clock('verification_checkpoint')))
    print(json.dumps(load('VERIFICATION.json')),flush=True)
if __name__=='__main__':main()
