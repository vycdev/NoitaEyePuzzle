from cb1252_common import *

def stage0():
    clock('stage0_before')
    paths=['results/overlap_1251_20261110/'+s+'.json'for s in ['REBUILT_CONTRACT','EYE_CENSUS','CENSUS_S3','CENSUS_U','WINDOWS','PINS']]
    paths+=['scripts/'+s+'.py'for s in ['oc1251_common','oc1251_closure','oc1251_census','cm1164_measure','tp1057_commute','ef1247_measure','ef1247_closure','ef1247_constraints','rs1248_common']]
    paths+=['notes/COMMUTE_20261107.md','notes/RETSPEC_20261110.md','notes/OVERLAP_20261110.md']
    pins=[pin(ROOT/p)for p in paths]
    for p in pins[:5]:assert p['source_commit'].startswith('e993ae0e5')
    m=survivors();dump('SURVIVORS',dict(maximal_surviving_sets=m,
       method='Regenerated all maximal satisfying sets from committed1251 monotone copy clauses; byte-pinned generated census lists also matched when locally available.',
       S3_count=len(m['S3']),U_count=len(m['U'])))
    dump('PINS',dict(start_utc=START.isoformat(),deadline_utc=(START+dt.timedelta(hours=3)).isoformat(),pins=pins,
        selected='All48 S3 maximal survivors, including unique12-window maximum; unique16-window U maximum. Direct squares additionally scanned on every736 U survivor to settle universal-witness question.',
        prior_exposure='All-nine public ciphertext previously exposed. Tests use public copy contracts, never decode or fit an Eye key. No held-out Eye prediction claimed.',
        owned=['scripts/cb1252_*','generated/cb1252','results/commute_backbone_1252_20261110','notes/COMMUTEBB_20261110.md','notes/EYE_FACTS.md','notes/pending/step1252_IDEAS_ROWS.md']))
    dump('PLAN',dict(exact_budget_seconds=8,eye_budget_seconds=30,
        power_rule='Separately per layout/language/test/noise: reject>=8/10 free plants and accept>=8/10 cyclic plants; CAPPED is neither rejection nor acceptance. Abelian acceptance also reported. No posthoc count threshold.',
        noiseless='10 EN and10 FI per kind (free,abelian,cyclic) per S3/U maximum backbone; paired sources, fresh keys.',
        edit_law='One physical different-letter substitution, uniformly sampled from cells covered by copies (half inside-overlap, half outside). All edited packets retained; closure-detected and undetected strata reported. Use measured1251 miss rates as separate mixture weights, never select a redraw by detector outcome.',
        call_method='Single-thread exact propagation and CP-SAT; a failed certified square is an immediate exact obstruction to both extension questions.',
        minimal_H_definition='Minimize permutation order, then moved-card count. Report cycle type only when a lower bound proves the constructive witness minimal; otherwise say minimum unknown.'))
    clock('stage0_complete',S3=48,U=736)

def witness_coordinates(square,classes):
    cc={c['id']:c for c in classes};out=dict(square);arrows=[]
    for mid,x,y in square['arrows']:
        c=cc[mid];observed=next((o['coordinates']for o in c['observed']if (o['x'],o['y'])==(x,y)),[])
        arrows.append(dict(map=mid,x=x,y=y,alignment={k:c[k]for k in ('i','s','j','t','n')},
            observed_coordinates=observed,provenance='literal emission coordinates'if observed else'least inverse-chart/constant-map closure; regenerate closed_maps'))
    out['arrows']=arrows;return out
def normalized_square(square,classes):
    cc={c['id']:c for c in classes}
    maps=[tuple(cc[k][p]for p in ('i','s','j','t','n'))for k in square['maps']]
    return tuple(maps+[square['x'],square['fg'],square['gf']])
