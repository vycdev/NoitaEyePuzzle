"""Step223 frozen orchestration. Binding stops precede margin generation."""
import argparse,collections,itertools,statistics,sys,subprocess
import numpy as np
from common223 import *
from language223 import read_books,rank_maps,mapped,build,KN,tree_terms,tree_named,tree_anonymous
from model223 import *
from natural223 import Source,makekey,nulltext
from bridge223 import generate,certify,contest
from analysis223 import *


def rehearse(lms):
    clock('before_rehearsal')
    assert metrics(0,[-1])['strict_first'];assert metrics(0,[1])['rank']==2
    assert metrics(0,[0])['tied_wrong']==1 and not metrics(0,[0])['strict_first']
    assert metrics(0,[])['rank'] is None
    cases=[dict(id=i,a=4,kind='plant' if i<8 else 'null',wrong_classes=16,plus=metrics(0,[-1] if i<8 else [1])) for i in range(12)]
    assert decision(cases)['passed'];assert not decision(cases[:-1])['passed']
    bad=json.loads(json.dumps(cases));bad[0]['plus']=metrics(0,[0]);bad[1]['plus']=metrics(0,[0]);assert not decision(bad)['passed']
    bad=json.loads(json.dumps(cases));
    for c in bad[8:]:c['plus']=metrics(0,[-1])
    assert not decision(bad)['passed']
    bad=json.loads(json.dumps(cases));
    for c in bad[:8]:c['plus']=metrics(0,[])
    assert decision(bad)['median_plant_margin_nats'] is None
    assert uniform_floor([16]*8)<.01 and uniform_floor([64]*8)<.01
    assert not bits([]);assert bits([dict(hamming=2,hamming_bin='2',gap_nats=-1)])['2']['pooled_bits_per_differing_token']<0
    assert line_fit([])['slope'] is None
    assert line_fit([dict(characters=x,margin_nats=2*x+1) for x in (10,20,40)])['slope']==2
    gg=[dict(a=a,wrong_classes=16,generator_seconds=1,total_seconds=1) for a in (4,6) for _ in range(4)]
    assert generator_pass(gg)['passed'];gg[0]['wrong_classes']=0;gg[1]['wrong_classes']=0;assert not generator_pass(gg)['passed']
    # Exact scalar naming average and trie accounting, including fork histories.
    for a,lm in lms.items():
        rows=[[0,1,2,0,1],[0,1,3,1,0],[0,1,3,2,0]]
        terms=tree_terms(rows);assert len(terms)==10
        scores=[tree_named(lm,[[perm[x] for x in r] for r in rows]) for perm in itertools.permutations(range(a))]
        mx=max(scores);expected=mx+math.log(sum(math.exp(x-mx) for x in scores)/math.factorial(a))
        assert abs(expected-tree_anonymous(lm,rows))<1e-10
        assert abs(tree_anonymous(lm,rows)-tree_anonymous(lm,[[a-1-x for x in r] for r in rows]))<1e-10
        named=lm.named([rows[0]])
        named+=sum(float(lm.logs[2][tuple(rows[1][t-2:t+1])]) for t in range(2,5))
        named+=sum(float(lm.logs[2][tuple(rows[2][t-2:t+1])]) for t in range(3,5))
        assert abs(named-tree_named(lm,rows))<1e-10
    # Saved142/170 fixture: shortened only for fast branch rehearsal, not fresh223.
    p=old.params(11,4);packet,answer=old.plant(p,170000102);key=answer['key'];pt=[r[:6] for r in answer['plaintext']]
    ct,raw=generate(key,pt,-1,4,cap=2,maxproposals=20000,purpose='fixture')
    rows,verification,score=certify(key,pt,ct,raw,lms[4]);assert len(rows)>=1
    ct2,raw2=generate(key,pt,-1,4,cap=2,maxproposals=raw['proposals'],purpose='fixture')
    assert {k:v for k,v in raw.items() if k not in ('seconds','bridge_seconds')}=={k:v for k,v in raw2.items() if k not in ('seconds','bridge_seconds')}
    certify(key,pt,ct2,raw2,lms[4])
    illegal=json.loads(json.dumps(key));illegal['actions'][0][0]=-1
    try:physical(illegal,pt)
    except (AssertionError,ValueError):pass
    else:raise AssertionError('invalid key accepted')
    save('generated/rehearsal_fixture.json',dict(params=p,key=key,truth=pt,ciphertext=ct,raw=raw,analysis=rows))
    from finalize223 import summarize,report
    gp=dict(passed=True,productive_plants={'4':4,'6':4});gf=dict(passed=False,productive_plants={'4':4,'6':0})
    pp=dict(passed=True,scores={'4':dict(wins=60),'6':dict(wins=55)});pf=dict(passed=False,scores={'4':dict(wins=40),'6':dict(wins=55)})
    mm=dict(cases=cases+[dict(c,a=6) for c in cases],summaries={str(a):decision(cases) for a in (4,6)})
    variants=[summarize(dict(passed=False)),summarize(dict(passed=True)),summarize(dict(passed=True),gf),summarize(dict(passed=True),gp),summarize(dict(passed=True),gp,pf),summarize(dict(passed=True),gp,pp),summarize(dict(passed=True),gp,pp,mm,dict(fits=[]))]
    mm_bad=json.loads(json.dumps(mm));mm_bad['summaries']['4']['passed']=False;variants.append(summarize(dict(passed=True),gp,pp,mm_bad))
    for i,v in enumerate(variants):save(f'generated/rehearsal_summary_{i}.json',v);(ROOT/f'generated/rehearsal_report_{i}.md').write_text(report(v))
    assert variants[2]['status']=='GENERATOR_PILOT_STOP' and variants[4]['status']=='POWER_PILOT_STOP'
    from verify223 import rehearsal as verifier_rehearsal
    verifier_rehearsal(lms)
    save('REHEARSAL.json',dict(passed=True,branches=['precheck_stop','generator_stop','power_stop','missing_stage','margin_pass','margin_fail','empty_competitor','all_tie','missing_case','null_failure','signed_bits','empty_bits','linear_scaling','all_namings','tree_prefix_once','fork_history_retained','global_relabelling_invariance','complete_generator_fixture','independent_physical_replay','illegal_key_rejection','receipt_and_finalizer_render'],fixture_wrong_classes=len(rows),fixture_verification=verification,checkpoint=clock('rehearsal_checkpoint')))

