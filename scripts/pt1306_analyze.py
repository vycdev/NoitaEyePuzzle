"""Frozen marginal precision hand-off, geometry checks and random-cell controls."""
from pt1306_run import *
import csv

def compact(p,x):Path(p).write_text(json.dumps(x,separators=(',',':'),sort_keys=True,allow_nan=False)+'\n')
def feature_counts(cells):
    out=np.zeros(16,dtype=int)
    for v in cells:
        bs=[14,15] if v['already_tied'] else [14,0,1+v['run_bin'],5+v['distance_bin'],9+v['position_bin'],12+int(v['anchored_endpoint'])]
        for b in bs:out[b]+=1
    return out

def analyze():
    clock('stage3_before');pilot=read(R/'PILOT.json');assert pilot['passed'];models=[];rows=[];profiles=[]
    # Policy has been frozen and pilot-selected before these new Eye features.
    cells=measure(eye());assert len(cells)==98
    assert [{k:v[k] for k in ('i','j','position','glyph','L','distance')} for v in cells]==read(G/'replayed_cells.json')
    ec=feature_counts(cells)
    dump('EYE_FEATURES',dict(cells=cells,counts=dict(zip(BIN_NAMES,map(int,ec))),note='Measured once after protocol/pilot freeze. Count profiles are sanity checks, not a fitted model selection or a joint goodness-of-fit test.'))
    maxwidth=0
    for mi,m in enumerate(read(R/'MAIN_MANIFEST.json')):
        agg=read(ROOT/m['aggregate']['path']);a=np.fromfile(ROOT/m['binary']['path'],dtype='<u2').reshape(-1,16,2)
        estimates=[estimate(v) for v in agg['bins']]
        for b in [0]+[i+1 for i,use in enumerate(pilot['backoff_use_run_bin'][m['law']]) if use]:
            width=estimates[b]['working95'][1]-estimates[b]['working95'][0];maxwidth=max(maxwidth,width)
            assert width<=.1,('MAIN_UNPOWERED_INTERVAL',mi,b,width)
        model=dict(index=mi,law=m['law'],language=m['language'],source=m['source'],q=None if m['source']=='P' else int(m['source'][1:])/8,N=m['N'],retained=m['law'] in ('L1249','W4','W8'),heavier_probe=m['law']=='W16',control=m['law']=='C0nd')
        models.append(model)
        pr=[]
        for k,name in enumerate(BIN_NAMES):
            values=a[:,k,0];es=estimates[k]
            profile=dict(bin=name,eye=int(ec[k]),mean=float(values.mean()),central95=np.quantile(values,[.025,.975],method='inverted_cdf').astype(int).tolist(),lower_plusone=float((1+(values<=ec[k]).sum())/(len(values)+1)),upper_plusone=float((1+(values>=ec[k]).sum())/(len(values)+1)))
            pr.append(profile)
            rows.append(dict(**model,bin=name,cells_per_plant=float(values.mean()),**es))
        profiles.append(dict(**model,bins=pr,aucs={f:auc(h) for f,h in zip(FEATURES,agg['hist'])}))
        for v in cells:
            b=1+v['run_bin'] if pilot['backoff_use_run_bin'][m['law']][v['run_bin']] else 0
            e=estimates[b]
            if v['already_tied']:p=1.;ci=[1.,1.];name='selected_branch_exact'
            else:p=e['precision'];ci=e['working95'];name=BIN_NAMES[b]
            assert p is not None
            v.setdefault('models',[]).append(dict(model=mi,precision=p,working95=ci,estimator_bin=name))
    for v in cells:
        v['id']=f"{v['i']}-{v['j']}:{v['position']}"
        retained=[r for r in v['models'] if models[r['model']]['retained']]
        plus=[r for r in v['models'] if models[r['model']]['retained'] or models[r['model']]['heavier_probe']]
        v['robust_precision']=min(r['precision'] for r in retained)
        v['robust_lower95']=min(r['working95'][0] for r in retained)
        v['robust_precision_with_W16']=min(r['precision'] for r in plus)
        v['robust_lower95_with_W16']=min(r['working95'][0] for r in plus)
        v['hard']=v['robust_precision']>=.97
        v['hard_with_W16']=v['robust_precision_with_W16']>=.97
        v.pop('true')
    hard=[v for v in cells if v['hard']]
    br=geometry()['S3'];ci={tuple(c):k for k,g in enumerate(br['classes']) for c in g}
    forbidden=set()
    # At a shared-reset opening fork, distinct outputs certify distinct letters.
    for i,j,d in PAIRS:forbidden.add(tuple(sorted((ci[i,d],ci[j,d]))))
    # More generally identical known class-prefixes put emissions in the same
    # state. Distinct glyphs there certify distinct hidden letters.
    byprefix=collections.defaultdict(list);ct=eye()
    for b,rr in enumerate(ct):
        pref=[]
        for t,g in enumerate(rr):byprefix[tuple(pref)].append((ci[b,t],g));pref.append(ci[b,t])
    for values in byprefix.values():
        for (a,g),(b,h) in itertools.combinations(values,2):
            if g!=h:forbidden.add(tuple(sorted((a,b))))
    assert all(a!=b for a,b in forbidden)
    def merge(values):
        u=Union(651)
        for v in values:u.join(v['left_class'],v['right_class'])
        return 651-len({u.find(i) for i in range(651)}),sum(u.find(a)==u.find(b) for a,b in forbidden)
    removed,conflicts=merge(hard);assert conflicts==0,'HARD_SOURCE_DISEQUALITY_CONFLICT'
    edges=[[[v['i'],v['position']],[v['j'],v['position']]] for v in hard]
    # Replay exact right-action chart closure including the existing no-double
    # outputs. No assumption that adjacent plaintext letters differ is made:
    # all729 no-double allows plaintext aa.
    chart=independent(ct,[],br['fixed_background']+br['retained_copy_equalities']+edges)
    assert chart['survives'],'HARD_CHART_COLLISION'
    rng=random.Random(1306030000000);reductions=[];bad=0
    grouped=collections.Counter((v['i'],v['j'],v['distance_bin']) for v in hard)
    for k in range(1000):
        chosen=[]
        for (i,j,db),n in grouped.items():
            l=opening(i,j)
            pool=[t for t in range(l+1,min(L[i],L[j])) if (0 if t-l<=4 else 1 if t-l<16 else 2 if t-l<32 else 3)==db]
            assert len(pool)>=n
            for t in rng.sample(pool,n):chosen.append(dict(left_class=ci[i,t],right_class=ci[j,t]))
        red,con=merge(chosen);reductions.append(red);bad+=con>0
    percentile=100*(sum(v<removed for v in reductions)+.5*sum(v==removed for v in reductions))/1000
    control=dict(random_sets=1000,seed=1306030000000,set_size=len(hard),matching='Exact pair and frozen distance-from-fork bin, without replacement; uniformly sampled postfork aligned cells with d>=1, without equal-glyph conditioning.',observed_free_classes_removed=removed,percentile_midrank=percentile,random_min=min(reductions),random_max=max(reductions),random_mean=sum(reductions)/1000,random_central95=np.quantile(reductions,[.025,.975],method='inverted_cdf').astype(int).tolist(),random_histogram=dict(sorted(collections.Counter(reductions).items())),random_sets_with_known_disequality_conflict=bad,known_disequality_pairs=len(forbidden),hard_disequality_conflicts=conflicts,hard_chart_check=chart,no_double_note='No-double glyphs do not imply unequal adjacent hidden letters in this persistent-deck model. The exact selected-branch chart replay and shared-state glyph disequalities are checked; no invalid plaintext-aa prohibition is added.',scope='Necessary selected-branch consistency checks, not a complete legal-key existence certificate; the conditional precision threshold is not a proof of any new source equality.')
    dump('CLASS_CONTROL',control)
    handoff=dict(version='pt1306-v1',coordinates='1279 zero-based body clocks, position0=original c1 after marker removal',body_order=NAMES,branch='selected repaired S3 only',class_indexing='Index in EYE_GEOMETRY.json S3.classes, unchanged 0..650',class_pin=pin(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json'),conditional_on_retained_models=True,models=models,calibration=pin(R/'PILOT.json'),precision_definition=read(R/'PROTOCOL.json')['estimator'],warnings=['Marginal conditional precision, not authenticated hidden text or an independent product of probabilities.','P is included in the minimum and languages are separate models. C0nd is a control, excluded from robust minima.','Run3-4 and run5+ use overall nonredundant precision after the frozen pilot backoff. This does not estimate long-run-specific precision.','An exact selected-branch class tie is redundant; it removes no additional free class.'],cells=cells)
    compact(R/'SOFT_TIES.json',handoff)
    hardout={k:v for k,v in handoff.items() if k!='cells'}
    hardout.update(cells=[{k:v for k,v in r.items() if k!='models'} for r in hard],threshold=.97,hard_count=len(hard),new_class_merging_ties=sum(not v['already_tied'] for v in hard),free_classes_removed=removed,free_classes_remaining=651-removed,control=control)
    compact(R/'HARD_TIES.json',hardout)
    dump('CALIBRATION',dict(models=models,bins=BIN_NAMES,rows=rows,profile_comparisons=profiles,maximum_used_working95_width=maxwidth,interval_caveat=read(R/'PROTOCOL.json')['interval'],not_a_joint_eye_model_test=True))
    with (R/'CALIBRATION.csv').open('w') as f:
        keys=['law','language','source','bin','N','cells_per_plant','agree','true','false','precision','effective_packets']
        writer=csv.DictWriter(f,keys,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
    with (R/'PROFILE.csv').open('w') as f:
        writer=csv.DictWriter(f,['law','language','source','bin','eye','mean','central95','lower_plusone','upper_plusone']);writer.writeheader()
        for m in profiles:
            for r in m['bins']:writer.writerow(dict(law=m['law'],language=m['language'],source=m['source'],**r))
    summary=[]
    for law in LAWS:
        rs=[r for r in rows if r['law']==law and r['bin']=='nonredundant']
        sums=[sum(c['models'][m['index']]['precision'] for c in cells) for m in models if m['law']==law]
        summary.append(dict(law=law,nonredundant_precision_range=[min(r['precision'] for r in rs),max(r['precision'] for r in rs)],overall_planted_nonredundant_true=sum(r['true'] for r in rs),overall_planted_nonredundant_agree=sum(r['agree'] for r in rs),pooled_nonredundant_precision=sum(r['true'] for r in rs)/sum(r['agree'] for r in rs),cellwise_calibrated_sum_range=sums and [min(sums),max(sums)],note='Sums of marginal predictions over98 Eye cells are source-model summaries, not a recovered count or posterior interval.'))
    dump('SUMMARY',dict(stage0='PASS',pilot='PASS',feature_separation=pilot['feature_separation'],main_arms=len(models),main_plants=sum(m['N'] for m in models),plants_per_arm=pilot['main_size'],used_interval_max_width=maxwidth,eye_cells=98,redundant_exact_ties=sum(v['already_tied'] for v in cells),hard_count=len(hard),novel_hard_count=sum(not v['already_tied'] for v in hard),hard_with_W16_count=sum(v['hard_with_W16'] for v in cells),free_classes_removed=removed,free_classes_remaining=651-removed,control_percentile=percentile,law_precision=summary,robust_nonredundant_range=[min(v['robust_precision'] for v in cells if not v['already_tied']),max(v['robust_precision'] for v in cells if not v['already_tied'])],robust_nonredundant_with_W16_range=[min(v['robust_precision_with_W16'] for v in cells if not v['already_tied']),max(v['robust_precision_with_W16'] for v in cells if not v['already_tied'])],readable_eye_text=False,eye_key_fit=False,eye_decoder=False,load='SOFT_TIES.json for optional preferences; HARD_TIES.json contains only whatever the frozen threshold selects. Validate synthetic solver benefit before use; no Eye-run permission.'))
    clock('stage3_checkpoint',hard=len(hard),novel_hard=sum(not v['already_tied'] for v in hard),removed=removed,percentile=percentile)
if __name__=='__main__':analyze()