def stage3():
    from cb1252_exact import tests
    from cb1252_controls import compact_tests
    clock('stage3_before');assert (R/'POWER.json').exists();ct=eye();assert list(map(len,ct))==L
    ws,contract=geometry();rows=[];common=None;all_s3_direct=True
    for selection in selections():
        name,tag,flags=[selection[k]for k in ('name','tag','flags')]
        cl=closed_maps(ct,[w for w in ws if w['id']in flags],contract[tag]['background']);assert cl['survives'],'STRONGER_CLOSURE_CONTRADICTION_REQUIRES_CERTIFICATE'
        sq=squares(cl['classes']);result=tests(cl['classes'],cap=30)
        pp=G/f'eye_{name}.json';write(pp,dict(selection=selection,closure=cl,squares=sq,tests=result))
        witnesses=[witness_coordinates(s,cl['classes'])for s in sq['failures']]
        # Prefer certificates whose four arrows all have direct observed cells.
        witnesses.sort(key=lambda s:(sum(not a['observed_coordinates']for a in s['arrows']),s['maps'],s['x']))
        rr=dict(selection,closed_classes=len(cl['classes']),closed_arrows=sum(len(c['arrows'])for c in cl['classes']),closure_rounds=cl['rounds'],
            direct_defined=sq['defined'],direct_failed=sq['failed'],first_failures=witnesses[:2],tests=compact_tests(result),
            shapes=[dict(id=c['id'],alignment={k:c[k]for k in ('i','s','j','t','n')},**{k:v for k,v in c['shape'].items()if k not in ('cycles','chains')})for c in cl['classes']],bulk=pin(pp,False))
        rows.append(rr)
        if tag=='S3':
            keys={normalized_square(s,cl['classes'])for s in sq['failures']}
            common=keys if common is None else common&keys;all_s3_direct&=bool(sq['failed'])
        print('eye',name,'windows',len(flags),'squares',sq['failed'],sq['defined'],'b',result['b']['status'],'c',result['c']['status'],flush=True)
        if len(rows)%8==0:clock('stage3_eye_checkpoint',rows=len(rows))
    # All736 union survivors: exact(a), also decisive(b)/(c) whenever it fails.
    mm=read(R/'SURVIVORS.json')['maximal_surviving_sets']['U'];uu=[];ucommon=None
    for index,flags in enumerate(mm):
        cl=closed_maps(ct,[w for w in ws if w['id']in flags],contract['U']['background']);assert cl['survives']
        sq=squares(cl['classes']);keys={normalized_square(s,cl['classes'])for s in sq['failures']}
        ucommon=keys if ucommon is None else ucommon&keys
        uu.append(dict(index=index,flags=flags,defined=sq['defined'],failed=sq['failed'],
            first_failure=witness_coordinates(sq['failures'][0],cl['classes'])if sq['failed']else None))
        if index%64==63:clock('stage3_union_scan_checkpoint',survivors=index+1)
    # A universal failed square across maximal sets remains conditional on a
    # maximal set being true. Empty/smaller true sets are closure-compatible.
    dump('EYE_RESULTS',dict(rows=rows,input_pin=pin(ROOT/'data/derived/messages.json'),
        body_order=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],
        S3_all48_direct_failed=all_s3_direct,
        S3_common_identical_squares=[list(k)for k in sorted(common)],
        U_all736_direct_failed=all(r['failed']for r in uu),U_common_identical_squares=[list(k)for k in sorted(ucommon)],
        quantifier='Tests reject specified literal-copy hypotheses, never authenticate them. Even failure on every maximal survivor does not exclude abelian moves under every subset: smaller or empty true-copy sets remain possible.'))
    write(G/'all_U_direct.json',uu)
    dump('ALL_U_DIRECT',dict(survivors=len(uu),with_failed_square=sum(bool(r['failed'])for r in uu),
        minimum_failed=min(r['failed']for r in uu),maximum_failed=max(r['failed']for r in uu),bulk=pin(G/'all_U_direct.json',False),
        common_identical_squares=[list(k)for k in sorted(ucommon)]))
    # Seek one small, identical premise/witness present in every maximal set.
    # Shared openings alone are used, omitting every nonopening mask premise.
    mm=read(R/'SURVIVORS.json')['maximal_surviving_sets'];cores={}
    tree=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
    opening=[[[i,t],[j,t]]for i,j,n in tree for t in range(n)]
    for tag in ('S3','U'):
        flags=sorted(set.intersection(*(set(s)for s in mm[tag])));found=[]
        for size in range(len(flags)+1):
            for ss in itertools.combinations(flags,size):
                cl=closed_maps(ct,[w for w in ws if w['id']in ss],opening);assert cl['survives']
                sq=squares(cl['classes'])
                if sq['failed']:
                    candidates=[witness_coordinates(s,cl['classes'])for s in sq['failures']]
                    candidates.sort(key=lambda s:(sum(not a['observed_coordinates']for a in s['arrows']),s['maps'],s['x']))
                    found.append(dict(flags=list(ss),defined=sq['defined'],failed=sq['failed'],witness=candidates[0],
                        all_arrows_observed=all(a['observed_coordinates']for a in candidates[0]['arrows'])))
            if found:break
        cores[tag]=dict(common_flags=flags,minimum_obstruction_size=size if found else None,minimum_cores=found,
            background='shared opening prefixes only; no nonopening mask',
            universal_scope='Every enumerated maximal survivor contains these flags. This does not authenticate their literal equality, or exclude smaller/empty true-copy subsets.')
    dump('COMMON_OBSTRUCTIONS',cores)
    clock('stage3_complete',primary=len(rows),union_scan=len(uu))

