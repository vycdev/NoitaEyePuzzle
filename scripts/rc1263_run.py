"""Staged RETCOPY experiment; all randomness fixed before the pilot."""
from rc1263_common import *
import argparse
import csv

def prepare():
    clock('stage0_before')
    pins=[pin(p) for p in sorted((G/'frozen').iterdir())]
    inputs=[pin(ROOT/p) for p in SOURCES.values()]+[pin(ROOT/'data/derived/messages.json')]
    dump('PROTOCOL',dict(start_utc=START.isoformat(),deadline_utc=(START+dt.timedelta(seconds=9000)).isoformat(),
        stage0_free_gib=shutil.disk_usage(ROOT).free/2**30,
        base_git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        frozen_files=pins,source_and_public_input_pins=inputs,windows=WINDOWS,
        coordinates='Zero-based header-stripped body positions. Event (b,t,k) means equal glyphs at t and t+k; the entire interval [t,t+k] must fit in a map domain.',
        deduplication='For each k separately, vertices are actual return events. Join two vertices iff one common-opening map or one selected literal window map translates the ENTIRE interval of one into the other. Use both directions and transitive connected components; count each component once. Do not equate endpoints independently, use singleton background-mask equalities, or add implied larger windows. Openings count once in both S3 and U. Absent return vertices cannot bridge two events. Raw counts use no maps. Primary Gdd uses all18 S3 candidate maps; all29 U maps are descriptive sensitivity only.',
        warnings='All18 S3 or all29 U windows are not a jointly established Eye plaintext-copy hypothesis (1251 disproves their conjunction). Dedup is an equality-pattern measurement. Controls have these same coordinates but are projected synthetic sources, not conditioned on the Eye selected equality patterns. This selection/prior limitation must accompany any p-value.',
        source='Exact1248 PG1400 EN/PG11940 FI A27 accent-folded prose windows and exact opening-fork source draw. Then union ALL S3 cell source->target equalities and opening equalities simultaneously; overwrite every class with its lexicographically earliest physical cell value. No extra nonopening mask projection. Copy closure may overwrite natural prose and fork distinctions; do not resample on ciphertext or readability.',
        laws='Frozen1262 key() verbatim: C0nd independent full random pull per letter; L1249 uniform even-defect<=2 endpoint law with T0 identity; W4/W8/W16 uniform subset and derangement with T0 identity; U=R o T. Readers3a, N83/A27; each candidate row rejected until every reader pair forbids doubles. Reset same deck in all nine bodies; pre-move emission.',
        correctness='Reproduce opening-only G2/G3/G4=5/9/24 and bands14/70/119/191. Ten known-key packets per law, balanced EN/FI; encode/decode and independent inverse-card physical replay exact, every S3 planted ciphertext window has the exact equality pattern of its source. Independent occurrence-pair/BFS counter agrees on every correctness, pilot and main count. Any failure stops the research run.',
        pilot='Per language,20 paired C0nd packets with/without S3 projection, same raw prose draws and keys. Also20 projected L1249 and20 projected W4 packets. First10 per law train a single integer threshold classifier for each pair, minimize balanced training errors, tie smallest threshold with low law named by lower training mean (kind order breaks ties); remaining10 per law are untouched holdouts. Pair passes iff both laws correctly classified>=8/10 in each language. At least one pair required for five-law main; otherwise main limited to C0nd copies.',
        pilot_mechanism='Report paired raw and S3-dd G4 means, differences and exact two-sided sign-flip p-values. A positive raw difference with p<=.05 and a dd difference no greater than half raw difference and p>.05 is labelled measured amplification removed. A nonsignificant difference alone is not proof of no artifact; report inconclusive if neither a measurable rise nor convincing absence is established. The directly matched main comparison remains usable for C0nd regardless.',
        main='Frozen before generation:2048 new S3-projected packets per language per permitted law; independent of pilot/check seeds. Primary three S3-dd metrics G2/G3/G4; Eye raw/opening/U values also placed descriptively. Central95% order-statistic quantiles (inverted_cdf). Two-sided empirical p=min(1,2*min((1+#<=obs)/(n+1),(1+#>=obs)/(n+1))), ties extreme. Bonferroni30=3 metrics*5 proposed laws*2 languages retained even if pilot restricts main to C0nd. Raw/opening/U p-values descriptive only; do not create extra rejection claims.',
        stage5='Only if C0nd-with-copies primary S3-dd G4 corrected p<.01, examine lags4/8/12, body/glyph/mod4 structure descriptively and invoke fact25. With2048 samples the conservative doubled plus-one Bonferroni30 p-floor is60/2049=.0292826, so this stage cannot be triggered; no larger posthoc run or different p-estimator.',
        seed_rule='1263000000000+phase_id*10^9+FI*10^8+index; phase check0,pilot1,main2,replay3; key seed adds10^7*(index in [C0nd,L1249,W4,W8,W16]+1). Copy/no-copy pilot uses identical source and key seed.',
        workers=1,eye_key_fits=0,eye_decoders=0,owner_gate_credit=0))
    clock('stage0_checkpoint',pinned=len(pins)+len(inputs),windows={k:len(v) for k,v in WINDOWS.items()})

