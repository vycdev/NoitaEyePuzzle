from af1282_maximum import *
def affine_packet(gen,language,seed,corpus,index):
    book,body=corpus[language][index];text,provenance=gen.source(body,seed,'T')
    rng=random.Random(seed+4*10**13);deck=rng.sample(range(83),83);moves=[];params=[]
    for letter in range(27):
        legal=[(a,b) for a in range(1,83) for b in range(83) if all((a*r+b)%83!=3*letter for r in gen.READERS)]
        a,b=rng.choice(legal);moves.append([(a*x+b)%83 for x in range(83)]);params.append([a,b])
    ct=gen.encode(text,deck,moves)
    solver=dict(ciphertext=ct,n=83,a=27,readers=gen.READERS,detected_windows=gen.discover(ct))
    answer=dict(seed=seed,law='AFF',language=language,book=book,plaintext=text,reset_deck=deck,moves=moves,parameters=params,source=provenance)
    gen.roundtrip(solver,answer)
    assert all(gen.lcp(ct[i],ct[j])==d for i,j,d in gen.PAIRS)
    return solver,answer
def freeze():
    clock('stage2_freeze_before');assert read(R/'STAGE1.json')['passed']
    for name in ('words',):subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/f'scripts/af1282_{name}.cpp'),'-o',str(G/name)],check=True)
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/eg1279_detect.cpp'),'-o',str(G/'detect.dylib')],check=True)
    # Validate every word obstruction against supplied affine synthetic witnesses.
    rng=random.Random(1282020000000);checks=[]
    for case in range(20):
        phi=rng.sample(range(83),83);inv=[phi.index(x) for x in range(83)];maps=[]
        for j in range(26):
            a=rng.randrange(1,83);b=rng.randrange(83);maps.append([(x,inv[(a*phi[x]+b)%83]) for x in rng.sample(range(83),rng.randrange(6,29))])
        z=word_scan(maps,cap=.2);assert not z['certificates'];checks.append(dict(case=case,nodes=z['nodes'],completed_length=z['completed_length']))
    dump('WORD_CHECKS',dict(passed=True,affine_sets=checks))
    cases=[dict(language=lang,law=law,index=i,book_index=i%2,seed=1282021000000+li*10000+la*100+i) for li,lang in enumerate(('en','fi')) for la,law in enumerate(('AFF','L1249','C0nd')) for i in range(10)]
    protocol=dict(cases=cases,source=pin(R/'SOURCES.json'),generator_protocol=pin(ROOT/'results/eyegeom_1279_20261110/PROTOCOL.json'),model='T q=3/4; exact frozen1279 source projection and detector',statistic='maximum compatible fraction of detected windows, one raw partial map per detected window; no planted information supplied',power_rule='AFF exceeds larger of L1249 and C0nd type7 empirical95th percentiles in at least8/10 plants in EACH language',capped_rule='Keep certified lower/upper intervals. PASS may be certified by AFF lower versus control upper percentiles; FAIL only if AFF upper versus control lower cannot meet8. Otherwise INCOMPLETE/CAPPED, no power credit.',maximum_budget_seconds=35,subset_decision_seconds=10,word_depth=6,word_seconds=2,oracle='True repaired explicit-copy runs and inv(reset_deck) certificate for AFF; independently physical re-encryption and known-key roundtrip for every plant',eye='One frozen run per selected S3/U branch, maps rebuilt and pinned in Stage0; no plaintext decoding; same35s subset statistic plus separate by-run maximum. Strict verdict cheap certificates; subgroup restrictions on multipliers. Enumerate only if strict SAT.',code_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('af1282_*'))])
    dump('PROTOCOL',protocol);dump('FREEZE',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol=pin(R/'PROTOCOL.json')));clock('stage2_frozen',cases=60)
def quantile(xs,q):
    xs=sorted(xs);t=(len(xs)-1)*q;i=int(t);return xs[i]+(t-i)*(xs[min(i+1,len(xs)-1)]-xs[i])
