"""Development selection and frozen fresh power tests; synthetic only."""
from el1287_common import *
import gzip
def packed(path,x):
    with gzip.open(path,'wt') as f:json.dump(x,f,separators=(',',':'),allow_nan=False)
def unpacked(path):
    with gzip.open(path,'rt') as f:return json.load(f)
def make(lang,law,i,phase,corpus):
    seed={'dev':1287100000000,'fresh':1287200000000,'reference':1287300000000}[phase]+(lang=='fi')*100000+i
    stem=f'{phase}_{lang}_{law}_{i:03d}'
    solver,answer=packet(law,lang,'T',seed,corpus,i%2);verify=roundtrip(solver,answer)
    path=G/'plants'/f'{stem}.json';write(path,dict(solver=solver,answer=answer,verification=verify))
    rows=candidates(solver['ciphertext']);cp=G/'plants'/f'{stem}_candidates.json.gz';packed(cp,rows)
    return dict(stem=stem,phase=phase,language=lang,law=law,index=i,seed=seed,book=answer['book'],packet=pin(path),candidates=pin(cp),roundtrip=verify),solver,answer,rows
def dev():
    clock('stage1_before');corpus=corpora(R/'SOURCES_DEV.json')
    dump('DEV_PROTOCOL',dict(before_dev_plants=True,sources=pin(R/'SOURCES_DEV.json'),source_seeds='1287100000000 + I(FI)*100000 + index0..9, same text across laws; original1279 law-index key offset retained, W16 appended',laws=['L1249','W8','C0nd'],minside=6,minagree=2,d_grid=[4,8,12,16],m_grid=[4,6,8,10],threshold_rule='For each d,m and gap arm choose smallest threshold>=12 strictly greater than the largest SECOND spurious-link score in any dev C0nd/shuffle/wrong-offset packet. Then maximize total L1249 recovered-parent count; tie: fewer negative links, smaller d, larger m, larger threshold.',null='One opening-preserving frequency/no-double legal-swap shuffle for every plant; wrong-offset pool is same plant excluding zero and all nominal S3 offsets. At most ONE spurious link in EVERY negative packet, not merely a mean. C0nd true edited-copy links are not labelled spurious.',recall='Original1279 single-hit>=24-cell overlap baseline; augmented counts union baseline hits and >=24 distinct nominal cells in linked segments, excluding gaps.',score='Composite log LR: each side is uniform permutation-copy pattern vs N-state no-double iid Markov chance; add Bernoulli agreement LR on common domain cards, alternative p=1-d/83 vs chance1/83. It is a model score, never an analytic p-value. Empirical packet nulls calibrate selection.',stages_0_2_synthetic_only=True))
    index=[]
    for lang in ('en','fi'):
      for law in ('L1249','W8','C0nd'):
       for i in range(10):
        clock('stage1_packet_before',language=lang,law=law,index=i)
        meta,s,a,cs=make(lang,law,i,'dev',corpus)
        nc=null_shuffle(s['ciphertext'],meta['seed']+880000+LAWS.index(law)*10000)
        ns=candidates(nc);np=G/'plants'/f"{meta['stem']}_null.json.gz";packed(np,ns)
        meta.update(null_candidates=pin(np));index.append(meta)
    dump('DEV_INDEX',index);clock('stage1_generation_checkpoint',plants=len(index),shuffles=len(index))
    tune=[]
    for gap in (2,4):
      for d in (4,8,12,16):
       for m in (4,6,8,10):
        negatives=[];positive=[]
        for z in index:
            packet_data=read(ROOT/z['packet']['path']);s=packet_data['solver'];pt=packet_data['answer']['plaintext']
            cs=unpacked(ROOT/z['candidates']['path']);ns=unpacked(ROOT/z['null_candidates']['path'])
            all_links=scored(cs,d,m,12,gap)
            if z['law']=='L1249':positive.append((z,s,pt,all_links))
            if z['law']=='C0nd':negatives.append([q for q in all_links if not truth_link(q,pt)])
            negatives.append(scored(ns,d,m,12,gap));negatives.append(scored(wrong_offset(cs),d,m,12,gap))
        second=max((q[1]['score'] for q in negatives if len(q)>1),default=12-1e-6)
        threshold=max(12,second+1e-7)
        recall_sum=0;true_sum=0
        for z,s,pt,links in positive:
            accepted=[q for q in links if q['score']>=threshold]
            met,_=metrics(s['ciphertext'],s['detected_windows'],accepted,pt)
            recall_sum+=met['linked_found'];true_sum+=len(accepted)-met['spurious']
        negative_counts=[sum(q['score']>=threshold for q in qs) for qs in negatives]
        assert max(negative_counts,default=0)<=1
        tune.append(dict(maxgap=gap,d=d,m=m,threshold=threshold,L1249_found_total=recall_sum,L1249_parents_total=360,true_links=true_sum,negative_packets=len(negative_counts),negative_links=sum(negative_counts),max_spurious_per_negative=max(negative_counts,default=0)))
        print('TUNE',tune[-1],flush=True)
    settings={}
    for gap in (2,4):
        options=[z for z in tune if z['maxgap']==gap]
        best=max(options,key=lambda z:(z['L1249_found_total'],-z['negative_links'],-z['d'],z['m'],z['threshold']))
        settings[str(gap)]={k:best[k] for k in ('d','m','threshold','maxgap')}
    dump('TUNING',dict(menu=tune,selected=settings))
    result=[]
    for z in index:
        p=read(ROOT/z['packet']['path']);s=p['solver'];pt=p['answer']['plaintext'];cs=unpacked(ROOT/z['candidates']['path']);ns=unpacked(ROOT/z['null_candidates']['path'])
        arms={}
        for arm,setting in settings.items():
            links=scored(cs,**setting);met,_=metrics(s['ciphertext'],s['detected_windows'],links,pt)
            met.update(shuffle_links=len(scored(ns,**setting)),wrong_offset_links=len(scored(wrong_offset(cs),**setting)))
            arms[arm]=met
        result.append(dict(language=z['language'],law=z['law'],index=z['index'],arms=arms))
    dump('STAGE1',dict(rows=result,selected=settings,summary=summary(result)))
    clock('stage1_checkpoint',settings=settings,summary=summary(result))