def isomorph(a,b):
    f={};g={}
    for x,y in zip(a,b):
        if x in f and f[x]!=y:return False
        if y in g and g[y]!=x:return False
        f[x]=y;g[y]=x
    return len(a)==len(b)

def check():
    clock('stage1_before')
    ct=eye();m=metrics(ct)
    assert [m[f'G{k}'] for k in (2,3,4)]==[5,9,24]
    assert [m[f'B{lo}_{hi}'] for lo,hi in BANDS]==[14,70,119,191]
    counts=count(ct);assert counts==independent(ct)
    assert counts['opening']==[5,9,24]
    rows=[]
    for kind in KINDS:
        for i in range(10):
            lang='en' if i%2==0 else 'fi'
            c,meta,pt,q,U,ct=packet(kind,lang,i,'check')
            assert decode(ct,U,q)==pt
            assert ct==encode_returns(pt,inverse(q),U)==physical_returns(pt,inverse(q),U)
            if kind!='C0nd':assert physical(pt,[[(x-1)%N for x in u] for u in U],q)==ct
            for w in WINDOWS['S3']:
                assert isomorph(ct[w['i']][w['s']:w['s']+w['n']],ct[w['j']][w['t']:w['t']+w['n']])
            assert c==independent(ct)
            rows.append(dict(kind=kind,lang=lang,index=i,seed=meta['seed'],counts=c,
                             source_offsets=meta['offsets'],roundtrip=True,physical=True,isomorphic_windows=18,independent_counts=True))
    dump('CORRECTNESS',dict(packets=len(rows),characters=len(rows)*sum(L),plant_rows=rows,
                           public_recount=count(eye()),public_bands=[m[f'B{lo}_{hi}'] for lo,hi in BANDS],
                           zero_mismatches=True,all_passed=True))
    clock('stage1_checkpoint',packets=len(rows),physical_characters=len(rows)*sum(L),copy_window_checks=len(rows)*18)

def anatomy():
    clock('stage2_before');assert read(R/'CORRECTNESS.json')['all_passed']
    ct=eye();events=[]
    for k,es in EVENTS.items():
        for b,t in es:
            if ct[b][t]!=ct[b][t+k]:continue
            opening=[(i,j,n) for i,j,n in TREE if b in (i,j) and t+k<n]
            memberships={};touches={}
            for tag in ('S3','U'):
                memberships[tag]=[w['id'] for w in WINDOWS[tag] if any(b==w[bb] and w[ss]<=t and t+k<w[ss]+w['n'] for bb,ss in [('i','s'),('j','t')])]
                touches[tag]=[w['id'] for w in WINDOWS[tag] if any(b==w[bb] and t<w[ss]+w['n'] and t+k>=w[ss] for bb,ss in [('i','s'),('j','t')])]
            events.append(dict(body=b,body_name=NAMES[b],start=t,end=t+k,gap=k,glyph=ct[b][t],
                shared_opening=bool(opening),S3_windows=memberships['S3'],U_windows=memberships['U'],
                S3_touched=touches['S3'],U_touched=touches['U'],
                outside_all=not(opening or memberships['S3'] or memberships['U'])))
    dump('EYE_EVENTS',dict(coordinates='Zero based, header stripped; containment requires whole event interval, touches includes boundary crossings.',events=events))
    summary=dict(counts=count(ct),events=len(events),by_gap={})
    for k in (2,3,4):
        ee=[e for e in events if e['gap']==k]
        summary['by_gap'][k]=dict(raw=len(ee),shared_opening=sum(e['shared_opening'] for e in ee),
            inside_S3=sum(bool(e['S3_windows']) for e in ee),inside_U=sum(bool(e['U_windows']) for e in ee),
            outside_all=sum(e['outside_all'] for e in ee),
            bodies=dict(collections.Counter(e['body_name'] for e in ee)))
    summary['opportunity_components']={tag:[len(set(ROOTS[tag][k].tolist())) for k in (2,3,4)] for tag in ROOTS}
    dump('EYE_ANATOMY',summary)
    clock('stage2_checkpoint',eye_counts=summary['counts'],return_events=len(events))

