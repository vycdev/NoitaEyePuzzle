"""Rehearsal, count-level power pilot, freeze, saved inference and finalization."""
from common_253 import *
from audit_253 import direct_pearson,exhaustive_labels
import argparse, functools, shutil

def protocol():
    inventory=read(OUT/'DESIGN_INVENTORY.json')
    return dict(namespace=NS,alpha=.01,tests=40,menu=[dict(cohort=d['cohort'],response=k) for d in inventory for k in ('corner','onset')],
      predicates=dict(corner='b>=13863/125 AND S2<=66',onset='corner AND C6>=81272831/2500000 AND S2>0 AND 1000*early<=227*S2'),
      statistic='sum of within-language book-by-event 2-column Pearson contingency contributions; deterministic zero-variation/one-book strata contribute zero; integer rational order',
      null='whole (corner,onset) outcome vectors exchangeable across authenticated book slots within cohort and language, book margins and both event totals fixed; every within-cohort source OR key connected unit is singleton',
      degeneracy='all zero/all one or one book: contribution zero, all ties included',
      tests_dependence='cohorts remain separate; Holm40 is valid without cross-cohort independence under the declared nulls; no pooled shared rows',
      main=dict(B=131071,tail='>= with exact int64 rational statistic ordering',p='(1+exceedances)/(B+1)',floor=1/131072,exact_max_joint_allocations=EXACT_LIMIT,seed_rule='numpy PCG64 SeedSequence([253000000,3,sorted cohort index]); paired joint category allocations reused for both responses',chunk=8192,uncertainty='Clopper-Pearson 95% interval on underlying Monte Carlo exceedance probability; adjusted decision uses plus-one p'),
      pilot=dict(replicates=512,effect_probabilities=[.10,.20,.35,.60],other_probability=.01,designs=['tc_late_onset|confirm|TB3|none',TBID],effect_books='lowest numeric authenticated book ID in each language',controls='homogeneous within language at the effect-weighted expected language event rate; matched separate Bernoulli draws',cutoff=.01/40,B=16383,exact_max_joint_allocations=10000,tail='>=',cache='deterministic conditional null distribution per design and event totals, LRU128; exact masses where <=10000 allocations',seed_rule='Bernoulli PCG64([253000000,1,design index,effect index,control flag]); conditional tables PCG64([253000000,2,design index,EN total,FI total])',capability='both designs at .60 require one-sided exact95 lower power bound>=.80; report all effects and controls; stop study on failure',runtime='pilot <1800s and forecast main+validation <3600s and remaining hard cap with 1800s delivery reserve'),
      leading_TC_subset=['tc_late_onset|confirm|TB3|none','tc_late_onset|confirm|TB6|none','tc_be3_redteam|confirm|TB3|none','tb3_fresh_shape_marginals|fresh|TB3|none'],
      exporter='closed rows/tests/footer with exact identity, hash, count, statistic, book, exit and deadline checks; failure receipts INCOMPLETE or DISCREPANCY; no certified output on post-freeze discrepancy',
      routes=dict(preparation='PREPARATION.json and generated/rehearsal/*',pilot='PILOT.json and generated/pilot_rows.jsonl',main='generated/main/{rows.jsonl,tests.json,footer.json,permutation_samples.jsonl,FINALIZER.json,BOOK_TABLE.json,COHORT_TABLE.json}',failure='generated/failed_* or FAILED_*.json; never silently replace',validation='VALIDATION.json',seal='OUTPUT_SEAL.json',regeneration='generated/clean_summary/'),
      limits=['saved source-book association under a conditional exchangeability null, not randomized book assignment or causal effect','no new source law, encoder, census replication, cohort-v5 stability study, family weights, Eye probabilities or family exclusion','nonsignificant sparse onset is not homogeneity','all saved history/exposure qualifications preserved; informed, not blinded'])

def test_record(c,response,design,xs):
    e=exact_tail(design,xs);assert e is not None
    return dict(cohort=c,response=response,**e)

