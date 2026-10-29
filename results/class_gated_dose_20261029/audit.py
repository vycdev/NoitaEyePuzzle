from study import *
from physical import inverse

def trace(k,pt):
    loc=inverse(k['deck']);U=[inverse(u) for u in k['actions']];out=[inverse(loc)]
    for a in pt:loc=[U[a][p] for p in loc];out.append(inverse(loc))
    return out

def diagnostic(q,s):
    k=q['key'];G=set(k.get('gate',range(len(k['read']))));pt=q['pt'];S=q['S'];ts=[trace(k,p) for p in pt]
    pred=read('GATES.json')['books'][q['trial']%9]['predictions'][q['id']];prob=pred['q_inactive_given_different']
    records=[];persistent_common=persistent_hits=equal_common=guard_losses=0;persist_late=persist_early=0;sum_model=late_model=0.;opps=late_opps=0;runw=[]
    for i in range(9):
        for j in range(i):
            d=C.lcp(pt[i],pt[j]);assert d==C.lcp(S[i],S[j]);alive=True;m=0
            for t in range(d,min(len(pt[i]),len(pt[j]))):
                a,b=pt[i][t],pt[j][t]
                if t>d and t<=d+32:
                    common=a==b;deckeq=ts[i][t]==ts[j][t];hit=S[i][t]==S[j][t]
                    if alive:assert deckeq,'source-persistence theorem contradiction'
                    persistent_common+=alive and common;persistent_hits+=alive and common and hit
                    equal_common+=deckeq and common;guard_losses+=deckeq and common and not hit
                    persist_late+=alive and common and hit and t-d>=17
                    persist_early+=alive and common and hit and t-d<=4
                    v=(1/83)+(1-1/83)*int(common)*prob**m
                    sum_model+=v;opps+=1
                    if t-d>=17:late_model+=v;late_opps+=1
                if a!=b:m+=1;alive=alive and a not in G and b not in G
            word=''.join(str(int(a==b)) for a,b in zip(S[i][d+1:],S[j][d+1:]))
            for match in re.finditer('1{13,}',word):
                start=d+1+match.start();end=d+1+match.end()
                runw.append(dict(trial=q['trial'],id=q['id'],i=i,j=j,start=start,length=end-start,plaintext_equal_count=sum(a==b for a,b in zip(pt[i][start:end],pt[j][start:end])),deck_equal_throughout=all(ts[i][t]==ts[j][t] for t in range(start,end+1)),support_before=sum(a!=b for a,b in zip(ts[i][start],ts[j][start])),support_after=sum(a!=b for a,b in zip(ts[i][end],ts[j][end]))))
    return dict(id=q['id'],trial=q['trial'],book_mass=pred['g_mass'],packet_mass=sum(a in G for p in pt for a in p)/1027,q=prob,q13=prob**13,S2=s['S2'],F_late=s['F_late'],source_persistence_common_count=persistent_common,persistence_return_count=persistent_hits,persistence_late_return_count=persist_late,equal_deck_common_count=equal_common,guard_losses_equal_deck_common=guard_losses,model_S2=sum_model,model_F_late=late_model/sum_model if sum_model else None,guards=sum(t['guards'] for t in q['trace']),run_witnesses=runw)

def rank(xs):
    return [sum(v<x for v in xs)+(sum(v==x for v in xs)-1)/2 for x in xs]

def rho(x,y):
    a,b=rank(x),rank(y);ma=statistics.mean(a);mb=statistics.mean(b)
    den=math.sqrt(sum((v-ma)**2 for v in a)*sum((v-mb)**2 for v in b))
    return sum((v-ma)*(w-mb) for v,w in zip(a,b))/den if den else 0.