def prepare():
    clock('before_stage1');assert load('STAGE0_PRECHECK.json')['passed']
    books=read_books();maps,ranks=rank_maps(books);lms={a:build(books,maps,a)[0] for a in (4,6)}
    rehearse(lms)
    save('MAPS.json',dict(maps=maps,ranks=ranks,rule='Byte-exact212 training-only frequency rank moduloA; equal book weight within language; Unicode ties.'))
    for a,lm in lms.items():np.savez(ROOT/f'generated/lm{a}.npz',p1=lm.p1,p2=lm.p2,p3=lm.p3)
    protocol=dict(namespace=NS,scope='Synthetic only; no Eye body read/hash/score/fit; owned explicit allowlist.',A=dict(primary=4,secondary=6),precheck='Exact212 A4 heldout order3, A6 anonymous51of64, productiveA4rank3.',source='Same212 books, normalization, maps, training quotas and KN discount0.75. Nine unedited heldout windows fromEN1342/FI36190; exactly conditioned opening tree; no motif/source prior. N11,m2, lengths13,14,16,13,18,16,16,16,15;137 body tokens. Same142 key law f=max(5,A).',baseline='Every complete-consistent class0; all other classes excluded.',plus='Tree-trie order3 KN likelihood, each shared opening transition once. Each fork/suffix uses its own full preceding row history (last2tokens); only body starts reset. Uniform naming logmeanexp over allA! global permutations; no selected naming or extra key weight. No additional tree-distinctness rejection normalizer.',generator='Simultaneous2or3 distinct factor slots, each changed to another unordered pair; equal2/3probability. Candidate based on truth withprob1/8, otherwise current. Accept iff legal and complete; allow same-class moves. All2transposition factors remain legal; supplied S/read/deck fixed. No score use, no action-menu census, no single-factor fallback. Earliest distinct classes, at most64; retain at most64 distinct physical witnesses per class. Namespace223 seeds via SHA256; C++mt19937_64 modulo draws. 238native seconds/case, at most1e12proposals; early target stop.',generator_choice_reason='Direct repair for212 isolated single-factor roots; paired/triple changes can cross incomplete intermediates without building a full SAT state table. This is a local reachability pilot, not an exhaustive neighbourhood census.',pilot_generator='Before power,4freshA4 tags223000000..003 and4freshA6 tags223001000..003; balancedEN/FI. Each target16verified wrong global classes within240seconds; pass at least3of4perA. Failure stops all later fresh stages, no retuning.',pilot_power='Only after generator pass.64fresh natural nine-body packets perA, balancedEN/FI, tags223010000+i+1000*(A==6). Pair with unigram/opening-tree preserving after-fork shuffle. Score tree conditioned anonymous order3. A4binding>=52of64 strictwins; A6descriptive. Failure stops stage3. No longer fallback.',margin='Only after both pilots. A4primary8plants tags223020000..007,4matchednulls223020100..103; A6descriptive8+4 tags223021000..007/223021100..103. Paired keys. Null shuffles each suffix strictly after last shared fork, retaining each body unigram and exact tree. Target64wrongclasses/case; all cases retained without resampling.',metrics='Rank1+strictlyhigher wrongclasses, ties separately with1e-10nats tolerance; strictfirst only nonempty contest and beats all bytol. Margin truth-bestwrong; fraction strictlybeaten. Global-label-minimized Hamming bins1,2,4,8,16+; retain3,5-7,9-15too. Signed LLR/ differingtoken inbits andnats; pooled andmedian rates. Baseline all0ties. Observed physical witnesses and exact factorization multiplicities give certified lowerbounds only, no posterior keymass.',success='A4>=7of8strictfirst, all8finite margins andmedian>1e-10nats, null strictfirst<=2of4. A6same descriptive calculation; no recoverygate or Eyesauthorization. Conditional independent uniform rank reference from actual classcounts; target64gives P>=7first='+str(uniform_floor([64]*8))+';16competitorsgives'+str(uniform_floor([16]*8))+'. Confirm actual pilot classcount reference and seal before margin draws.',scaling='Afterstage3,2freshA4naturalplants tags223030000,001 balancedEN/FI. Draw2xprofile, same key, truncate to0.5x/1x/2x rounded bodylengths with fixed openingtree. Run same sampler eachscale with independent deterministic seeds223030100+10*i+j;64target,238s. Fit OLS margin against totalbodycharacters byplant andpooled. Sampled localcompetitor sets may vary bylength. No98%characteraccuracy mapping; any projection mustbe labelled extrapolation.',resources=dict(workers=1,threads=1,cap_awake_seconds=12600,reserve_closeout=600),checkpoint=clock('stage1_checkpoint'))
    save('PROTOCOL.json',protocol)
    files=['common223.py','model142.py','model223.py','language223.py','natural223.py','generator223.cpp','bridge223.py','analysis223.py','experiment223.py','finalize223.py','verify223.py','PROTOCOL.json','BOOK_PINS.json','MAPS.json','ACCESS_ALLOWLIST.json','precheck223.py','generated/generator223','generated/lm4.npz','generated/lm6.npz']
    files += [str(p.relative_to(ROOT)) for p in sorted((ROOT/'legacy212').glob('*.py'))]
    save('SEAL.json',dict(fresh223_draws_before_seal=0,files=[dict(path=f,sha256=digest(ROOT/f)) for f in files],checkpoint=clock('sealed_before_fresh_draws')))
    print('SEALED',digest(ROOT/'PROTOCOL.json'),flush=True)