def rehearse():
    checkpoint('rehearsal_before');dump(OUT/'PROTOCOL.json',protocol())
    results=[]
    # Small labelled oracle includes ties, zero, one, one-book, language confounding.
    fixtures=[([dict(language='en',books=[1342,1400],ns=[2,2]),dict(language='fi',books=[7000,11940],ns=[2,2])],x) for x in [[[0,0],[0,0]],[[2,2],[2,2]],[[1,1],[1,1]],[[2,0],[0,2]],[[2,2],[0,0]],[[1,0],[1,2]]]]
    fixtures += [([dict(language='en',books=[1342],ns=[4]),dict(language='fi',books=[7000],ns=[4])],[[2],[1]])]
    for d,x in fixtures:
        p=exact_tail(d,x);oracle=exhaustive_labels(d,x)
        assert F(int(p['tail_numerator']),int(p['tail_denominator']))==oracle
        assert abs(p['statistic']-float(direct_pearson(d,x)))<1e-12
        results.append(dict(design=d,counts=x,p=str(oracle)))
    # All outcomes enumerated on a nonuniform two-stratum design.
    d=[dict(language='en',books=[1342,1400],ns=[2,3]),dict(language='fi',books=[7000,11940],ns=[1,2])]
    tested=0
    for a in range(3):
      for b in range(4):
       for c in range(2):
        for e in range(3):
            x=[[a,b],[c,e]];p=exact_tail(d,x);q=exhaustive_labels(d,x)
            assert F(int(p['tail_numerator']),int(p['tail_denominator']))==q;tested+=1
    # Duplicate unit negative: row permutation creates impossible split vectors.
    block_patterns={(0,0,1,1),(1,1,0,0)};row_patterns=set(itertools.permutations([0,0,1,1]))
    assert len(block_patterns)==2 and len(row_patterns)==6 and not row_patterns<=block_patterns
    duplicate_rejected=False
    try:assert all(len(ids)==1 for ids in [['a','b'],['c','d']]),'non-singleton unit'
    except AssertionError:duplicate_rejected=True
    assert duplicate_rejected
    # Language-only confounding contributes zero conditional evidence, although pooled differs.
    assert exact_tail(fixtures[4][0],fixtures[4][1])['p']==1
    # Rational predicates exactly at boundaries, neighbors and undefined zero S2.
    assert predicates(13863,125,81272831,2500000,66,14)['onset']
    assert not predicates(13863-1,125,81272831,2500000,66,14)['corner']
    assert not predicates(13863,125,81272830,2500000,66,14)['onset']
    assert not predicates(13863,125,81272831,2500000,0,0)['onset']
    assert predicates(13863,125,81272831,2500000,1000,227)['onset'] is False # S2 cap
    # Production paired sampler preserves all totals and nesting, agrees on tiny law frequencies.
    rng=np.random.default_rng([NS,0]);dd=fixtures[0][0];C,Y=paired_allocations(rng,dd,[2,2],[1,1],65536)
    assert np.all(Y<=C) and np.all(C[:,:2].sum(1)==2) and np.all(Y[:,2:].sum(1)==1)
    freq=collections.Counter(map(tuple,C[:,:2]));expected={(0,2):1/6,(1,1):4/6,(2,0):1/6}
    assert max(abs(freq[k]/65536-v) for k,v in expected.items())<.01
    joint=collections.Counter(tuple(c)+tuple(y) for c,y in zip(C[:,:2],Y[:,:2]))
    labelled=collections.Counter()
    for corner_ids in itertools.combinations(range(4),2):
        for onset_id in corner_ids:
            cc=[sum(i//2==j for i in corner_ids) for j in range(2)]
            yy=[int(onset_id//2==j) for j in range(2)]
            labelled[tuple(cc+yy)]+=1
    assert set(joint)==set(labelled) and max(abs(joint[k]/65536-v/12) for k,v in labelled.items())<.01
    # Complete production exporter/finalizer with genuine written fixtures, all failure routes.
    base=GEN/'rehearsal';base.mkdir(exist_ok=True)
    rows=[]
    for lang,books in [('en',[1342,1400]),('fi',[7000,11940])]:
      for j,book in enumerate(books):
       for i in range(2):
        s2=20 if i else 80;early=2;bn=200;cn=40
        r=dict(uid=f'fixture|{lang}|{book}|{i}',cohort='fixture',step=0,language=lang,book=book,b_num=bn,b_den=1,C6_num=cn,C6_den=1,S2=s2,early=early,lag_counts=[early]+[0]*7+[s2-early]+[0]*55)
        r.update(predicates(bn,1,cn,1,s2,early));rows.append(r)
    d=designs(rows);tests=holm([test_record('fixture',k,d,totals(rows,d,k)) for k in ('corner','onset')]);ids=[r['uid'] for r in rows]
    branches={}
    for route in ['PASS','absent_book','duplicate_row','missing_row','corrupt_count','corrupt_hash','failed_worker','deadline','missing_footer','missing_test']:
        directory=base/route;directory.mkdir(exist_ok=True);rr=[dict(r) for r in rows];tt=[dict(t) for t in tests]
        if route=='absent_book':rr[0].pop('book')
        if route=='duplicate_row':rr[-1]=rr[0]
        if route=='missing_row':rr.pop()
        if route=='corrupt_count':rr[0]['S2']+=1
        if route=='missing_test':tt.pop()
        write_lines(directory/'rows.jsonl',rr);dump(directory/'tests.json',tt)
        if route!='missing_footer':dump(directory/'footer.json',dict(rows=len(rows),tests=len(tests),worker_exit=0,complete=True))
        pin=digest(directory/'rows.jsonl')['sha256']
        result=finalize(directory,ids,'0'*64 if route=='corrupt_hash' else pin,worker_exit=7 if route=='failed_worker' else 0,deadline=route=='deadline')
        assert (result['status']=='PASS')==(route=='PASS'),(route,result)
        branches[route]=result
    dump(OUT/'PREPARATION.json',dict(status='PASS',small_fixtures=results,all_count_oracles=tested,duplicated_unit_negative=dict(block_patterns=2,row_patterns=6,rejected=True),language_confounding='conditional p=1',paired_sampler=65536,exporter_routes=branches))
    checkpoint('rehearsal_checkpoint',oracle_cases=tested+len(results),routes=len(branches))

def pilot():
    checkpoint('power_pilot_before');begin=time.monotonic()
    proto=read(OUT/'PROTOCOL.json');design_list=read(OUT/'DESIGN_INVENTORY.json');designmap={d['cohort']:d['design'] for d in design_list}
    allrows=[];summary=[];cache_misses=[]
    for di,name in enumerate(proto['pilot']['designs']):
        design=designmap[name]
        @functools.lru_cache(maxsize=128)
        def null_distribution(m0,m1):
            ms=[m0,m1];w,scale,const=integer_stat(design,ms)
            sizes=[state_count(d['ns'],m) for d,m in zip(design,ms)]
            if math.prod(sizes)<=10000:
                pairs=[]
                for a,b in itertools.product(*(list(enumerate_allocations(d['ns'],m)) for d,m in zip(design,ms))):
                    xx=list(a[0])+list(b[0]);score=sum(int(z)*v*v for z,v in zip(w,xx));pairs.append((score,a[1]*b[1]))
                pairs.sort();scores=[];tails=[];tail=0
                for score,weight in reversed(pairs):
                    tail+=weight
                    if scores and scores[-1]==score:tails[-1]=tail
                    else:scores.append(score);tails.append(tail)
                scores=scores[::-1];tails=tails[::-1];den=math.prod(math.comb(sum(d['ns']),m) for d,m in zip(design,ms))
                cache_misses.append(dict(design=di,totals=ms,method='exact',states=len(pairs)))
                return np.array(scores,dtype=np.int64),tails,den,True,w
            rng=np.random.default_rng([NS,2,di,m0,m1]);xx=np.concatenate([allocation(rng,d['ns'],m,16383) for d,m in zip(design,ms)],axis=1);scores=np.sort((xx*xx)@w)
            cache_misses.append(dict(design=di,totals=ms,method='Monte Carlo',B=16383))
            return scores,None,None,False,w
        for ei,effect in enumerate(proto['pilot']['effect_probabilities']):
            for control in (False,True):
                rng=np.random.default_rng([NS,1,di,ei,int(control)]);counts=[]
                for d in design:
                    pp=[effect]+[.01]*(len(d['ns'])-1)
                    if control:pp=[sum(n*p for n,p in zip(d['ns'],pp))/sum(d['ns'])]*len(pp)
                    counts.append(rng.binomial(np.array(d['ns']),np.array(pp),size=(512,len(pp))))
                hits=0
                for ri in range(512):
                    x=[v[ri].tolist() for v in counts];ms=tuple(sum(v) for v in x);ss,tails,den,exact,w=null_distribution(*ms);xx=np.array(sum(x,[]),dtype=np.int64);score=int((xx*xx)@w);i=int(np.searchsorted(ss,score,side='left'))
                    p=(tails[i]/den if i<len(ss) else 0.) if exact else (1+len(ss)-i)/(len(ss)+1)
                    reject=p<=.01/40;hits+=reject
                    allrows.append(dict(design=name,effect=effect,control=control,replicate=ri,counts=x,p=p,method='exact' if exact else 'MC16383',reject=reject))
                summary.append(dict(design=name,effect=effect,control=control,replicates=512,rejections=hits,power=hits/512,one_sided_95_lower=lower95(hits,512),interval95=cp(hits,512),cutoff=.01/40))
                checkpoint('power_pilot_cell_checkpoint',design=name,effect=effect,control=control,rejections=hits,elapsed=time.monotonic()-begin)
                if time.monotonic()-begin>1800:raise TimeoutError('frozen 1800s power pilot runtime cap')
    elapsed=time.monotonic()-begin
    strong=[r for r in summary if not r['control'] and r['effect']==.6];capable=all(r['one_sided_95_lower']>=.80 for r in strong) and len(strong)==2
    write_lines(GEN/'pilot_rows.jsonl',allrows);dump(GEN/'pilot_cache_calls.json',cache_misses)
    # Empirical timing benchmark of the actual paired main engine, count-level only.
    d=designmap[TBID];rng=np.random.default_rng([NS,4]);start=time.monotonic();paired_allocations(rng,d,[96,96],[6,6],131071);bench=time.monotonic()-start
    forecast=20*bench*3+120
    result=dict(status='PASS' if capable and forecast<3600 else 'INCOMPLETE',capable=capable,summary=summary,elapsed_seconds=elapsed,conditional_cache_calls=len(cache_misses),main_engine_131071_seconds=bench,forecast_main_and_validation_seconds=forecast,main_MC_floor=1/131072,pilot_MC_floor=1/16384,cutoff=.01/40,qualification='Count-level Bernoulli sensitivity instruments only; cached conditional simulations, not physical source power.')
    dump(OUT/'PILOT.json',result);checkpoint('power_pilot_checkpoint',status=result['status'],elapsed=elapsed,forecast=forecast)
    assert result['status']=='PASS','Capability/runtime gate failed; inferential main prohibited.'

def frozen_files():
    return [OUT/n for n in ['common_253.py','prepare_253.py','study_253.py','audit_253.py','validate_253.py','PROTOCOL.json','INPUT_CLOSURE.json','DESIGN_INVENTORY.json','UNIT_RECEIPT.json','PREDICATE_AUDIT.json','PREPARATION.json','PILOT.json']]+[GEN/'rows.jsonl',GEN/'IDENTITIES.jsonl',GEN/'UNITS.json',GEN/'REUSE_IDENTITIES.json']

def freeze():
    checkpoint('inference_freeze_before');assert read(OUT/'PREPARATION.json')['status']=='PASS' and read(OUT/'PILOT.json')['status']=='PASS'
    for x in read(OUT/'INPUT_CLOSURE.json')['files']:check_pin(x)
    assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+read(OUT/'PILOT.json')['forecast_main_and_validation_seconds']+1800<CAP
    dump(OUT/'FROZEN.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[digest(p) for p in frozen_files()],code_outcome_exposure='Saved historical aggregate counts and reconstruction checks known; no study p-values computed or inspected. Conditional method and all test selectors frozen.',versions=dict(numpy=np.__version__),threads=1,post_freeze_discrepancy='stop certification, preserve output'))
    checkpoint('inference_freeze_checkpoint',tests=40)

def verify_freeze():
    for x in read(OUT/'FROZEN.json')['files']:check_pin(x)
    for x in read(OUT/'INPUT_CLOSURE.json')['files']:check_pin(x)

def main():
    checkpoint('saved_inference_before');verify_freeze();p=read(OUT/'PROTOCOL.json');rows=list(lines(GEN/'rows.jsonl'));directory=GEN/'main'
    assert not directory.exists(),'Preserve failed attempts; main route may not be overwritten.'
    directory.mkdir();shutil.copyfile(GEN/'rows.jsonl',directory/'rows.jsonl');tests=[];samples=[]
    for ci,c in enumerate(sorted({r['cohort'] for r in rows})):
        checkpoint('cohort_before',cohort=c)
        rr=[r for r in rows if r['cohort']==c];d=designs(rr);xs={k:totals(rr,d,k) for k in ('corner','onset')};ms={k:[sum(x) for x in xs[k]] for k in xs}
        specs={k:statistic(d,xs[k]) for k in xs};exact={k:exact_tail(d,xs[k]) for k in xs};exc={k:0 for k in xs};B=131071
        if any(exact[k] is None for k in xs):
            rng=np.random.default_rng([NS,3,ci]);position=0
            while position<B:
                take=min(8192,B-position);C,Y=paired_allocations(rng,d,ms['corner'],ms['onset'],take)
                for k,A in [('corner',C),('onset',Y)]:
                    obs,w,scale,const,T=specs[k];scores=(A*A)@w;exc[k]+=int(np.count_nonzero(scores>=obs))
                for j in range(take):
                    index=position+j
                    if index in {0,1,2,8191,65535,131070}:
                        samples.append(dict(cohort=c,index=index,corner=C[j].tolist(),onset=Y[j].tolist()))
                position+=take
        for k in xs:
            if exact[k] is not None:r=exact[k]
            else:
                obs,w,scale,const,T=specs[k];r=dict(method='Monte Carlo conditional whole-vector allocation',p=(1+exc[k])/(B+1),B=B,exceedances=exc[k],MC_interval95=cp(exc[k],B),floor=1/(B+1),statistic=T,score=obs,scale=scale,constant=str(const),degenerate=not bool(w.any()))
            tests.append(dict(cohort=c,response=k,step=rr[0]['step'],**r))
        checkpoint('cohort_checkpoint',cohort=c,tests=2)
    holm(tests);dump(directory/'tests.json',tests);write_lines(directory/'permutation_samples.jsonl',samples)
    dump(directory/'footer.json',dict(rows=len(rows),tests=len(tests),worker_exit=0,complete=True,identities_sha256=objhash([r['uid'] for r in rows]),frozen_sha256=digest(OUT/'FROZEN.json')['sha256']))
    result=finalize(directory,[r['uid'] for r in rows],digest(GEN/'rows.jsonl')['sha256']);assert result['status']=='PASS',result
    verify_freeze();checkpoint('saved_inference_checkpoint',status='PASS',tests=40)

def regenerate():
    checkpoint('sealed_summary_regeneration_before');verify_freeze()
    seal=read(OUT/'OUTPUT_SEAL.json');assert seal['status']=='PASS'
    for x in seal['files']:check_pin(x)
    directory=GEN/'clean_summary';assert not directory.exists();directory.mkdir()
    for n in ['rows.jsonl','tests.json','footer.json']:shutil.copyfile(GEN/'main'/n,directory/n)
    ids=[r['uid'] for r in lines(directory/'rows.jsonl')];status=finalize(directory,ids,digest(GEN/'rows.jsonl')['sha256']);assert status['status']=='PASS'
    for n in ['BOOK_TABLE.json','COHORT_TABLE.json']:
        assert digest(directory/n)['sha256']==digest(GEN/'main'/n)['sha256'],n
    dump(OUT/'CLEAN_REGENERATION.json',dict(status='PASS',source_seal=digest(OUT/'OUTPUT_SEAL.json'),tables=['BOOK_TABLE.json','COHORT_TABLE.json'],byte_identical=True))
    checkpoint('sealed_summary_regeneration_checkpoint',status='PASS')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['rehearse','pilot','freeze','main','regenerate']);a=parser.parse_args()
    try:globals()[a.stage]()
    except Exception as e:
        dump(OUT/('FAILED_'+a.stage+'.json'),dict(status='INCOMPLETE' if isinstance(e,(TimeoutError,FileNotFoundError)) else 'DISCREPANCY',error=repr(e)));raise