def main():
    clock('audit before physical replay/theory attribution');pins()
    qs=rows(GEN/'screen_packets.jsonl');ss=rows(GEN/'screen_scores.jsonl');by={(q['id'],q['trial']):q for q in qs}
    records=[]
    for q,s in zip(qs,ss):
        independent(q,s)
        if q['control']:verify_null(q,by[q['parent_id'],q['trial']])
        else:
            verify(q)
            if q['id']!='LF4':records.append(diagnostic(q,s))
    f=GEN/'theory_diagnostics.jsonl'
    with f.open('x') as h:
        for z in records:h.write(json.dumps(clean(z),separators=(',',':'))+'\n')
    summary={}
    for a in ARMS:
        rs=[z for z in records if z['id']==a]
        if not rs:continue
        ww=[w for r in rs for w in r['run_witnesses']]
        summary[a]=dict(n=len(rs),mean_book_mass=statistics.mean(r['book_mass'] for r in rs),mean_packet_mass=statistics.mean(r['packet_mass'] for r in rs),mean_q=statistics.mean(r['q'] for r in rs),mean_q13=statistics.mean(r['q13'] for r in rs),median_S2=statistics.median(r['S2'] for r in rs),median_F_late=statistics.median(r['F_late'] for r in rs),median_model_S2=statistics.median(r['model_S2'] for r in rs),median_model_F_late=statistics.median(r['model_F_late'] for r in rs),source_persistence_common_count=sum(r['source_persistence_common_count'] for r in rs),persistence_return_count=sum(r['persistence_return_count'] for r in rs),total_S2=sum(r['S2'] for r in rs),guard_losses_equal_deck_common=sum(r['guard_losses_equal_deck_common'] for r in rs),guards=sum(r['guards'] for r in rs),long_spans=len(ww),equal_deck_long_spans=sum(w['deck_equal_throughout'] for w in ww),unequal_deck_long_spans=sum(not w['deck_equal_throughout'] for w in ww))
    ranked=['R25','R375','R50','R625','R75','R875'];mass=[summary[a]['mean_book_mass'] for a in ranked]
    cor=dict(S2=rho(mass,[summary[a]['median_S2'] for a in ranked]),F_late=rho(mass,[summary[a]['median_F_late'] for a in ranked]),run13=rho(mass,[read('SCREEN.json')['cells'][a]['run13'] for a in ranked]))
    save('THEORY_COMPARISON.json',dict(status='THEORY_FAIL' if cor['S2']>=.5 else 'PASS',spearman_by_ranked_dose=cor,arms=summary,scope='Exact source-persistence deck identity checked on every eligible actual source tick. q^M mixed-state closure assumes iid pair law/rho1/r01over83 and is reported as an approximation, not production calibration. Equal-deck guard losses and residual return counts quantify its limits.'))
    # The main finalizer is also checked on a frozen serialized screen subset.
    # This is an audit only; the required real pilot rehearsal is in study.py.
    sample=[s for s in ss if s['id'].replace('_NULL','') in ['CG8','LF4','K0']]
    z=finalizer(sample,'CG8');again=finalizer(json.loads(json.dumps(clean(sample))),'CG8');assert clean(z)==clean(again)
    # Exact CG8 production replication against the unchanged317 implementation.
    fixtures=[dict(trial=q['trial'],key=q['key'],pt=q['pt'],S=q['S']) for q in qs if q['id']=='CG8']
    (GEN/'replication_fixtures.json').write_text(json.dumps(fixtures)+'\n')
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'replication.cjs')],check=True,cwd=ROOT,env=env())
    jobs=json.loads((GEN/'screen_jobs.json').read_text());replay=node(jobs,'screen_replay',2400)
    assert (GEN/'screen_packets.jsonl').read_bytes()==(GEN/'screen_replay_packets.jsonl').read_bytes()
    for q,s in zip(replay,ss):assert json.loads(json.dumps(clean(score(q))))==s
    save('INDEPENDENT_AUDIT.json',dict(status='PASS',physical_originals=sum(not q['control'] for q in qs),physical_characters=sum(sum(map(len,q['S'])) for q in qs if not q['control']),null_invariant_packets=sum(q['control'] for q in qs),independent_return_and_run_packets=len(qs),byte_identical_complete_screen_replay=True,identical_scores=True,CG8_exact317_replication=read('CG8_PRODUCTION_REPLICATION.json'),screen_finalizer_roundtrip_audit=True,real_pilot_rehearsal='Only required/run if selected; seeVERDICT.json'))
    if cor['S2']>=.5:
        v=read('VERDICT.json');v.update(status='THEORY_FAIL',reason='Strongly reversed S2 dose rank trend crosses the frozen+.5 theory-failure criterion.');save('VERDICT.json',v)
    clock('audit checkpoint')

if __name__=='__main__':main()
