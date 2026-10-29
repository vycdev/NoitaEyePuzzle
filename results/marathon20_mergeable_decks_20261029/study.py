from common import *
from physical import verify
from collections import Counter
import re
C=load('canonical317',ROOT/'results/canonical_saved_card_census_20261029/counters.py')
def runs(S):
    hist=Counter()
    for i in range(9):
        for j in range(i):
            a,b=S[i],S[j];n=min(len(a),len(b));d=C.lcp(a,b);cur=0
            for t in range(d+1,n):
                if a[t]==b[t]:cur+=1
                elif cur:hist[cur]+=1;cur=0
            if cur:hist[cur]+=1
    return dict(run_histogram=dict(sorted(hist.items())),run13=any(k>=13 for k in hist),Lmax=max(hist,default=0))
def score(q):
    s=C.packet_score(q,q['H']);s.update({k:q[k] for k in ['id','trial','stage','control','language','book']})
    for k,v in zip(C.MARGINAL_NAMES,s.pop('marginals')):s[k]=v
    s.update(runs(q['S']));s['mask']=[q['S'][0][t]==q['S'][1][t] for t in range(49)]==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    return s
def cell(a):
    n=len(a);items={k:dist([s[k] for s in a],v) for k,v in C.SCALARS.items()}
    items.update({k:dist([s[k] for s in a],v) for k,v in zip(C.MARGINAL_NAMES,C.PUBLISHED)})
    hist=Counter()
    for s in a:hist.update({int(k):v for k,v in s['run_histogram'].items()})
    return dict(n=n,six_floors={k:sum(s['hits'][k] for s in a) for k in C.FLOORS},floor_required=math.ceil(.1*n),doubles=sum(s['doubles'] for s in a),coverage_items=items,coverage_count=sum(x['inside'] for x in items.values()),E8=dist([s['E8'] for s in a]),S2=dist([s['S2'] for s in a]),b=items['b'],C6=dist([s['C6'] for s in a]),run13=sum(s['run13'] for s in a),mask=sum(s['mask'] for s in a),Lmax=max(s['Lmax'] for s in a),run_histogram=dict(sorted(hist.items())),languages={l:sum(s['language']==l for s in a) for l in ['en','fi']})
def verify_null(q,p):
    S,T,P=q['S'],p['S'],q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i in range(9):
        assert Counter(S[i])==Counter(T[i]) and S[i][:C.OPEN[i]+1]==T[i][:C.OPEN[i]+1]
        assert all(a!=b for a,b in zip(S[i],S[i][1:]))
    for h in p['H']:
        for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert S[i][start:start+h['length']]==[P[a] for a in T[i][start:start+h['length']]]
def independent(q,s):
    z=C.independent_returns(q['S']);assert z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities']
    for k,v in zip(C.MARGINAL_NAMES,z['marginals']):assert v is None and s[k] is None or v==s[k] or abs(v-s[k])<1e-10
    hist=Counter()
    for i in range(9):
        for j in range(i):
            a,b=q['S'][i],q['S'][j];d=C.lcp(a,b)
            word=''.join(str(int(x==y)) for x,y in zip(a[d+1:],b[d+1:]))
            hist.update(len(m.group()) for m in re.finditer('1+',word))
    assert dict(hist)==s['run_histogram']
def node(jobs,name,seconds):
    src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');assert not dst.exists()
    with (GEN/(name+'.log')).open('x') as f:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
    return rows(dst)
def freeze():
    clock('3 before production freeze')
    save('STUDY_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_first_fullsize_draw=True,pins=[pin(OUT/f) for f in ['PROTOCOL.json','encoders.cjs','worker.cjs','source.cjs','tc109.cjs','block_null.cjs','physical.py','study.py','common.py','KILL_GATE_CORRECTED.json']]+read('BOOK_PINS.json')['books']+[pin(ROOT/f) for f in ['results/lf_family_joint_card_20261029/encoders.cjs','results/marathon18_late_resync_20261029/encoders.cjs','results/sparse_delay_chart_20261029/encoders.cjs','results/canonical_saved_card_census_20261029/counters.py']]))
def pins():
    for z in read('STUDY_SEAL.json')['pins']:assert pin(z['path'])==z,z['path']
def stage(name,base,n,arms,nulls):
    pins();start=clock(name+' before draw');trials=balanced(base,n);ids=['LF4','K0',*arms]
    save(name.upper()+'_PROTOCOL.json',dict(trials=trials,arms=ids,nulls=nulls,n=n,study_seal=pin(OUT/'STUDY_SEAL.json')))
    qs=node([dict(id=a,trial=t,stage=name,control=False,make_null=nulls) for t in trials for a in ids],name,2500)
    ss=[score(q) for q in qs];p=GEN/(name+'_scores.jsonl')
    with p.open('x') as f:
        for s in ss:f.write(json.dumps(clean(s),separators=(',',':'))+'\n')
    save(name.upper()+'_CLOSED_SEAL.json',dict(closed_before_aggregation=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=[pin(GEN/(name+'_packets.jsonl')),pin(p)]))
    expected={(a,t) for a in ids for t in trials}
    if nulls:expected|={(a+'_NULL',t) for a in ids for t in trials}
    assert len(ss)==len(expected) and {(s['id'],s['trial']) for s in ss}==expected
    by={(q['id'],q['trial']):q for q in qs};chars=nc=0
    for q,s in zip(qs,ss):
        independent(q,s)
        if q['control']:verify_null(q,by[q['parent_id'],q['trial']]);nc+=1
        else:chars+=verify(q)
    for t in trials:
        assert len({by[a,t]['source_hash'] for a in ids})==len({by[a,t]['base_key_hash'] for a in ids})==1
        assert by['LF4',t]['key']['actions']==by['K0',t]['key']['actions']
        assert by['CG8',t]['key']['actions']==[u if a%4==3 else by['CG8',t]['key']['S'] for a,u in enumerate(by['K0',t]['key']['actions'])]
    cells={a:cell([s for s in ss if s['id']==a]) for a in dict.fromkeys(s['id'] for s in ss)}
    save(name.upper()+'.json',dict(status='PASS',cells=cells))
    save(name.upper()+'_VALIDATION.json',dict(status='PASS',original_packets=len(qs)-nc,null_packets=nc,physical_characters=chars,return_and_run_audits=len(qs),runtime_reads=json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text()),seconds=clock(name+' checkpoint')-start))
    return cells,ss
