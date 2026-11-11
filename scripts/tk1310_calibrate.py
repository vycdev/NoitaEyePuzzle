"""Frozen, single-worker blind copy/repair pipeline on Eye-faithful plants."""
from tk1310_run import *
from scipy.stats import beta
import statistics

LAWS_USED=('L1249','W8','C0nd')
RULES=('a_selected','b_intersection','c_random')

def cp(k,n):
    if not n:return [0.,1.]
    return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),
            1. if k==n else float(beta.ppf(.975,k+1,n-k))]

def freeze():
    clock('stage2_before');assert read(R/'STAGE1.json')['passed']
    p=dict(version='tk1310-v1',frozen_before_plants=True,laws=LAWS_USED,languages=['en','fi'],sources=['P','T'],q=.5,
           source_books=pin(ROOT/'results/eyegeom_1279_20261110/SOURCES.json'),
           source_scope='Reuse exact1279 four public prose works; none of1298 reserved works. Fresh seeds. No book-independence claim.',
           construction='Exact1279 simultaneous full S3 copy/background projection, then its two different-letter punctures(6,70)/(7,83). P independent prose, T1274 with q1/2; no rejection or resampling. Two punctures are the1279 protocol anchor, not an estimated Eye edit rate.',
           blind_input='Only ciphertext, measured openings, frozen1267 S3 background coordinates; no true letters, edits, nominal windows, key or upper bound enter repair.',
           detector='Frozen1279/core751 exact detector, unchanged thresholds, all detected windows retained.',
           repair='Exact1267 physical endpoint cardinality and chart closure; enumerate5000 or20seconds. Minimum unresolved is pipeline failure; complete minimum but capped alternatives is reported. No planted upper bound.',
           rules=dict(a_selected='Max retained equality rank, distinct asserted pairs, raw window offsets, then lexicographically first edits, exactly1267/1279. Over listed optima if capped.',
                      b_intersection='Pairs tied in every enumerated minimum repair. Exact all-minimum core only if complete. Capped cases remain explicitly listed-only; no certification or passing-rule claim from a capped case.',
                      c_random='Uniform among listed minimum repairs, independent Random(1310030000000+plant_id); exact uniform among all only if complete.'),
           ties='All unordered position pairs in the transitive class partition, including fixed background; wrong iff true letters differ. Also report independent tie rank and pair error fraction per plant.',
           pilot='10 per law/language, alternating P/T (5 each);60 total, seeds1310010000000+language*1e8+model*1e7+index. Pilot excluded from main.',
           main='Aim>=200 per law/language, balanced P/T, one worker, time-sized after pilot; seeds1310020000000+language*1e8+model*1e7+index; common source across laws, distinct key seeds inherited1279.',
           pilot_gate='>=90% exact minima overall and each law/language. Projected95% halfwidth for mean per-plant wrong-pair fraction <=.02 at planned main n, using1.96*pilotSD/sqrt(n), each rule/law/language/source. Also report projected exact binomial intervals for any-wrong incidence; no precision claim for that distinct estimand.',
           main_success='Observed zero-wrong-pair share>=.95 in EVERY law/language/source arm, complete pipelines and no capped enumeration;95% exact binomial intervals reported separately. No model-transfer guarantee.',
           features='Descriptive pair-error fractions by distance to actual synthetic puncture(0,1-2,3-7,8+), endpoint body pair, longest direct detected window(24-29,30-39,40+,transitive-only). Not independent observations or heldout prediction.',
           outputs='Hash blind repair/tie partitions before consulting planted text; retain per-plant summaries and hashes, no packets.',
           start=START.isoformat(),recovery_gate_credit=0,no_eye_key_fit=True)
    p['code_pins']=[pin(p) for p in sorted((ROOT/'scripts').glob('tk1310_*'))]
    dump('PROTOCOL',p);clock('stage2_frozen',sha256=pin(R/'PROTOCOL.json')['sha256'])