def signflip(d):
    """Exact conditional paired sign randomisation via integer convolution."""
    hist={0:1}
    for v in map(int,d):
        nxt=collections.defaultdict(int)
        for s,n in hist.items():nxt[s-v]+=n;nxt[s+v]+=n
        hist=nxt
    observed=abs(sum(d))
    return sum(n for s,n in hist.items() if abs(s)>=observed)/2**len(d)

def classifier(a,b):
    ma,mb=np.mean(a[:10]),np.mean(b[:10]);low_a=ma<=mb
    candidates=range(-1,max(a[:10]+b[:10])+1)
    def errors(t):
        return sum((v>t) if low_a else (v<=t) for v in a[:10])+sum((v<=t) if low_a else (v>t) for v in b[:10])
    threshold=min(candidates,key=lambda t:(errors(t),t))
    ca=sum((v<=threshold) if low_a else (v>threshold) for v in a[10:])
    cb=sum((v>threshold) if low_a else (v<=threshold) for v in b[10:])
    return dict(threshold=threshold,low_is_left=bool(low_a),training_errors=errors(threshold),left_correct=ca,right_correct=cb,out_of_each=10,passes=bool(min(ca,cb)>=8))

def pilot():
    clock('stage3_before');rows=[];effects=[];power=[]
    for lang in SOURCES:
        for kind in ('C0nd','L1249','W4'):
            for i in range(20):
                arms=(False,True) if kind=='C0nd' else (True,)
                for copies in arms:
                    c,meta,pt,q,U,ct=packet(kind,lang,i,'pilot',copies)
                    assert c==independent(ct)
                    rows.append(dict(lang=lang,kind=kind,index=i,copies=copies,counts=c,**meta))
        selected=lambda kind,copies:[r for r in rows if r['lang']==lang and r['kind']==kind and r['copies']==copies]
        no,yes=selected('C0nd',False),selected('C0nd',True)
        eff={}
        for metric in ('raw','opening','S3','U'):
            a=[r['counts'][metric][2] for r in no];b=[r['counts'][metric][2] for r in yes];d=[v-u for u,v in zip(a,b)]
            eff[metric]=dict(no_copy_mean=float(np.mean(a)),copy_mean=float(np.mean(b)),paired_mean_change=float(np.mean(d)),
                no_copy_range95=range95(a),copy_range95=range95(b),paired_differences=d,p_signflip=signflip(d))
        raw,dd=eff['raw'],eff['S3']
        label='measured_amplification_removed' if raw['paired_mean_change']>0 and raw['p_signflip']<=.05 and dd['paired_mean_change']<=raw['paired_mean_change']/2 and dd['p_signflip']>.05 else 'inconclusive_small_pilot'
        effects.append(dict(lang=lang,n_pairs=20,metrics=eff,mechanism=label))
        for a,b in itertools.combinations(('C0nd','L1249','W4'),2):
            aa=[r['counts']['S3'][2] for r in selected(a,True)]
            bb=[r['counts']['S3'][2] for r in selected(b,True)]
            power.append(dict(lang=lang,left=a,right=b,**classifier(aa,bb)))
    passing=[]
    for a,b in itertools.combinations(('C0nd','L1249','W4'),2):
        if all(next(r['passes'] for r in power if r['left']==a and r['right']==b and r['lang']==lang) for lang in SOURCES):passing.append([a,b])
    permitted=KINDS if passing else ['C0nd']
    write(G/'pilot.json',rows)
    dump('PILOT',dict(packets=len(rows),paired_copy_effects=effects,power=power,passing_pairs=passing,
                      powered=bool(passing),permitted_main_laws=permitted,bulk=pin(G/'pilot.json'),
                      independent_counter_packets=len(rows)))
    clock('stage3_checkpoint',packets=len(rows),passing_pairs=passing,main_laws=permitted)

