"""Expected results written before execution; actual serialized full-size consumer."""
from common import *
import collections,copy,math,traceback,time
from fractions import Fraction
import numpy as np
from scipy.stats import binom
import instrument as I
import audit_instrument as A
import report as R

EXPECTED={
    'thresholds':'At18/13/69/119/25, no conflicts/UNKNOWN, early6/144 and next8/144, S2=45 or95: J5/C5 pass. Any structural floor lower fails J5. S2=44/96, early7, next7, doubles1 fail C5. Zero real opportunities or UNKNOWN -> missing. Offset irrelevant.',
    'unequal_length':'[0,1,2,3] vs[0,9,2] has exactly one opportunity, hit at lag1; no padding',
    'planned_four_states':{'n':1024,'states':{'00':264,'01':256,'10':252,'11':252},'allocation_difference':'-1/256','equal_language_book_difference':'-1/258','R_pass':504,'K_pass':508},
    'exact_tie':'512 all00,512 all11 => difference0, discordant0, p=1',
    'strict_reversal':'EN A384:+1,B64:-1,C64:-1; FI512:0 => allocation1/4, equal-book -1/6, deletionA -1/2; no producer numeric expected values used',
    'book_shift':'same allocation, EN A:+1, others0 => allocation3/8,equal1/6,deleteA0',
    'missing':'One missing arm =>1023 complete,1missing and nonzero worst-case width; whole empty planned book=>not estimable; missing language=>explicit status; empty plan=>EMPTY',
    'identity_swaps':'Swapping a source or key/deck/core identity or metadata must raise, including within otherwise valid full-size rows',
    'power':'2000 independent1024-block allocations, P10=.20/P01=.05/P11=.05; lower exact95% power>.80; zero P10=P01=.125/P11=.05 reports exact false-alarm interval',
    'bootstrap_rehearsal':'Full1024 planned allocation with within-book00/01/10/11 cycling: exact point -1/256 allocation,-1/258 standardized; independently regenerate every stratum draw and numeric interval before main.'}

def fake(plan,assign):
    rows=[];seen=collections.Counter()
    for index,j in enumerate(plan):
        state=assign(j,index,seen[j['book']]);seen[j['book']]+=1
        for arm,value in zip(ARMS,state):
            t=j['trial'];rows.append(dict(**j,id=arm,C5=bool(value),J5=bool(value),S2=60,E8=.2,doubles=0,
                source_hash=f'source:{t}',key_hash=f'key:{t}:{arm}',deck_hash=f'deck:{t}',core_hash=f'core:{t}',
                lag_hits=[0]*64,lag_opportunities=[36]*64,closure_status='EXACT'))
    identity={f"{r['trial']}:{r['id']}":{k:r[k] for k in ('source_hash','key_hash','deck_hash','core_hash')} for r in rows}
    return rows,identity