def blind(ct,plant_id):
    found=discover(ct);ws=[dict(w,id=k) for k,w in enumerate(found)]
    base=geometry()['S3']['fixed_background'];inst=Instance(ct,ws,base)
    assert len(inst.atoms)<=4096,'NATIVE_SUPPORT_CAPACITY'
    fitted=inst.solve(cap=20,enumerate_cap=5000,verify_each=False)
    if fitted['minimum'] is None:
        return dict(status='UNRESOLVED_MINIMUM',lower=fitted['lower'],seconds=fitted['seconds'],windows=len(ws)),None,ws
    opts=fitted['optimal_sets'];core=None;best=None;best_order=None;counts=[]
    # Build each branch independently. Intersection refines labels; no union
    # of punctures or different branch equalities is ever asserted.
    for edits in opts:
        groups=build(ws,base,edits);v=labels(groups);core=v if core is None else meet(core,v)
        holes=set(map(tuple,edits));pairs=set();units=0
        for w in ws:
            for k in range(w['n']):
                a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
                if a not in holes and b not in holes:units+=1;pairs.add((a,b))
        order=(len(groups),-len(pairs),-units,edits)
        if best_order is None or order<best_order:best_order=order;best=groups;best_edits=edits
    random_edits=random.Random(1310030000000+plant_id).choice(opts)
    partitions=dict(a_selected=best,b_intersection=from_labels(core),c_random=build(ws,base,random_edits))
    output=dict(status='EXACT_MINIMUM',minimum=fitted['minimum'],lower=fitted['lower'],seconds=fitted['seconds'],windows=len(ws),
                alternatives=len(opts),enumeration=fitted['enumeration'],enumeration_capped=fitted['enumeration']!='COMPLETE',
                selected_edits=best_edits,random_edits=random_edits,blind_sha256=sha(partitions),
                alternatives_sha256=sha(opts),selected_native_check=inst.oracle(best_edits)['close'])
    assert output['selected_native_check']
    return output,partitions,ws

def score(groups,text,ws,features=False):
    pairs=allpairs(groups);wrong={(a,b) for a,b in pairs if text[CELLS[a][0]][CELLS[a][1]]!=text[CELLS[b][0]][CELLS[b][1]]}
    out=dict(**summary(groups),wrong_pairs=len(wrong),wrong_pair_fraction=len(wrong)/len(pairs) if pairs else 0.,zero_wrong=not wrong)
    if features:
        direct={}
        for w in ws:
            for k in range(w['n']):
                a,b=sorted((OFF[w['i']]+w['s']+k,OFF[w['j']]+w['t']+k));direct[a,b]=max(direct.get((a,b),0),w['n'])
        holes=geometry()['S3']['edit_cells'];bins=collections.defaultdict(lambda:[0,0])
        for a,b in pairs:
            distance=min([abs(CELLS[p][1]-t) for p in (a,b) for body,t in holes if body==CELLS[p][0]] or [10000])
            db='0' if distance==0 else '1-2' if distance<=2 else '3-7' if distance<=7 else '8+'
            length=direct.get((a,b),0);lb='transitive/background' if not length else '24-29' if length<30 else '30-39' if length<40 else '40+'
            for feature,value in [('distance',db),('body_pair',f'{CELLS[a][0]}:{CELLS[b][0]}'),('window_length',lb)]:
                bins[f'{feature}|{value}'][0]+=1;bins[f'{feature}|{value}'][1]+=(a,b) in wrong
        out['features']=dict(bins)
    return out

def aggregate(rows):
    arms=[]
    for law,lang,model in itertools.product(LAWS_USED,('en','fi'),('P','T')):
        rr=[r for r in rows if (r['law'],r['language'],r['source'])==(law,lang,model)]
        if not rr:continue
        row=dict(law=law,language=lang,source=model,total=len(rr),successful=sum(r['pipeline']['status']=='EXACT_MINIMUM' for r in rr),rules={})
        for rule in RULES:
            vv=[r['rules'][rule] for r in rr if rule in r.get('rules',{})];n=len(vv)
            if not n:continue
            zero=sum(v['zero_wrong'] for v in vv);row['rules'][rule]=dict(n=n,zero_wrong=zero,zero_wrong_share=zero/n,zero_wrong95=cp(zero,n),
                mean_wrong_pairs=statistics.mean(v['wrong_pairs'] for v in vv),mean_wrong_pair_fraction=statistics.mean(v['wrong_pair_fraction'] for v in vv),
                mean_free_classes=statistics.mean(v['free_classes'] for v in vv),mean_pairs=statistics.mean(v['tied_pairs'] for v in vv),
                mean_independent_ties=statistics.mean(v['independent_ties'] for v in vv),
                enumeration_caps=sum(r['pipeline'].get('enumeration_capped',False) for r in rr))
        arms.append(row)
    pooled={}
    for rule in RULES:
        vv=[r['rules'][rule] for r in rows if rule in r.get('rules',{})];n=len(vv)
        if not n:continue
        zero=sum(v['zero_wrong'] for v in vv)
        pooled[rule]=dict(n=n,zero_wrong=zero,zero_wrong_share=zero/n,zero_wrong95=cp(zero,n),
                         mean_wrong_pairs=statistics.mean(v['wrong_pairs'] for v in vv),mean_free_classes=statistics.mean(v['free_classes'] for v in vv),
                         mean_wrong_pair_fraction=statistics.mean(v['wrong_pair_fraction'] for v in vv))
    return dict(plants=len(rows),arms=arms,pooled=pooled)