def summary(rows):
    out=[]
    for lang in ('en','fi'):
      for law in TEST_LAWS:
       for arm in ('2','4'):
        data=[r['arms'][arm] for r in rows if r['language']==lang and r['law']==law and r.get('phase')!='reference']
        if not data:continue
        stats={k:dict(mean=sum(z[k] for z in data)/len(data),range=[min(z[k] for z in data),max(z[k] for z in data)],spread=spread([z[k] for z in data])) for k in ('baseline_found','linked_found','baseline_spurious_windows','baseline_extra_windows','links','linked_direct_arrows','spurious','shuffle_links','wrong_offset_links','agreement_cards') if all(k in z for z in data)}
        out.append(dict(language=lang,law=law,arm=arm,cases=len(data),statistics=stats))
    return out
def freeze():
    clock('stage2_freeze_before')
    assert read(R/'ALIAS_CHECK.json')['passed']
    selected=read(R/'TUNING.json')['selected']
    protocol=dict(version='el1287-v1',frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),settings=selected,minside=6,minagree=2,stage1=pin(R/'STAGE1.json'),dev_protocol=pin(R/'DEV_PROTOCOL.json'),sources=pin(R/'SOURCES_FRESH.json'),alias_check=pin(R/'ALIAS_CHECK.json'),code=[pin(p) for p in sorted((ROOT/'scripts').glob('el1287_*'))],inputs=read(R/'PINS.json')['inputs'],seeds=dict(fresh='1287200000000 + I(FI)*100000 + index0..9',reference='1287300000000 + I(FI)*100000 + index0..199'),fresh_counts='10 EN+10 FI per L1249/W8/W16/C0nd;200 C0nd references per language; all T(q3/4), S3 geometry, alternate fresh books',primary='Accepted links per packet; linked distinct direct arrows secondary. Primary gap<=2; gap<=4 separately selected descriptive arm. Strict L1249 exceedance of type7 empirical95 C0nd reference threshold in>=8/10 EACH language required. Secondary arrow power reported separately.',agreement='1286 local detected direct common-card agreement, pooling accepted primary-arm links with gap<=2. Uniform without replacement at S3=12 and U=27 common-card observations; references must supply200 valid cases per language, missing plants fail. Strict L1249 sampled agreement>reference95 in>=8/10 each language. Acceptance selection bias retained identically in references. Conditional S3 source geometry, not U-faithful generation.',eye='Only if primary Stage2 powered; one frozen public measurement, no names/text/key fitting. At least200 opening-preserving no-double frequency shuffles, wrong offsets descriptive. Plus-one empirical upper-tail p for primary count, no model-wide rejection or width bound. Branches remain optional and separate.',nulls='For every fresh plant a matched shuffle and wrong-offset pool; all offsets declared before fresh plants. Shuffles preserve every per-message glyph frequency and all measured opening-prefix cells; 100*length symmetric legal transposition attempts per row, finite chain not an exact-uniform claim.',power_rule='If Stage2 primary is unpowered, stop with no Eye read, run or extension arrows. No fallback selection or retuning.',limits=dict(total_seconds=10800,stage0_seconds=1800,stage1_seconds=2400,stage2_seconds=3000,max_workers=1,max_processes=2),framing='Nine public bodies c1..end; c0 omitted as public metadata. A27 accent-folded a-z plus space, reset83 random deck, readers3a, emit then D<-D Ua; selected S3 synthetic branch only; original1279 law priors and seeds, W16 appended.')
    protocol['eye_agreement_rule']='Sample accepted primary-link pair-card bits at12/27 with seed1287500000000+target, only if enough Eye bits. If corresponding Stage2 agreement powered, conditional small-drift excess requires upper plus-one p times4<.05 in BOTH languages (two targets x two languages). Otherwise no calibrated excess/no verdict; no law exclusion. These are count targets, not U-faithful source calibration.'
    dump('PROTOCOL',protocol);clock('stage2_frozen',settings=selected)