def power(arms,ss):
    clock('4 before exact10percent detection pilot')
    n=64;m=len(arms);alpha=.01/m
    # A 0-event comparator is the most favourable LF4 baseline. With no losses,
    # k arm-only events give the exact paired p=2^-k.
    threshold=next(k for k in range(n+1) if Fraction(1,2**k)<Fraction(str(alpha)))
    numerator=sum(math.comb(n,k)*9**(n-k) for k in range(threshold,n+1));denominator=10**n
    upper=numerator/denominator
    baseline=[s for s in ss if s['id']=='LF4'];rate=sum(s['run13'] for s in baseline)/len(baseline)
    ok=upper>=.8
    save('POWER.json',dict(status='PASS' if ok else 'STOP',main_n=n,selected_arms=m,alpha_per_arm=alpha,plant_packet_rate=.1,minimum_power=.8,required_arm_only_events=threshold,exact_best_case_power=dict(numerator=numerator,denominator=denominator,value=upper),pilot_LF4_events=sum(s['run13'] for s in baseline),pilot_n=len(baseline),pilot_LF4_rate=rate,reason='Even an event-free LF4 comparator gives less than80% detection probability for a10% packet plant at the frozen main size.' if not ok else 'Best-case power reaches threshold.',scope='Exact packet-count instrument power under independent Bernoulli10% plants; best-case LF4=0. Real paired discordance can only reduce this best-case detection power. Not a realizable cipher or fitted source.'))
    clock('4 pilot power checkpoint');return ok
def run():
    try:os.nice(10);priority='own nice+10'
    except OSError as e:priority='nice+10 denied; inherited priority: '+str(e)
    save('PRIORITY.json',dict(priority=priority,workers=1,threads=1))
    arms=read('KILL_GATE_CORRECTED.json')['survivors']
    if not (OUT/'STUDY_SEAL.json').exists():freeze()
    cs,ss=stage('screen',317100000,16,arms,True)
    eligible=[a for a in arms if cs[a]['doubles']==0 and min(cs[a]['six_floors'].values())>=2 and cs[a]['coverage_count']>=8]
    selected=sorted(eligible,key=lambda a:(-cs[a]['run13'],ARMS.index(a)))[:2]
    save('SELECTION.json',dict(eligible=eligible,advanced=selected,screen_closed=pin(OUT/'SCREEN_CLOSED_SEAL.json'),rule=read('PROTOCOL.json')['screen']['selection']))
    clock('3 selection checkpoint')
    if not selected:
        save('VERDICT.json',dict(status='NONE',reason='No arm meets the frozen screen: zero doubles, six floors>=2 and at least8/10 coverage.',pilot='NOT RUN: selection gate forbids advancement.',main='NOT RUN: selection gate forbids advancement.'));return
    cs,ss=stage('pilot',317150000,16,selected,True)
    if not power(selected,ss):
        save('VERDICT.json',dict(status='STOP',reason='Frozen primary has insufficient power for10% planted packet runs at n64.',pilot_complete=True,main='NOT RUN: binding power gate forbids advancement.'));return
    cs,ss=stage('main',317200000,64,selected,True)
    orig=[s for s in ss if not s['control']];by={(s['id'],s['trial']):s for s in orig};tests={}
    for a in selected:
        ds=[int(s['run13'])-int(by['LF4',s['trial']]['run13']) for s in orig if s['id']==a];tests[a]=sign(ds)
    for a,p in zip(selected,holm([tests[a]['p'] for a in selected])):tests[a]['Holm_p']=p
    verdict={}
    for a in selected:
        z=cs[a];kept=min(z['six_floors'].values())>=7
        verdict[a]='CANDIDATE' if tests[a]['Holm_p']<.01 and z['run13']/64>=.05 and z['coverage_count']==10 and kept and z['run13']>cs[a+'_NULL']['run13'] else 'PARTIAL' if z['run13']>cs['LF4']['run13'] and (z['coverage_count']<10 or not kept) else 'NONE'
    save('VERDICT.json',dict(status='COMPLETE',arms=verdict,tests=tests))
if __name__=='__main__':run()