def models():
    verify_seal();books=read_books();maps=load('MAPS.json')['maps'];return Source(books,maps),{a:build(books,maps,a)[0] for a in (4,6)}

def generator_pilot():
    clock('before_stage2a');source,lms=models();cases=[]
    for a in (4,6):
        for i in range(4):
            tag=NS+(1000 if a==6 else 0)+i;p,pt,meta=source.natural(a,tag);key=makekey(p,tag)
            c,rows=contest(p,pt,key,meta,lms[a],tag,'pilot_generator',target=16);cases.append(c)
            save('STAGE2_GENERATOR_CHECKPOINT.json',dict(cases=cases));print(json.dumps(c),flush=True)
    result=dict(**generator_pass(cases),cases=cases,checkpoint=clock('stage2a_checkpoint'))
    save('STAGE2_GENERATOR.json',result);print('GENERATOR_PASS',result['passed'],flush=True)

def power():
    assert load('STAGE2_GENERATOR.json')['passed'],'binding generator pilot stop'
    clock('before_stage2b');source,lms=models();scores={};allrows=[]
    for a in (4,6):
        rows=[]
        for i in range(64):
            tag=NS+10000+(1000 if a==6 else 0)+i;p,pt,meta=source.natural(a,tag);q=nulltext(pt,p,tag)
            diff=tree_anonymous(lms[a],pt)-tree_anonymous(lms[a],q);tokens=len(tree_terms(pt));assert tokens==len(tree_terms(q))
            rows.append(dict(a=a,id=tag,source=meta,llr_nats=diff,characters=sum(map(len,pt)),tree_tokens=tokens,bits_per_tree_token=diff/tokens/math.log(2),bits_per_body_token=diff/sum(map(len,pt))/math.log(2)))
        scores[str(a)]=dict(wins=sum(r['llr_nats']>TOL for r in rows),ties=sum(abs(r['llr_nats'])<=TOL for r in rows),pairs=64,median_llr_nats=median([r['llr_nats'] for r in rows]),median_bits_per_tree_token=median([r['bits_per_tree_token'] for r in rows]),median_bits_per_body_token=median([r['bits_per_body_token'] for r in rows]))
        allrows+=rows;print('POWER',a,json.dumps(scores[str(a)]),flush=True)
    save('generated/power_pairs.json',allrows);save('STAGE2_POWER.json',dict(passed=scores['4']['wins']>=52,scores=scores,checkpoint=clock('stage2b_checkpoint')))