def main():
    clock('stage2_before');protocol=read(R/'PROTOCOL.json');gen=frozen_generator();corpus=gen.corpora(R/'SOURCES.json');g=gen.geometry()['S3'];runs=explicit(g['windows'],g['edit_cells']);rows=[]
    stage_start=time.monotonic()
    for case in protocol['cases']:
        clock('stage2_case_before',**case);lang,law,seed,index=[case[k] for k in ('language','law','seed','book_index')]
        if law=='AFF':solver,answer=affine_packet(gen,lang,seed,corpus,index)
        else:solver,answer=gen.packet(law,lang,'T',seed,corpus,index);gen.roundtrip(solver,answer)
        stem=f'{lang}_{law}_{case["index"]}';write(G/'plants'/f'{stem}.json',solver);write(G/'answers'/f'{stem}.json',answer)
        true_maps=[w['arrows'] for w in maps_from(solver['ciphertext'],runs)]
        if law=='AFF':
            phi=[answer['reset_deck'].index(x) for x in range(83)];oracle=solve(true_maps,hint=phi);assert oracle['status']=='SAT','AFF_ORACLE_BUG'
        else:oracle=solve(true_maps,cap=1)
        detected=maps_from(solver['ciphertext'],[dict(w,id=i,parent_window=i) for i,w in enumerate(solver['detected_windows'])]);z=maximum([w['arrows'] for w in detected],cap=protocol['maximum_budget_seconds'],solve_cap=protocol['subset_decision_seconds'])
        write(G/'plants'/f'{stem}_max.json',z)
        row=dict(**case,windows=len(detected),oracle=oracle['status'],status=z['status'],lower=z['lower'],upper=z['upper'],fraction_lower=z['lower']/len(detected) if detected else 1.,fraction_upper=z['upper']/len(detected) if detected else 1.,seconds=z['seconds'],packet=pin(G/'plants'/f'{stem}.json'),answer=pin(G/'answers'/f'{stem}.json'),maximum=pin(G/'plants'/f'{stem}_max.json'))
        rows.append(row);dump('PILOT_ROWS',dict(rows=rows,complete=len(rows)==60));clock('stage2_case_checkpoint',case=stem,status=z['status'],interval=[z['lower'],z['upper']],windows=len(detected))
        assert time.monotonic()-stage_start<3000,'STAGE2_50_MINUTE_CAP'
    spread=[];powers=[]
    for lang in ('en','fi'):
        for law in ('AFF','L1249','C0nd'):
            arm=[r for r in rows if r['language']==lang and r['law']==law]
            spread.append(dict(language=lang,law=law,exact=sum(r['status']=='EXACT' for r in arm),lower_quantiles=[quantile([r['fraction_lower'] for r in arm],q) for q in (.05,.5,.95)],upper_quantiles=[quantile([r['fraction_upper'] for r in arm],q) for q in (.05,.5,.95)]))
        controls=[s for s in spread if s['language']==lang and s['law']!='AFF'];threshold_low=max(s['lower_quantiles'][2] for s in controls);threshold_high=max(s['upper_quantiles'][2] for s in controls);aff=[r for r in rows if r['language']==lang and r['law']=='AFF'];guaranteed=sum(r['fraction_lower']>threshold_high for r in aff);possible=sum(r['fraction_upper']>threshold_low for r in aff)
        powers.append(dict(language=lang,control95_interval=[threshold_low,threshold_high],guaranteed=guaranteed,possible=possible,verdict='PASS' if guaranteed>=8 else 'FAIL' if possible<8 else 'INCOMPLETE_CAPPED'))
    dump('STAGE2',dict(complete=True,plants=60,aff_oracle_sat=sum(r['law']=='AFF' and r['oracle']=='SAT' for r in rows),exact_maxima=sum(r['status']=='EXACT' for r in rows),spreads=spread,power=powers,powered=all(x['verdict']=='PASS' for x in powers)))
    clock('stage2_complete',plants=60,exact=sum(r['status']=='EXACT' for r in rows),power=powers)
if __name__=='__main__':{'freeze':freeze,'main':main}[sys.argv[1]]()
