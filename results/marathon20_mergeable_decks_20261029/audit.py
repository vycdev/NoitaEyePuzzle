from study import *
def main():
    clock('5 before independent audit and deterministic replay');pins()
    qs=rows(GEN/'screen_packets.jsonl');ss=rows(GEN/'screen_scores.jsonl')
    for z in read('SCREEN_CLOSED_SEAL.json')['pins']:assert pin(z['path'])==z
    fixtures=[]
    for lang in ['en','fi']:
        q=next(q for q in qs if q['id']=='LF4' and q['language']==lang);fixtures.append(dict(key=q['key'],pt=q['pt'],trial=q['trial']))
    f=GEN/'audit_fixtures.json';f.write_text(json.dumps(fixtures)+'\n')
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'audit.cjs'),str(f),str(OUT/'MECHANICAL_AUDIT.json')],check=True,env=env())
    # Byte-for-byte regeneration uses identical source/key IDs, never fresh draws.
    replay=rows(GEN/'screen_replay_packets.jsonl') if (GEN/'screen_replay_packets.jsonl').exists() else node(json.loads((GEN/'screen_jobs.json').read_text()),'screen_replay',1200)
    assert (GEN/'screen_packets.jsonl').read_bytes()==(GEN/'screen_replay_packets.jsonl').read_bytes()
    rs=[score(q) for q in replay];assert json.loads(json.dumps(clean(rs)))==ss
    by={(q['id'],q['trial']):q for q in qs};chars=nc=0;runw=[]
    for q,s in zip(qs,ss):
        independent(q,{**s,'run_histogram':{int(k):v for k,v in s['run_histogram'].items()}})
        if q['control']:verify_null(q,by[q['parent_id'],q['trial']]);nc+=1
        else:chars+=verify(q)
        if q['id']=='CG8' and s['run13']:
            for i in range(9):
                for j in range(i):
                    a,b=q['S'][i],q['S'][j];d=C.lcp(a,b)
                    word=''.join(str(int(x==y)) for x,y in zip(a[d+1:],b[d+1:]))
                    for m in re.finditer('1{13,}',word):
                        at=d+1+m.start();end=d+1+m.end()
                        k=q['key'];L=inverse_state_trace(k,q['pt'][i]);R=inverse_state_trace(k,q['pt'][j])
                        runw.append(dict(trial=q['trial'],language=q['language'],i=i,j=j,start=at,length=end-at,plaintext_equal_count=sum(x==y for x,y in zip(q['pt'][i][at:end],q['pt'][j][at:end])),deck_support_before=sum(x!=y for x,y in zip(L[at],R[at])),deck_support_after=sum(x!=y for x,y in zip(L[end],R[end])),deck_equal_throughout=all(L[t]==R[t] for t in range(at,end+1))))
    save('RUN_WITNESSES.json',dict(status='PASS',witnesses=runw,scope='Every CG8 screen run>=13, full aligned suffix after divergence. State equality is supplied-key diagnostic, not inferred from equal outputs.'))
    tests={}
    for a in ['CG8','LF4']:
        ds=[]
        for s in ss:
            if s['id']==a:
                other=next(z for z in ss if z['id']=='K0' and z['trial']==s['trial'])
                if s['S2'] and other['S2']:ds.append(Fraction(sum(other['lag_counts'][:8]),other['S2'])-Fraction(sum(s['lag_counts'][:8]),s['S2']))
        tests[a]=sign(ds)
    save('SCREEN_E8_DESCRIPTIVE.json',dict(tests=tests,scope='Post-stop descriptive exact rational E8 signs only; no inferential promotion or advanced arm.'))
    power=sum(Fraction(math.comb(64,k)*9**(64-k),10**64) for k in range(7,65))
    save('POWER_DESIGN_DIAGNOSTIC.json',dict(post_stop_analytic_only=True,pilot_drawn=False,main_drawn=False,n=64,alpha=.01,plant_rate=.1,one_selected_arm_best_case_events_needed=7,best_case_power_numerator=power.numerator,best_case_power_denominator=power.denominator,best_case_power=float(power),scope='No pilot claim. With zero LF4 events, exact paired p=2^-k, so>=7 planted arm-only packets required; independently Bernoulli10% plants attain this with the stated probability.'))
    save('INDEPENDENT_AUDIT.json',dict(status='PASS',original_packets=len(qs)-nc,null_packets=nc,original_characters=chars,all_return_and_run_packets=len(qs),all_packet_characters=sum(sum(map(len,q['S'])) for q in qs),byte_identical_screen_replay=True,score_identical_replay=True,physical_independent_inverse=True,mechanical_audit=pin(OUT/'MECHANICAL_AUDIT.json'),run_witnesses=pin(OUT/'RUN_WITNESSES.json'),post_seal_audit_no_endpoint_changes=True))
    clock('5 independent audit checkpoint')
def inverse_state_trace(k,pt):
    # Position->face snapshots reconstructed by independent face->position action.
    from physical import inverse
    loc=inverse(k['deck']);U=[inverse(u) for u in k['actions']];trace=[inverse(loc)]
    for a in pt:loc=[U[a][p] for p in loc];trace.append(inverse(loc))
    return trace
if __name__=='__main__':main()