def fresh():
    clock('stage2_before');p=read(R/'PROTOCOL.json')
    for z in p['code']:assert pin(ROOT/z['path'])==z,'FROZEN_CODE_CHANGED'
    corpus=corpora(R/'SOURCES_FRESH.json');rows=[];start=time.monotonic()
    jobs=[(lang,law,i,'fresh') for lang in ('en','fi') for law in TEST_LAWS for i in range(10)]+[(lang,'C0nd',i,'reference') for i in range(200) for lang in ('en','fi')]
    for k,(lang,law,i,phase) in enumerate(jobs):
        assert time.monotonic()-start<3000,'STAGE2_50_MINUTE_LIMIT'
        clock('stage2_packet_before',completed=k,language=lang,law=law,phase=phase)
        meta,s,a,cs=make(lang,law,i,phase,corpus);arms={}
        ns=candidates(null_shuffle(s['ciphertext'],meta['seed']+880000+LAWS.index(law)*10000)) if phase=='fresh' else None
        for arm,setting in p['settings'].items():
            links=scored(cs,**setting);met,bits=metrics(s['ciphertext'],s['detected_windows'],links,a['plaintext'])
            met.update(shuffle_links=len(scored(ns,**setting)) if ns is not None else 0,wrong_offset_links=len(scored(wrong_offset(cs),**setting)))
            met['samples']={str(target):sum(random.Random(meta['seed']+target*1000).sample(bits,target))/target if len(bits)>=target else None for target in (12,27)}
            arms[arm]=met
        row=dict(**meta,arms=arms);rows.append(row)
        with (G/'FRESH_ROWS.jsonl').open('a') as f:f.write(json.dumps(row,allow_nan=False)+'\n')
        if k%20==19:dump('PROGRESS',dict(completed=len(rows),last=row['stem']))
    write(G/'FRESH_INDEX.json',rows)
    dump('FRESH_INDEX',dict(bulk=pin(G/'FRESH_INDEX.json'),packets=len(rows),answers_ignored=True))
    import csv
    with (R/'FRESH_METRICS.csv').open('w') as f:
        keys=['phase','language','law','index','seed','arm','baseline_found','linked_found','links','linked_direct_arrows','spurious','shuffle_links','wrong_offset_links','agreement_cards','agreements','baseline_spurious_windows','baseline_extra_windows','sample12','sample27']
        cw=csv.DictWriter(f,fieldnames=keys);cw.writeheader()
        for row in rows:
            for arm,met in row['arms'].items():
                cw.writerow({**{k:row[k] for k in keys[:5]},'arm':arm,**{k:met[k] for k in keys[6:-2]},'sample12':met['samples']['12'],'sample27':met['samples']['27']})
    powers=[];agreements=[]
    for lang in ('en','fi'):
      refs=[r for r in rows if r['language']==lang and r['phase']=='reference'];plants=[r for r in rows if r['language']==lang and r['phase']=='fresh' and r['law']=='L1249']
      for arm in ('2','4'):
       for stat in ('links','linked_direct_arrows'):
        threshold=spread([r['arms'][arm][stat] for r in refs])[2];wins=sum(r['arms'][arm][stat]>threshold for r in plants)
        powers.append(dict(language=lang,arm=arm,statistic=stat,reference_cases=len(refs),reference95=threshold,L1249_exceedances=wins,powered=wins>=8 and len(refs)>=200))
       for target in (12,27):
        vals=[r['arms'][arm]['samples'][str(target)] for r in refs];good=[v for v in vals if v is not None];threshold=spread(good)[2] if good else None
        wins=sum(r['arms'][arm]['samples'][str(target)] is not None and threshold is not None and r['arms'][arm]['samples'][str(target)]>threshold for r in plants)
        agreements.append(dict(language=lang,arm=arm,target=target,reference_valid=len(good),reference_missing=len(vals)-len(good),reference95=threshold,L1249_qualified=sum(r['arms'][arm]['samples'][str(target)] is not None for r in plants),L1249_exceedances=wins,powered=len(good)>=200 and wins>=8))
    primary=all(x['powered'] for x in powers if x['arm']=='2' and x['statistic']=='links')
    agreement_power={str(t):all(x['powered'] for x in agreements if x['arm']=='2' and x['target']==t) for t in (12,27)}
    dump('STAGE2',dict(complete=len(rows)==480,packets=len(rows),roundtrips=len(rows),characters=len(rows)*sum(L),summary=summary(rows),power=powers,primary_powered=primary,agreement_power=agreements,agreement_powered=agreement_power,eye_authorized_by_this_test=primary))
    if not primary:
        dump('STAGE3',dict(status='SKIPPED_UNPOWERED',reason='Binding Stage2 instruction: stop when primary detector power fails; no Eye read/measurement.',eye_links=None,arrows_added=0))
        dump('LINKED_CONTRACT',dict(version='el1287-v1',status='NO_VERDICT_UNPOWERED',optional=True,necessary_only=True,branches={'S3':{'links':[]},'U':{'links':[]}},new_arrows=0,reason='No Eye run under Stage2 stopping rule. No hard solver constraint.'))
    clock('stage2_checkpoint',primary_powered=primary,agreement_powered=agreement_power,packets=len(rows))
if __name__=='__main__':{'dev':dev,'freeze':freeze,'fresh':fresh}[sys.argv[1]]()