def main():
    check('controls_before');started=time.monotonic()
    with (D/'EXPECTED_CONTROLS.json').open('x') as f:json.dump(EXPECTED,f,indent=2);f.write('\n')
    results=[];attempt=1+len(list(G.glob('controls_attempt_*.json')))
    try:
        good=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=0)
        hit=[2,2,1,1,2,2,2,2,31]+[0]*55;opp=[36]*64
        assert I.classify(good,hit,opp,0)==(True,True)
        for key in ('passages','extras','closures','noncommuting','triangle_agreements'):
            g=dict(good);g[key]-=1;assert I.classify(g,hit,opp,0)==(False,False)
        for key,value in [('triangle_failures',1),('closure_status','UNKNOWN')]:
            g=dict(good);g[key]=value;assert I.classify(g,hit,opp,0)==((None,None) if key=='closure_status' else (False,False))
        assert I.classify(good,hit,opp,1)==(True,False)
        for s2,passed in [(44,False),(95,True),(96,False)]:
            h=hit[:];delta=s2-45
            for k in range(8,32):
                change=min(max(delta,0),36-h[k]) if delta>=0 else max(delta,-h[k]);h[k]+=change;delta-=change
            assert not delta and I.classify(good,h,opp,0)==(True,passed)
        h=hit[:];h[0]+=1;h[8]-=1;assert I.classify(good,h,opp,0)==(True,False)
        h=hit[:];h[4]-=1;h[8]+=1;assert I.classify(good,h,opp,0)==(True,False)
        o=opp[:];o[:4]=[0]*4;assert I.classify(good,hit,o,0)==(True,None)
        g=dict(good,max_offsets=999);assert I.classify(g,hit,opp,0)==(True,True)
        bodies=[[0,1,2,3],[0,9,2]];expected=([1]+[0]*63,[1]+[0]*63)
        assert I.raw_lags(bodies)==I.raw_lags_audit(bodies)==A.lag_cells(bodies)==expected
        assert I.raw_lags([[0,1],[9,1]])==([0]*64,[0]*64)
        results.append('floor/threshold equality, unknown, doubles, offset and actual unequal opportunities')
        plan=get(D/'PROTOCOL.json')['main_allocation'];states=((0,0),(0,1),(1,0),(1,1));rows,identity=fake(plan,lambda j,i,k:states[k%4])
        out=G/'consumer_rehearsal';tab,boot,_=R.write(rows,plan,identity,out)
        expected=EXPECTED['planned_four_states'];full=tab['full']
        assert full['n']==1024 and full['states']==expected['states']
        assert full['allocation_difference']==expected['allocation_difference'] and full['equal_language_book_difference']==expected['equal_language_book_difference']
        assert [full['arms'][a]['C5'] for a in ARMS]==[504,508]
        oracle=float(Fraction(sum(math.comb(508,k) for k in range(252,509)),2**508))
        assert abs(full['paired_test']['one_sided_R_greater']-oracle)<1e-10
        assert get(out/'TABLES.json')==tab and (out/'TABLES.md').read_text()==R.markdown(tab,boot)
        # Separate draw/mean route, same declared ordering and seed.
        rng=np.random.default_rng(70720261030);strata=collections.defaultdict(list)
        for r in rows:
            if r['id']=='R_6_3':strata[r['language'],r['book']].append(r['trial'])
        lookup={(r['trial'],r['id']):r['C5'] for r in rows};means={};totals={}
        for key,ts in sorted(strata.items()):
            ts=sorted(ts);indices=rng.integers(0,len(ts),size=(2000,len(ts)))
            v=np.array([[lookup[t,a] for a in ARMS] for t in ts],dtype=int)
            tally=np.empty((2000,2),dtype=np.int64)
            for i in range(2000):tally[i]=np.bincount(indices[i],minlength=len(ts))@v
            totals[key]=tally;means[key]=tally/len(ts)
        for scope in boot['intervals']:
            lang=scope.split(':')[1] if scope.startswith('language:') else None;drop=int(scope.split(':')[1]) if scope.startswith('delete:') else None
            keys=[k for k in sorted(strata) if (lang is None or k[0]==lang) and k[1]!=drop];langs=sorted({l for l,b in keys})
            eq=np.zeros((2000,2));alloc=np.zeros((2000,2))
            for l in langs:
                kk=[k for k in keys if k[0]==l];eq+=sum(means[k] for k in kk)/(len(langs)*len(kk))
            alloc=sum(totals[k] for k in keys)/sum(len(strata[k]) for k in keys)
            for weighting,array in [('allocation',alloc),('equal_language_book',eq)]:
                expected_interval=R.rounded([float(x) for x in np.quantile(array[:,0]-array[:,1],[.025,.975])]);assert boot['intervals'][scope][weighting]['difference']==expected_interval
                for i,a in enumerate(ARMS):assert boot['intervals'][scope][weighting]['arm_rates'][a]==R.rounded([float(x) for x in np.quantile(array[:,i],[.025,.975])])
        results.append('actual1024-block writer, all paired states, exact tail and full2000-draw bootstrap/deletion rehearsal')
        tie,ti=fake(plan,lambda j,i,k:(int(i>=512),int(i>=512)));t=R.table(tie,plan,ti)
        assert t['full']['allocation_difference']=='0' and t['full']['equal_language_book_difference']=='0' and t['full']['paired_test']['one_sided_R_greater']==1
        assert t['full']['states']=={'00':512,'01':0,'10':0,'11':512}
        assert R.table([],[],{})['status']=='EMPTY'
        assert R.table(rows[:-1],plan,identity)['full']['n']==1023
        assert R.table(rows[:-1],plan,identity)['full']['missing']==1
        assert R.table(rows[:-1],plan,identity)['full']['planned_worst_case_allocation'][0]!=R.table(rows[:-1],plan,identity)['full']['planned_worst_case_allocation'][1]
        firstbook=plan[0]['book'];empty=R.table([r for r in rows if r['book']!=firstbook],plan,identity)
        assert empty['status']=='INCOMPLETE_EMPTY_STRATUM' and empty['full']['equal_language_book_difference'] is None
        enplan=[j for j in plan if j['language']=='en'];assert R.table([r for r in rows if r['language']=='en'],enplan,identity)['status']=='MISSING_LANGUAGE'
        for field in ('source_hash','key_hash','deck_hash','core_hash'):
            mutant=copy.deepcopy(rows);mutant[0][field]=mutant[2][field]
            try:R.table(mutant,plan,identity)
            except AssertionError:pass
            else:raise AssertionError('identity mutant accepted '+field)
        mutant=copy.deepcopy(rows);mutant[0]['book']=plan[1]['book']
        try:R.table(mutant,plan,identity)
        except AssertionError:pass
        else:raise AssertionError('book identity mutant accepted')
        results.append('exact ties, missing arms/language/empty strata, source/key/deck/core/book identity swaps')
        uneven=[dict(trial=707800000+i,language='en' if i<512 else 'fi',book=1 if i<384 else 2 if i<448 else 3 if i<512 else 4) for i in range(1024)]
        rr,ii=fake(uneven,lambda j,i,k:(1,0) if j['book']==1 else (0,1) if j['language']=='en' else (0,0))
        reversal=R.table(rr,uneven,ii);assert reversal['full']['allocation_difference']=='1/4' and reversal['full']['equal_language_book_difference']=='-1/6'
        assert reversal['deletions']['1']['equal_language_book_difference']=='-1/2'
        rr,ii=fake(uneven,lambda j,i,k:(int(j['book']==1),0));shift=R.table(rr,uneven,ii)
        assert shift['full']['allocation_difference']=='3/8' and shift['full']['equal_language_book_difference']=='1/6' and shift['deletions']['1']['equal_language_book_difference']=='0'
        put(G/'strict_reversal.json',R.rounded(reversal));put(G/'book_shift.json',R.rounded(shift))
        results.append('strict allocation/weight reversal, book-only shift and deletion sign reversal through full1024 consumer')
        # Independent whole-block planning laws; natural pilot corners irrelevant.
        power_started=time.monotonic();rng=np.random.default_rng(70720261032);power={}
        for name,prob in [('positive',[.70,.05,.20,.05]),('zero',[.70,.125,.125,.05])]:
            allocation=rng.choice(4,size=(2000,1024),p=prob);pvals=[]
            for block in allocation:
                count=np.bincount(block,minlength=4);s=dict(zip(('00','01','10','11'),map(int,count)))
                pv=R.paired_test(s)['one_sided_R_greater'];oracle=float(binom.sf(s['10']-1,s['10']+s['01'],.5))
                assert abs(pv-oracle)<1e-12;pvals.append(pv)
            detections=sum(p<.01 for p in pvals);interval=R.probability_interval(detections,2000)
            power[name]=dict(allocations=2000,blocks_each=1024,detections=detections,rate=detections/2000,exact95=interval,probabilities=dict(zip(('00','01','10','11'),prob)))
        assert power['positive']['exact95'][0]>.80
        power.update(status='PASS',seed=70720261032,seconds=time.monotonic()-power_started,interpretation='conditional independent-whole-block planning laws, not guaranteed book-population power')
        put(D/'POWER.json',power)
        # Before natural pilot, validate slow discovery/independent graph on four
        # archived originals spanning language and corner/noncorner status.
        examples=list(lines(G/'authenticated_examples/packets.jsonl'));slow=[]
        for language in ('en','fi'):
            for corner in (False,True):
                p=next(p for p in examples if p['language']==language and I.measure(p)['C5']==corner)
                start=time.monotonic();h=I.slow_discover(p['S']);assert h==p['H'];got=A.measure(p['S'],h);primary=I.measure(p)
                for key,value in got.items():assert primary[key]==value,(p['trial'],p['id'],key)
                slow.append(dict(trial=p['trial'],id=p['id'],language=language,C5=corner,seconds=time.monotonic()-start))
        put(D/'PREP_SLOW_CHECK.json',dict(status='PASS',packets=slow))
        result=dict(status='PASS',attempt=attempt,expected_sha256=sha(D/'EXPECTED_CONTROLS.json'),passed=results,seconds=time.monotonic()-started,bootstrap_rehearsal=R.rounded(dict(full=tab['full']['equal_language_book_difference'],interval=boot['intervals']['full'])))
        put(D/'CONTROLS.json',result);put(G/f'controls_attempt_{attempt}.json',result);stamp('controls_checkpoint',seconds=time.monotonic()-started);print('controls PASS',result['seconds'],flush=True)
    except Exception as exc:
        result=dict(status='FAIL',attempt=attempt,passed=results,error=repr(exc),traceback=traceback.format_exc(),seconds=time.monotonic()-started)
        put(G/f'controls_attempt_{attempt}.json',result);put(D/'CONTROLS.json',result);raise

if __name__=='__main__':main()