def margin():
    assert load('STAGE2_GENERATOR.json')['passed'] and load('STAGE2_POWER.json')['passed'],'binding pilot stop'
    clock('before_stage3');verify_seal()
    g=load('STAGE2_GENERATOR.json');counts=[c['wrong_classes'] for c in g['cases'] if c['a']==4]
    save('MARGIN_ENTRY_SEAL.json',dict(pilots_passed=True,protocol_sha256=digest(ROOT/'PROTOCOL.json'),actual_A4_pilot_counts=counts,pilot_counts_replicated_as8_uniform_reference=uniform_floor(counts*2),target64_reference=uniform_floor([64]*8),limitations='Actual margin counts reported separately; local oracle selection is not uniform rank.',checkpoint=clock('sealed_before_margin_draws')))
    source,lms=models();cases=[];bins={}
    for a in (4,6):
        allrows=[]
        for i in range(8):
            tag=NS+20000+(1000 if a==6 else 0)+i;p,pt,meta=source.natural(a,tag);key=makekey(p,tag)
            c,rows=contest(p,pt,key,meta,lms[a],tag,'plant');cases.append(c);allrows+=rows
            save('STAGE3_CHECKPOINT.json',dict(cases=cases));print(json.dumps(c),flush=True)
            if i<4:
                nt=tag+100;q=nulltext(pt,p,nt);nc,nr=contest(p,q,key,{**meta,'matched_plant':tag},lms[a],nt,'null');cases.append(nc)
                save('STAGE3_CHECKPOINT.json',dict(cases=cases));print(json.dumps(nc),flush=True)
        bins[str(a)]=bits(allrows)
    save('STAGE3_MARGIN.json',dict(cases=cases,summaries={str(a):decision([c for c in cases if c['a']==a]) for a in (4,6)},bits_by_A=bins,checkpoint=clock('stage3_checkpoint')))

def scaling():
    assert (ROOT/'STAGE3_MARGIN.json').exists();clock('before_stage4');source,lms=models();points=[];cases=[]
    for i in range(2):
        tag=NS+30000+i;p,full,meta=source.natural(4,tag,scale=2);key=makekey(p,tag)
        for j,scale in enumerate((.5,1,2)):
            q=old.params(11,4);q['lengths']=[round(L*scale) for L in q['lengths']];pt=[row[:L] for row,L in zip(full,q['lengths'])]
            tid=NS+30100+10*i+j;c,rows=contest(q,pt,key,{**meta,'scale':scale,'source_plant':tag},lms[4],tid,'scaling');cases.append(c)
            if c['plus']['margin_nats'] is not None:points.append(dict(plant=tag,scale=scale,characters=c['characters'],margin_nats=c['plus']['margin_nats'],wrong_classes=c['wrong_classes']))
            save('STAGE4_CHECKPOINT.json',dict(cases=cases));print(json.dumps(c),flush=True)
    save('STAGE4_BITS_SCALING.json',dict(bits_by_A=load('STAGE3_MARGIN.json')['bits_by_A'],points=points,pooled_fit=line_fit(points),plant_fits={str(tag):line_fit([p for p in points if p['plant']==tag]) for tag in (NS+30000,NS+30001)},cases=cases,checkpoint=clock('stage4_checkpoint')))

if __name__=='__main__':
    try:os.nice(10);priority='nice10'
    except PermissionError:priority='own-process nice denied by sandbox; sequential computation'
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['prepare','generator_pilot','power','margin','scaling']);args=ap.parse_args();print('PRIORITY',priority,flush=True);globals()[args.stage]()