def mixtures():
    clock('stage2_mixture_before');rows=read(G/'pilot_rows.json');out=[];weights=[]
    inherited=read(ROOT/'results/overlap_1251_20261110/PILOT.json')['summary']
    for tag,lang,kind in itertools.product(('S3','U'),('en','fi'),('free','abelian','cyclic')):
        probabilities={region:1-next(r for r in inherited if r['selection']==tag and r['kind']=='1_'+region)[('EN'if lang=='en'else'FI')+'_detected']/10 for region in ('inside','outside')}
        q=sum(probabilities.values())/2
        pairs={}
        for r in rows:
            if (r['tag'],r['lang'],r['kind'])==(tag,lang,kind):pairs.setdefault(r['case'],{})[r['noise']]=r
        chosen=[]
        for case,pp in sorted(pairs.items()):
            region='inside'if case%2==0 else'outside';case_q=probabilities[region]
            contam=random.Random(1252500000+100000*(tag=='U')+10000*(lang=='fi')+case).random()<case_q
            r=pp['undetected_edit'if contam else'literal'];chosen.append(dict(case=case,edited=contam,closure=r['closure'],
                region=region,q=case_q,
                a=('INFEASIBLE'if r.get('squares',{}).get('failed')else'ACCEPTED_NO_FAILED_SQUARE')if r['closure']else'MISSING_EDIT',
                b=r.get('tests',{}).get('b',{}).get('status','MISSING_EDIT'),c=r.get('tests',{}).get('c',{}).get('status','MISSING_EDIT')))
        out.append(dict(tag=tag,lang=lang,kind=kind,q=q,probabilities_by_region=probabilities,rows=chosen,edited_packets=sum(r['edited']for r in chosen)))
        for test in ('a','b','c'):
            def accepted(r):
                if not r['closure']:return 0
                return int(not r['squares']['failed'])if test=='a'else int(r['tests'][test]['status']=='FEASIBLE')
            lit=sum(accepted(p['literal'])for p in pairs.values())/10
            edited=sum(accepted(p['undetected_edit'])for p in pairs.values())/10
            weights.append(dict(tag=tag,lang=lang,kind=kind,test=test,literal_acceptance=lit,all_undetected_acceptance=edited,
                rate_matched_expected_acceptance=sum((1-probabilities['inside'if case%2==0 else'outside'])*accepted(p['literal'])+probabilities['inside'if case%2==0 else'outside']*accepted(p['undetected_edit'])for case,p in pairs.items())/10))
    powers=[]
    for tag,lang,test in itertools.product(('S3','U'),('en','fi'),('a','b','c')):
        counts={r['kind']:dict(collections.Counter(x[test]for x in r['rows']))for r in out if r['tag']==tag and r['lang']==lang}
        accepted=counts['cyclic'].get('FEASIBLE',0)+counts['cyclic'].get('ACCEPTED_NO_FAILED_SQUARE',0)
        powers.append(dict(tag=tag,lang=lang,test=test,counts=counts,passes_8_of_10=counts['free'].get('INFEASIBLE',0)>=8 and accepted>=8))
    admission=[dict(tag=tag,test=test,powered_by_rate_matched_8_of_10_rule=all(r['passes_8_of_10']for r in powers if r['tag']==tag and r['test']==test))for tag,test in itertools.product(('S3','U'),('a','b','c'))]
    dump('RATE_MATCHED',dict(rows=out,weighted_rates=weights,power_rows=powers,admission=admission,inherited_rates_pin=pin(ROOT/'results/overlap_1251_20261110/PILOT.json'),
        scope='The exact same paired10 source/key draws are reused, not additional independent plants. Bernoulli mixture decisions are shared across kinds. q is the inherited1251 single-edit miss point estimate separately by language and overlap region: S3 EN0/0 FI0/.1; U EN0/.3 FI.1/.1. These average to pooled .025/.125. Transfer to the new backbones/group priors is unproved; a detector miss probability is not posterior copy-contamination probability after selecting survivors. Weighted rates are descriptive. Strict admission additionally requires8/10 on the all-undetected challenge in both languages, avoiding a pass from a ten-case mixture with zero edited packets.'))
    clock('stage2_mixture_complete')

def compact():
    clock('stage4_before');p=R/'EYE_RESULTS.json';full=G/'EYE_RESULTS_full.json';x=read(full)if full.exists()else read(p)
    if not full.exists():write(full,x)
    def compact_shape(s):
        return dict({k:v for k,v in s.items()if k not in ('cycle_lengths','chain_lengths')},
            cycle_length_histogram=dict(collections.Counter(s['cycle_lengths'])),chain_length_histogram=dict(collections.Counter(s['chain_lengths'])))
    for offset in range(0,len(x['rows']),8):dump(f'EYE_SHAPES_{offset//8:02d}',dict(rows=[dict(name=r['name'],flags=r['flags'],shapes=[compact_shape(s)for s in r['shapes']])for r in x['rows'][offset:offset+8]]))
    for r in x['rows']:r.pop('shapes')
    x['full_receipt']=pin(full,False);write(p,x)
    clock('stage4_compaction_complete')

if __name__=='__main__':globals()[sys.argv[1]]()
