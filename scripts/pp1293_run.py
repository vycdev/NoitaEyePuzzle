"""Frozen PHASEPOS power pilot and, only on success, one public Eye measure."""
from pp1293_common import *

NCAL, NREF = 1023,2047
LAWS=['L1249','GENERIC','W4','W8','C0nd','SHUFFLE','ADVANCE']
def freeze():
    clock('stage1_freeze_before_any_scores')
    assert not (R/'PROTOCOL.json').exists()
    code=[pin(ROOT/f'scripts/pp1293_{v}.py') for v in ('common','setup','run')]
    protocol=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_plant_scores=True,before_eye_bytes=True,code_pins=code,sources=pin(R/'SOURCES.json'),geometry=pin(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'),branch='selected S3 only',source_models=['P','T(q=.75)'],languages=['en','fi'],laws=LAWS,plants_per_language_source_law=10,readers='A27 positions3j; GENERIC uniform ordered27-subset conditioned only on (r0-1) not in R so the pinned identity first move remains universally no-double. All other row draws conditioned on all729 no-double.',S1='For windows t<24,t<48,all: sum glyph Pearson chi-square of time modulo3; expected counts condition on glyph total and actual opening-tree-node time exposures. Zero-total glyphs contribute0.',S2='Same windows, mod-m m2..7; glyph-summed normalized centered Fourier power k/83, k1..41; maximum over k per window. Fourier centered by observed-node time exposure and divided by its phase variance. All glyph sums divide each glyph power by its own count.',features=FEATURES,correction=dict(method='Split-reference empirical minP/maxT correction over all144 columns, including 3 window-max Fourier columns. First1023 C0nd plants estimate each feature upper tail. Next2047 independent C0nd plants estimate distribution of min raw p over144 columns. A candidate feature raw p is corrected against that null minP distribution; omnibus is corrected min raw p. Conservative >= ties and +1 ranks throughout.',calibration=NCAL,evaluation=NREF,corrected_p_floor=1/(NREF+1),raw_p_floor=1/(NCAL+1),alpha=.01,nuisance='Separate EN/FI xP/T calibrations; require pilot8/10 in each of four arms for the SAME frozen omnibus, or for one common feature. Eye union-prior rejection uses max over all4 arm p-values; no selecting the smallest nuisance p. No asymptotic chi-square p-values.'),power_gate='Corrected omnibus or at least one common feature detects>=8/10 L1249 plants in EACH language and EACH P/T source arm. Otherwise record unpowered at eye depth and never load Eye glyph bytes.',seed_rule=dict(base=1293000000000,stage0='1293000000000..2 text;1293000100000..2 keys;1293000200000 advance',arm='index=2*language_index+model_index; arm_base=1293000000000+10000000*(arm+1)',pilot='arm_base+1000000+10000*law_index+i; i0..9, alternating book i%2',calibration='arm_base+2000000+i; i0..1022',reference='arm_base+3000000+i; i0..2046',stage3='arm_base+4000000+i; i0..3',alternative='arm_base+5000000+i; i0..9',L1249_calibration='arm_base+6000000+i; i0..1022, only after power pass',L1249_reference='arm_base+7000000+i; i0..2046, only after power pass'),shuffle='Within each message independently uniformly permute the suffix after max incident opening length+1; reject doubles. Preserve glyph counts and entire opening tree including fork glyphs; do not claim full uniformity over all tree-preserving shuffles.',decay='Three cumulative windows, plus disjoint depth bands0..23/24..47/48..82/83..135 with S1 mod3 and Fourier28 descriptive only; report actual key/source weighted moved-card rate. ADVANCE is a descriptive zero-perturbation source-matched arm, not a substituted power-gate target.',stage2='Before any Eye byte, generate independent1023+2047 L1249 references/arm if powered. One statistics call on nine public marker-stripped bodies. A: C0nd corrected max-arm upper p<=.01, with significant features high in L plants; B: two-sided144-feature C0nd minP p>.05 in every arm and L lower-tail144-feature minP p<=.01 in every arm. Else C. B then tests fresh10 GENERIC plants/language/source, with W8 as existing perturbation sensitivity. These contrasts cannot uniquely distinguish reader spacing, advance and disturbance rate.',stage3='Only A: freeze a separate names proposal before fresh plants. No automatic Eye proposal from this protocol.',scope='Ciphertext-only puzzle statistics; no Eye key fitting, no decoder, no recovery-gate credit.')
    protocol['correction']['method']='Split-reference empirical standardized maxT across all144 columns. First1023 C0nd plants freeze mean and sample SD for every column (no Gaussian p-values). Next2047 independent C0nd plants give the null maximum standardized score over144 columns. Each candidate feature and the candidate maximum are ranked against that same maximum distribution, using >= ties and +1. Raw marginal empirical p-values are descriptive only and never limit maxT resolution.'
    protocol['stage2']=protocol['stage2'].replace('minP','maxT')
    dump('PROTOCOL',protocol)
    clock('stage1_frozen')

def arm_base(ai):return 1293000000000+10000000*(ai+1)
def save_rows(tag,rows):
    np.save(G/(tag+'.npy'),np.asarray(rows))
    return pin(G/(tag+'.npy'))
def raw_p(cal,x):
    x=np.atleast_2d(x);out=np.empty(x.shape)
    for j in range(x.shape[1]):out[:,j]=(1+len(cal)-np.searchsorted(np.sort(cal[:,j]),x[:,j],side='left'))/(1+len(cal))
    return out
def correction(cal,ref,x):
    x=np.atleast_2d(x);mu=cal.mean(axis=0);sd=cal.std(axis=0,ddof=1);assert np.all(sd>0)
    nullmax=np.sort(((ref-mu)/sd).max(axis=1));z=(x-mu)/sd;p=raw_p(cal,x)
    adj=(1+len(ref)-np.searchsorted(nullmax,z,side='left'))/(1+len(ref))
    omnibus=(1+len(ref)-np.searchsorted(nullmax,z.max(axis=1),side='left'))/(1+len(ref))
    return p,adj,omnibus
def decay(ct):
    glyphs=np.array([ct[b][t] for b,t in CELLS]);out=[]
    for lo,hi in [(0,24),(24,48),(48,83),(83,136)]:
        use=(TIMES>=lo)&(TIMES<hi);t=TIMES[use];y=glyphs[use];ng=np.bincount(y,minlength=N);present=ng>0
        ex=np.bincount(t%3,minlength=3)/len(t);obs=np.bincount(y*3+t%3,minlength=N*3).reshape(N,3);expected=ng[:,None]*ex
        chi=float(np.sum((obs[present]-expected[present])**2/expected[present]))
        phase=np.exp(-2j*np.pi*28*t/N);mu=phase.mean();z=np.zeros(N,dtype=complex);np.add.at(z,y,phase)
        power=float(np.sum(abs(z[present]-ng[present]*mu)**2/ng[present])/(1-abs(mu)**2))
        out.append(dict(lo=lo,hi=hi,nodes=len(t),mod3=chi,fourier28=power))
    return out

def pilot():
    clock('stage1_pilot_before')
    protocol=read(R/'PROTOCOL.json')
    for p in protocol['code_pins']:assert pin(ROOT/p['path'])==p
    corpus=corpora();summary=[];manifest=[]
    for ai,(lang,model) in enumerate(itertools.product(('en','fi'),('P','T'))):
        tag=f'{lang}_{model}';clock('stage1_arm_'+tag);b=arm_base(ai)
        if (R/('ARM_'+tag+'.json')).exists():
            summary.append(read(R/('ARM_'+tag+'.json')));continue
        refs=[]
        for purpose,count,offset in [('cal',NCAL,2000000),('ref',NREF,3000000)]:
            rows=[];metas=[]
            for i in range(count):
                ct,meta,answer=plant(corpus,lang,model,'C0nd',b+offset+i,i)
                rows.append(statistics(ct));metas.append(meta)
                if i%256==0:clock(f'{tag}_{purpose}_{i}')
            refs.append(np.asarray(rows));manifest.append(save_rows(tag+'_'+purpose,rows))
            write(G/(tag+'_'+purpose+'_meta.json'),metas)
        cal,ref=refs;arms=[]
        for li,law in enumerate(LAWS):
            clock('pilot_'+tag+'_'+law);rows=[];metas=[];curves=[]
            for i in range(10):
                seed=b+1000000+10000*li+i
                ct,meta,answer=plant(corpus,lang,model,'L1249' if law=='SHUFFLE' else law,seed,i)
                if law=='SHUFFLE':ct,tries=shuffle_positions(ct,seed+6000000);meta['shuffle_attempts']=tries;meta['law']='SHUFFLE'
                rows.append(statistics(ct));curves.append(decay(ct));metas.append(meta)
                write(G/(f'{tag}_{law}_{i}.json'),dict(ciphertext=ct,metadata=meta,answer=answer))
            rows=np.asarray(rows);raw,adj,omni=correction(cal,ref,rows)
            manifest.append(save_rows(tag+'_'+law,rows))
            arms.append(dict(law=law,omnibus_detected=int(sum(omni<=.01)),omnibus_p=omni.tolist(),feature_detected=np.sum(adj<=.01,axis=0).tolist(),raw_p=raw.tolist(),corrected_p=adj.tolist(),median=np.median(rows,axis=0).tolist(),q05=np.quantile(rows,.05,axis=0).tolist(),q95=np.quantile(rows,.95,axis=0).tolist(),metadata=metas,depth_curves=curves))
        result=dict(language=lang,source_model=model,arms=arms,features=FEATURES,reference_quantiles=dict(q05=np.quantile(ref,.05,axis=0).tolist(),median=np.median(ref,axis=0).tolist(),q95=np.quantile(ref,.95,axis=0).tolist()),calibration=NCAL,references=NREF)
        dump('ARM_'+tag,result);summary.append(result)
    primary=[next(v for v in arm['arms'] if v['law']=='L1249') for arm in summary]
    common=np.min([v['feature_detected'] for v in primary],axis=0)
    pass_omni=all(v['omnibus_detected']>=8 for v in primary);pass_features=[FEATURES[j] for j in np.flatnonzero(common>=8)]
    powered=pass_omni or bool(pass_features)
    result=dict(powered=powered,omnibus_pass=pass_omni,common_feature_pass=pass_features,power_by_arm={f'{a["language"]}_{a["source_model"]}':next(v for v in a['arms'] if v['law']=='L1249')['omnibus_detected'] for a in summary},generic_power_by_arm={f'{a["language"]}_{a["source_model"]}':next(v for v in a['arms'] if v['law']=='GENERIC')['omnibus_detected'] for a in summary},single_feature_best_common=int(max(common)),features=FEATURES,stage2_authorized=powered,bulk_manifest=manifest,roundtrip_packets=4*(NCAL+NREF+len(LAWS)*10),characters_checked=4*(NCAL+NREF+len(LAWS)*10)*sum(L),eye_read=False)
    dump('STAGE1',result);clock('stage1_complete');print(json.dumps({k:v for k,v in result.items() if k not in ('features','bulk_manifest')},indent=2))

def eyes():
    clock('stage2_before')
    assert read(R/'STAGE1.json')['powered'],'POWER_GATE_STOP'
    assert not (R/'EYE.json').exists(),'ONE_EYE_MEASUREMENT_ONLY'
    corpus=corpora()
    for ai,(lang,model) in enumerate(itertools.product(('en','fi'),('P','T'))):
        tag=f'{lang}_{model}';b=arm_base(ai)
        for purpose,count,offset in [('Lcal',NCAL,6000000),('Lref',NREF,7000000)]:
            if (G/(tag+'_'+purpose+'.npy')).exists():continue
            rows=[]
            for i in range(count):
                ct,_,_=plant(corpus,lang,model,'L1249',b+offset+i,i);rows.append(statistics(ct))
                if i%256==0:clock(f'stage2_{tag}_{purpose}_{i}')
            save_rows(tag+'_'+purpose,rows)
    clock('stage2_one_eye_measurement_before')
    x=read(ROOT/'data/derived/messages.json')['messages']
    ct=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
    assert list(map(len,ct))==L and all(lcp(ct[i],ct[j])==d for i,j,d in PAIRS)
    values=statistics(ct);comparisons=[]
    for lang,model in itertools.product(('en','fi'),('P','T')):
        tag=f'{lang}_{model}';cal=np.load(G/(tag+'_cal.npy'));ref=np.load(G/(tag+'_ref.npy'));plants=np.load(G/(tag+'_L1249.npy'))
        raw,adj,omni=correction(cal,ref,values)
        lc=np.load(G/(tag+'_Lcal.npy'));lr=np.load(G/(tag+'_Lref.npy'))
        _,_,low=correction(-lc,-lr,-values)
        caltwo=np.concatenate((cal,-cal),axis=1);reftwo=np.concatenate((ref,-ref),axis=1);valtwo=np.concatenate((values,-values))
        _,_,two=correction(caltwo,reftwo,valtwo)
        direction=bool(np.any((adj[0]<=.01)&(np.median(plants,axis=0)>np.median(ref,axis=0))))
        comparisons.append(dict(arm=tag,omnibus_p=float(omni[0]),C0nd_two_sided_p=float(two[0]),L1249_lower_corrected_p=float(low[0]),L_direction=direction,raw_upper_p=raw[0].tolist(),corrected_upper_p=adj[0].tolist(),empirical_C0nd_upper_p=((1+np.sum(ref>=values,axis=0))/(len(ref)+1)).tolist(),L1249_q05=np.quantile(lr,.05,axis=0).tolist(),L1249_q95=np.quantile(lr,.95,axis=0).tolist()))
    robust=max(a['omnibus_p'] for a in comparisons)
    outcome='A' if robust<=.01 and all(a['L_direction'] for a in comparisons) else 'B' if all(a['C0nd_two_sided_p']>.05 and a['L1249_lower_corrected_p']<=.01 for a in comparisons) else 'C'
    dump('EYE',dict(one_measurement=True,values=values.tolist(),features=FEATURES,depth_curve=decay(ct),comparisons=comparisons,robust_C0nd_p=robust,outcome=outcome,p_floor=1/(NREF+1),key_fit=False,decoder=False))
    clock('stage2_complete');print('EYE',outcome,'p=',robust)
if __name__=='__main__':{'freeze':freeze,'pilot':pilot,'eyes':eyes}[sys.argv[1]]()
