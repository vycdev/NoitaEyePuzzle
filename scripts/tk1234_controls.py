"""Independent physical puzzle faults and matched synthetic null controls."""
from tk1234_campaign import *
def faults():
    clock('stage1_full_faults',True);rows=[]
    for li,lang in enumerate(('EN','FI')):
        p,a=plant(lang,1234002009100+li);p['crib']=a['plaintext'];p['engine']='native';bad=[row[:] for row in p['ciphertext']];bad[0][1]=bad[0][0]
        o,r=call('native_double_fault_'+lang,p|dict(ciphertext=bad),30);assert o['status']=='UNSAT';rows.append(r)
        # Same reset reader cannot emit two distinct glyphs, even with all
        # 83 names and every legal TC2 action still unknown.
        b,c=next((b,c) for b in range(9) for c in range(b+1,9) if a['plaintext'][b][0]==a['plaintext'][c][0]);bad=[row[:] for row in p['ciphertext']];bad[c][0]=next(y for y in range(83) if y!=bad[b][0] and y!=bad[c][1])
        assert all(x!=y for row in bad for x,y in zip(row,row[1:]))
        o,r=call('native_reset_fault_'+lang,p|dict(ciphertext=bad),30);assert o['status']=='UNSAT';rows.append(r)
        invalid=[row[:] for row in a['T']];invalid[1]=list(range(83));invalid[1][1],invalid[1][2]=invalid[1][2],invalid[1][1]
        o,r=call('native_odd_action_fault_'+lang,p|dict(fixed_T=invalid),30);assert o['status']=='UNSAT';rows.append(r)
        # Supplied complete-key check is independent of inferred action support.
        o,r=call('native_full_key_'+lang,p|dict(fixed_key=dict(T=a['T'],q=a['q'])),30);assert o['status']=='SAT' and o['keys'][0]['plaintext']==a['plaintext'];rows.append(r)
    dump('FULL_CONTROLS1234',dict(utc=utc(),status='PASS',rows=rows,valid_characters=2054,nontrivial_reset_faults=2,odd_action_faults=2,doubles=2))
def matched_null(ct,seed):
    cs=source_windows();rng=random.Random(seed);bad=[row[:] for row in ct];protected={(w['i'],w['start']+t) for w in cs for t in range(w['length'])}|{(w['j'],w['other_start']+t) for w in cs for t in range(w['length'])}
    protected|={(b,t) for b,row in enumerate(ct) for t in range(min(24,len(row)))};swaps=[]
    for _ in range(10000):
        b=rng.randrange(9);opts=[t for t in range(len(ct[b])) if (b,t) not in protected]
        if len(opts)<2:continue
        s,t=rng.sample(opts,2)
        if bad[b][s]==bad[b][t]:continue
        bad[b][s],bad[b][t]=bad[b][t],bad[b][s]
        if any(x==y for x,y in zip(bad[b],bad[b][1:])):bad[b][s],bad[b][t]=bad[b][t],bad[b][s];continue
        swaps.append([b,s,t])
        if len(swaps)==24:break
    assert len(swaps)==24 and bad!=ct
    assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(ct,bad))
    assert all(bad[b][t]==ct[b][t] for b,t in protected)
    assert extract(bad,cs)==extract(ct,cs)
    return bad,dict(seed=seed,method='Exactly1231within-body24-swap rule outside protected copy/opening cells; body histograms and no doubles preserved.',swaps=swaps,changed_cells=sum(x!=y for row,other in zip(ct,bad) for x,y in zip(row,other)),mathematical_TC_impossibility_not_assumed=True)
def nulls(version='s1',cap=120):
    clock('matched_nulls_'+version,True);tasks=[];shift=10000 if version=='stage2' else 0
    for i,lang in enumerate(('EN','FI')):
        p,a=plant(lang,1234004000000+shift+i);bad,cert=matched_null(p['ciphertext'],1234004000100+shift+i);tag=f'{version}_swapnull_{lang}';cert['source_seed']=1234004000000+shift+i;cert['language']=lang;dump('NULL_CERT_'+tag,cert);tasks.append((tag,transport(p|dict(ciphertext=bad,engine='native')),cap))
    rows=[r for o,r in wave(tasks)]
    tasks=[]
    for i,lang in enumerate(('EN','FI')):
        p,a=plant(lang,1234004000200+shift+i,unrelated=True);tag=f'{version}_realizable_unrelated_{lang}';write(G/f'answers/{tag}.json',a)
        # The source equalities are tested, while legal TC encryption of the
        # untied source is independently witnessed, not assumed impossible.
        tasks.append((tag,p|dict(engine='native'),cap))
    rows.extend(r for o,r in wave(tasks));dump('NULLS_'+version+'_1234',dict(utc=utc(),rows=rows,scope='Finite source-model controls; no owner-gate or population false-positive credit. Unrelated texts are genuine legal TC encodings; copied-text source law remains the tested restriction.'))
def transport_controls():
    clock('full_key_transport_controls',True);rows=[]
    for i,lang in enumerate(('EN','EN','FI','FI')):
        p,a=plant(lang,1234002009900+i);p=transport(p);p.update(crib=a['plaintext'],fixed_T=a['T'],engine='native');out,row=call('transport_known_actions_'+str(i),p,30);assert out['status']=='SAT' and out['keys'][0]['plaintext']==a['plaintext'];rows.append(row)
    dump('TRANSPORT_CONTROLS1234',dict(utc=utc(),status='PASS',rows=rows,characters=4108))
if __name__=='__main__':globals()[sys.argv[1]]()