def campaign(stage):
    clock(f'{stage}_before');p=read(R/'PROTOCOL.json')
    for f in p['code_pins']:assert pin(ROOT/f['path'])==f,('FROZEN_CODE_CHANGED',f['path'])
    corpus=corpora();rows=[];path=G/f'{stage}.jsonl'
    assert not path.exists(),'DO_NOT_OVERWRITE_COHORT'
    if stage=='pilot':per_source=5
    else:
        pilot=read(R/'PILOT.json');assert pilot['gate_passed'];per_source=pilot['planned_main_per_source']
    tstart=time.monotonic()
    for index in range(per_source):
        for lang,model,law in itertools.product(('en','fi'),('P','T'),LAWS_USED):
            clock(f'{stage}_plant_before',completed=len(rows),law=law,language=lang,source=model)
            seed=(1310010000000 if stage=='pilot' else 1310020000000)+(lang=='fi')*10**8+(model=='T')*10**7+index
            solver,answer=packet(law,lang,model,seed,corpus,index%2,q=.5)
            rt=roundtrip(solver,answer)
            pipeline,partitions,ws=blind(solver['ciphertext'],(stage=='main')*1000000+index*12+list(itertools.product(('en','fi'),('P','T'),LAWS_USED)).index((lang,model,law)))
            row=dict(law=law,language=lang,source=model,index=index,seed=seed,pipeline=pipeline,roundtrip=rt)
            # The exact partition receipt is sealed before inspecting truth.
            with (G/f'{stage}_seals.jsonl').open('a') as f:f.write(json.dumps(dict(seed=seed,law=law,pipeline=pipeline),sort_keys=True)+'\n')
            if partitions is not None:row['rules']={rule:score(groups,answer['plaintext'],ws,features=stage=='main') for rule,groups in partitions.items()}
            rows.append(row)
            with path.open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
            clock(f'{stage}_plant_checkpoint',completed=len(rows),minimum=pipeline.get('minimum'),alternatives=pipeline.get('alternatives'),capped=pipeline.get('enumeration_capped'))
    result=aggregate(rows);result['seconds']=time.monotonic()-tstart
    if stage=='pilot':
        elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();budget=max(0,9000-elapsed-900)
        # Main per-source100 gives200 per law/language; keep twelve arms equal.
        forecast=result['seconds']/len(rows);planned=max(1,min(100,int(budget/max(.001,forecast)/12)))
        result['planned_main_per_source']=planned;result['forecast_seconds_per_plant']=forecast
        precision=[]
        for arm in result['arms']:
            for rule in RULES:
                vv=[r['rules'][rule] for r in rows if all(r[k]==arm[v] for k,v in [('law','law'),('language','language'),('source','source')]) and rule in r.get('rules',{})]
                if len(vv)<2:half=1.
                else:half=1.96*statistics.stdev(v['wrong_pair_fraction'] for v in vv)/math.sqrt(planned)
                wrong=sum(not v['zero_wrong'] for v in vv);n=len(vv);projected=round(planned*wrong/n) if n else 0
                precision.append(dict(law=arm['law'],language=arm['language'],source=arm['source'],rule=rule,
                                      mean_pair_fraction_projected_halfwidth=half,any_wrong_projected95=cp(projected,planned)))
        result['precision']=precision
        success=sum(r['pipeline']['status']=='EXACT_MINIMUM' for r in rows)
        result['pipeline_success_fraction']=success/len(rows)
        by_ll=[[r for r in rows if r['law']==law and r['language']==lang] for law,lang in itertools.product(LAWS_USED,('en','fi'))]
        result['gate_passed']=success>=.9*len(rows) and all(sum(r['pipeline']['status']=='EXACT_MINIMUM' for r in rr)>=.9*len(rr) for rr in by_ll) and all(v['mean_pair_fraction_projected_halfwidth']<=.02 for v in precision)
        result['precision_caveat']='Pilot-based precision forecast is for mean per-plant wrong-pair fraction, not probability of any wrong tie. Exact binomial zero-wrong intervals are always reported.'
    dump('PILOT' if stage=='pilot' else 'MAIN',result)
    clock(f'{stage}_checkpoint',plants=len(rows),gate=result.get('gate_passed'),pooled=result['pooled'])

if __name__=='__main__':
    action=sys.argv[1]
    if action=='freeze':freeze()
    else:campaign(action)