def main():
    clock('stage4_before');laws=read(R/'PILOT.json')['permitted_main_laws'];eye_c=read(R/'EYE_ANATOMY.json')['counts'];cells=[]
    for lang in SOURCES:
        for kind in laws:
            rows=[]
            for i in range(2048):
                c,meta,pt,q,U,ct=packet(kind,lang,i,'main')
                assert c==independent(ct)
                rows.append(dict(index=i,counts=c,**meta))
                if (i+1)%512==0:clock('stage4_progress',lang=lang,kind=kind,packets=i+1)
            path=G/f'main_{lang}_{kind}.json';write(path,rows)
            places={tag:{f'G{k}':placement([r['counts'][tag][ix] for r in rows],eye_c[tag][ix]) for ix,k in enumerate((2,3,4))} for tag in eye_c}
            cell=dict(lang=lang,kind=kind,packets=len(rows),placements=places,
                      accepted_rows=sum(r['row_accepted'] for r in rows),attempted_rows=sum(r['row_attempted'] for r in rows),bulk=pin(path))
            cells.append(cell);dump('MAIN',dict(cells=cells,planned_laws=KINDS,permitted_laws=laws,
                 not_run_laws=[k for k in KINDS if k not in laws],correction=30,primary='S3',independent_counter_every_packet=True))
            clock('stage4_cell_checkpoint',lang=lang,kind=kind,packets=len(rows),S3_G4=places['S3']['G4'])
    survives=any(c['placements']['S3']['G4']['p_bonferroni30']<.01 for c in cells if c['kind']=='C0nd')
    dump('STAGE5',dict(triggered=survives,status='NOT_TRIGGERED' if not survives else 'TRIGGERED',
        rule='C0nd-with-copies primary S3-dd G4 Bonferroni30 p<.01',
        monte_carlo_corrected_p_floor=60/2049,
        reason='No eligible corrected excess; conservative p resolution cannot reach .01 with2048 packets.' if not survives else 'See report.'))
    clock('stage4_checkpoint',packets=2048*len(cells),cells=len(cells),stage5_triggered=survives)

def replay():
    clock('replay_before');checked=[]
    historical=independent_historical(eye());original=metrics(eye())
    assert all(original[k]==v for k,v in historical.items())
    for cell in read(R/'MAIN.json')['cells']:
        rows=read(G/f"main_{cell['lang']}_{cell['kind']}.json")
        for i in (0,511,1023,1535,2047):
            c,meta,pt,q,U,ct=packet(cell['kind'],cell['lang'],i,'main')
            assert rows[i]==dict(index=i,counts=c,**meta)
            assert decode(ct,U,q)==pt
            assert physical_returns(pt,inverse(q),U)==ct
            assert c==independent(ct)
            for w in WINDOWS['S3']:assert isomorph(ct[w['i']][w['s']:w['s']+w['n']],ct[w['j']][w['t']:w['t']+w['n']])
            checked.append(dict(lang=cell['lang'],kind=cell['kind'],index=i,roundtrip=True,physical=True,window_checks=18))
        for tag in cell['placements']:
            for ix,k in enumerate((2,3,4)):
                x=[r['counts'][tag][ix] for r in rows]
                observed=cell['placements'][tag][f'G{k}']['observed']
                # Independent cumulative frequency implementation of the p tails.
                h=collections.Counter(x);n=sum(h.values())
                p=min(1,2*(1+min(sum(v for y,v in h.items() if y<=observed),sum(v for y,v in h.items() if y>=observed)))/(n+1))
                assert p==cell['placements'][tag][f'G{k}']['p_two_sided']
    dump('REPLAY',dict(rows=checked,seed_replays=len(checked),physical_characters=len(checked)*sum(L),
                       all_placements_independent_p_replay=True,all40_eye_gaps_and4_bands_independent=True,
                       independent_eye_historical_counts=historical,all_passed=True))
    # Regeneration uses exact frozen definitions; compact pins authenticate bulk.
    files=[pin(p) for p in sorted((G/'frozen').iterdir())]
    files += [pin(p) for p in sorted(G.glob('*.json'))]
    dump('MANIFEST',dict(files=files,commands=[
        'export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1',
        'mkdir -p generated/rc1263/{frozen,tmp,cache}',
        "printf '*\\n' > generated/rc1263/.gitignore",
        'cp scripts/rs1248_*.py scripts/ws1262_*.py scripts/kc1152_models.py scripts/tc2_1165_models.py scripts/wd1259_model.py generated/rc1263/frozen/',
        'cp results/overlap_1251_20261110/REBUILT_CONTRACT.json generated/rc1263/frozen/',
        'for stage in prepare check anatomy pilot main replay; do python scripts/rc1263_run.py "$stage" || break; done',
        'python scripts/rc1263_finish.py'],
        later_regeneration='START is execution-clock bookkeeping, not a random seed. For later reproduction in a fresh checkout, record a new UTC start in rc1263_common.py; preserve all seeds, models, counts and success rules. Retain original compact receipts.',
        sources='Existing public corpus files pinned in PROTOCOL; no download or installation.',workers=1,helper_processes_left=0,
        script_pins=[pin(ROOT/'scripts'/n) for n in ('rc1263_common.py','rc1263_run.py','rc1263_finish.py')]))
    clock('replay_checkpoint',seed_replays=len(checked),all_passed=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['prepare','check','anatomy','pilot','main','replay'])
    stage=parser.parse_args().stage
    try:globals()[stage]()
    except Exception as e:
        dump('FAILURE',dict(stage=stage,type=type(e).__name__,message=str(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
        raise
