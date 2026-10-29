"""Step95 synthetic marathon. One controller plus one single-thread child."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import collections, datetime as dt, hashlib, json, math, re, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;GEN=OUT/'generated'
LANE2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finite_m_card_s2_20261029')
MAIN=Path('/Users/vycdev/code/NoitaEyePuzzle')
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
C.OUT=OUT;C.GEN=GEN
save=C.save;clock=C.checkpoint
IDS=['C3','BR','AT','LC','CH8','CH9','RG','CC','PS','TA','RB','BX']
PRIORITY=['C3','BR','AT','LC','CH8','RG','CH9','BX','CC','PS','TA','RB']
SPECS=[
 ('C3','Rubik speedcuber','Common S followed on its input sites by disjoint 3-cycles; adjacent cycle-count mixture matches frozen m16 displaced-point mean.',True,'IDEAS IM6-M04; marathon8b B01; earlier cycle3 is a single cycle, not this matched-support multi-cycle prior.'),
 ('BR','Cable knitter','Common S with one rotation of a contiguous cyclic run; run-length mixture matches frozen support mean; random nonzero internal rotation.',True,'IDEAS marathon2 M03 packet reversal and IM6-M15 reversal; neither is a matched-support contiguous-run rotation prior.'),
 ('AT','Noita-era Lua table programmer','Common S with a sampled disjoint matching of adjacent site transpositions on the 83-ring; matching-size mixture matches support mean.',True,'IDEAS IM8B-B01 uses 24 place-notation rows plus a lead, not a single calibrated disjoint adjacent matching.'),
 ('LC','Noita-era Lua table programmer','Emit D[r[a]]; literal left update T[a] composed D composed S, then smallest cyclic site rotation whose read bank excludes the emitted face.',True,'IDEAS S2RT V2 literal left composition emits doubles; this deterministic post-update repair changes that law.'),
 ('CH8','Noita-era Lua table programmer','M08 previous-letter chart plus cumulative phase; enumerate full chart with readers first, exclude last face, take first A as injective bank.',False,'IDEAS IM6-M08 and M8B-D_M08; explicit repair extension, not a new context mechanism.'),
 ('CH9','Noita-era Lua table programmer','M09 two-letter shift plus cumulative phase; enumerate readers then remaining sites, exclude last face, take first A.',False,'IDEAS IM6-M09 and M8B-D_M09; explicit repair extension.'),
 ('RG','Contra-dance caller','Two legal 16-transposition action tables share one common S/read bank; apply current table and toggle regime after SPACE.',True,'IDEAS IM8B-J02 alternating sheds and IM6-M05 word charts do not use two shared-S sparse action tables.'),
 ('CC','Rubik speedcuber','Common S perturbed by a commutator of two random 5-cycles for each letter; reject illegal reader transition.',False,'IDEAS IM6-M04 already tests a commutator prior; this restricted move variant receives no novelty credit.'),
 ('PS','Printer compositor','Bounded eight-directive LIFO imposition stack: nonspace pushes a keyed fold, SPACE pops; reconstruct folded signature order, phase-shift, exclude last face.',True,'IDEAS IM7-H02 LZ78 phrase trie and IM6-M16 bounded phrase cache do not implement a LIFO fold-stack bank.'),
 ('TA','Tide-table computer','Letter-driven phases modulo 7,11,13 add rounded harmonic components to an 83-phase bank; exclude last face.',False,'IDEAS IM6-M13 two pin wheels; harmonic multi-component form is an extension.'),
 ('RB','Noita-era Lua table programmer','Seven-slot overwrite ring with two tapped cells and letter-driven accumulator; injective bank excludes last face.',False,'IDEAS IM5-U3 / IM7-L01 finite register and accumulator; storage/transition variant receives no novelty credit.'),
 ('BX','Cable knitter','Per letter exchange two contiguous equal stitch groups of random width 5..16, followed by common S, with legal readers.',True,'IDEAS marathon1 pile gather and marathon2 M03 packet reversal operate on whole packs, not one keyed local two-group crossing.')]

def read(n):return json.loads((OUT/n).read_text())
def rows(p):return [json.loads(s) for s in Path(p).open()]
def pin(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def balanced(base,n):
    en=[];fi=[]
    while min(len(en),len(fi))<n//2:
        q=en if base%9<3 else fi
        if len(q)<n//2:q.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]
def child(mode,spec,dst):
    remaining=10800-clock(mode+' before child')-600
    assert remaining>0
    f=GEN/(dst+'_spec.json');f.write_text(json.dumps(spec)+'\n')
    p=GEN/dst
    with (GEN/(dst+'.log')).open('x') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'marathon9_worker.cjs'),mode,str(f),str(p),str(time.time()+remaining)],cwd=ROOT,env=C.env(),stdout=log,stderr=log,timeout=remaining,check=True)
    return p
def verify():
    p=read('PROTOCOL.json')
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    return p
def ref_manifest(name):
    p=LANE2/'generated'/name
    q=next(x for x in json.loads((LANE2/'GENERATED_MANIFEST.json').read_text())['files'] if x['path'].endswith('/'+name))
    assert pin(p)['sha256']==q['sha256'] and pin(p)['bytes']==q['bytes'],name
    return p
def freeze():
    assert not (OUT/'PROTOCOL.json').exists();clock('Stage A before references/freeze')
    packet=ref_manifest('main_packets.jsonl');scores=ref_manifest('main_scores.jsonl')
    pilot=ref_manifest('pilot_packets.jsonl');pilotscores=ref_manifest('pilot_scores.jsonl')
    z=json.loads(child('oracle',dict(packets=str(packet)),'oracle_node.json').read_text())
    assert z['pass']
    selected=[p for p in rows(packet) if p['law']=='m16'][:4]
    old={(p['law'],p['trial']):p for p in rows(scores)};checks=[]
    for p in selected:
        s,_=C.score(p);s.update(law=p['law'],trial=p['trial'],key_hash=p['key_hash'],language=p['language'])
        assert s==old[p['law'],p['trial']]
        checks.append(dict(trial=p['trial'],all_score_fields_exact=True,float_hex={k:s[k].hex() for k in C.SCALARS}))
    save('ORACLES.json',dict(pass_oracles=True,node=z,card_byte_exact=checks))
    save('CALIBRATION.json',z['calibration'])
    for n in ('CARDS.json','S2.json','JOINT.json','PILOT.json'):
        save('REFERENCE_'+n,json.loads((LANE2/n).read_text()))
    subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/repetition_counter_20261029.cpp'),'-o',str(GEN/'marathon9_counter')],cwd=ROOT,env=C.env(),check=True)
    code={OUT/'marathon9_worker.cjs',OUT/'marathon9_run.py',ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'scripts/repetition_counter_20261029.cpp'}
    todo=list(code)
    while todo:
        f=todo.pop()
        if f.suffix!='.cjs':continue
        text=f.read_text();deps=[(f.parent/x).resolve() for x in re.findall(r"require\(['\"](\./[^'\"]+)['\"]\)",text)]
        deps += [ROOT/x for x in re.findall(r"require\(ROOT\+['\"]/([^'\"]+)['\"]\)",text)]
        for dep in deps:
            if dep not in code:code.add(dep);todo.append(dep)
    books=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    for b in books:assert pin(MAIN/b['path'])['sha256']==b['sha256']
    catalog=[dict(id=i,persona=pers,spec=s,new=new,overlap=cite,nondeck=i in ['CH8','CH9','PS','TA','RB'],no_double='Each current bank is injective and excludes previous output' if i in ['CH8','CH9','PS','TA','RB'] else 'LC repairs the next read bank; other decks enforce U[a](R) excludes r[a]') for i,pers,s,new,cite in SPECS]
    save('CATALOG.json',catalog)
    p=dict(task='95/lane3 marathon9 synthetic-only',start_utc=read('CLOCK_BASE.json')['start_utc'],frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=10800,stage_caps=dict(A=1200,B=6000,C=2100,D=1200),seed_namespace=95000000,namespaces=dict(pilot=95010000,main=95100000,solver=95200000),encoders=catalog,priority=PRIORITY,
        source='Hash-pinned unchanged step76 totalEye(trial,.6); nine pinned books; no source or outcome replacement. Source trials paired across laws; balanced EN/FI.',books=books,
        matched_support=z['calibration'],matching='Before plants, measure four saved m16 oracle keys only. Fix an adjacent allowed-size mixture with expectation equal to that mean. Hold each sampled size fixed during no-double legality rejection. Report realized means; no outcome calibration.',
        references='NO new m16/full reference plants. Four saved step92 m16 packet lines regenerate byte-for-byte and card/S2 rescore exactly; main distributions taken unchanged from step92 receipts. Power uses saved step92 pilot m16/full only.',
        joint_rule='128 FRESH plants, inclusive inverse-ECDF central95 ranks4/125 for all six stored exact card-v2 scalars; each of six structure items needs>=13/128, timed triangles zero failures; doubles kill. CANDIDATE iff card passes AND66 lies inside S2 central95 ranks4/125. Drop48 containment descriptive only.',
        power_rule='32 pilots per encoder. At least one two-sided asymptotic tie/continuity-corrected Mann-Whitney contrast on six card scalars or S2 against saved step92 m16/full, Bonferroni14 per encoder p<.05; OR all six structure frequencies>=4/32. Else UNTESTABLE.',
        cheap_gate=dict(n=32,rule='Any double KILL; or median flatness/T_bc outside published pooled m4..full90% envelope expanded by largest per-cell width KILL.',flatness=[-22.352483,354.420643],T_bc=[4676.478568,10976.623139]),
        main_rule='At most six cheap/power survivors in the frozen priority order; B1 shapes first, then LC,CH8,RG. Remaining survivors CUT, with pilot scores retained. No full-card claim for CUT.',
        implementations='Step90 key factory, step76 sampler, card-v2 scorer, step88 S2, iteration58 detector imported unchanged. Step64 closure counter compiled unchanged, scope8; compare all packet threshold results with unchanged card scorer. Native above1380 is a certified lower bound, never an exact count.',
        decoder='Reconstruct pre-emission state and unique bank; decode by bank.indexOf(face), then apply the same named-letter update/repair. LC: emit D[r[a]], update T_a[D[S[j]]], rotate sites by smallest q>=0 excluding emitted face from next bank. CH8/CH9: enumerate all83 chart entries, omit previous face, assign firstA in letter order. Every body resets.',
        solver_stage='Descriptive only, no recovery gate. Freeze a separate C protocol before tiny plants; at least5 structurally different proposals, top2 <=600seconds each, N<=17, scaled m, no Eye input. Compare historical step84 baseline numbers without claiming matched speedup.',
        probes='Optional D skipped in favor of mandatory encoder and solver work; no raw/cached Eye array access, no new target statistic. Stored card-v2 and supplied counts66/1152,48/1120 only.',
        threads='One Python controller plus one awaited Node/C++ single-thread child; numeric/UV threads1; no subagents or other-process actions.',
        pins=[pin(f) for f in sorted(code)]+[pin(MAIN/b['path']) for b in books]+[pin(f) for f in [packet,scores,pilot,pilotscores,LANE2/'CARDS.json',LANE2/'S2.json',LANE2/'JOINT.json',LANE2/'PILOT.json',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',OUT/'CALIBRATION.json',OUT/'CATALOG.json']],
        preservation='All task/temp/cache/bulk writes here or requested owned notes; no shared ledger, map, README, AGENTS, other pending files, other clone writes, forbidden scratch or historical-answer access. No fit, language search, gate credit or Tier2 promotion.')
    save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
    assert clock('Stage A complete frozen checkpoint')<=1200

def native(packet,score):
    S,H=packet['S'],packet['H'];data=[f'{len(S)} {len(H)}']+[' '.join(map(str,[len(s)]+s)) for s in S]
    for h in H:data.append(' '.join(map(str,[h['i'],h['j'],h['start'],h['end'],h['offset'],int(C.exact_ae(h)),len(h['arrows'])]+[z for xy in h['arrows'] for z in xy])))
    z=subprocess.run([str(GEN/'marathon9_counter'),'3','2000000000','8','above'],input='\n'.join(data)+'\n',text=True,capture_output=True,env=C.env(),timeout=5)
    q=json.loads(z.stdout)
    assert q['status'] in ['ok','ABOVE'],q
    assert min(q['closures'],69)==min(score['closures'],69),(q,score)
    # ABOVE may stop early while counting the noncommutator endpoint.
    if q['status']=='ok':assert q['relations']==score['noncommuting']
    return q
def summary_s2(ps,field='S2',eye=66):
    xs=[p['values'][field] for p in ps];assert all(x is not None for x in xs)
    lo,hi=C.quantile(xs,.025),C.quantile(xs,.975)
    return dict(n=len(xs),median=C.quantile(xs,.5),central95=[lo,hi],eye=eye,inside=lo<=eye<=hi,ge=sum(x>=eye for x in xs),le=sum(x<=eye for x in xs),ranks=[math.ceil(.025*len(xs)),math.ceil(.975*len(xs))])
def generate(label,base,ids,n,target):
    spec=dict(target=target,jobs=[dict(id=i,trial=t,stage=label) for t in balanced(base,n) for i in ids])
    return rows(child('batch',spec,label+'_packets.jsonl'))
def score_packets(label,ps):
    grouped=collections.defaultdict(list);audits=[]
    with (GEN/(label+'_scores.jsonl')).open('x') as f:
        for j,p in enumerate(ps):
            s,_=C.score(p);q=native(p,s);audits.append(dict(id=p['id'],trial=p['trial'],**q))
            s.update(id=p['id'],trial=p['trial'],key_hash=p['key_hash'],language=p['language'])
            f.write(json.dumps(s)+'\n');grouped[p['id']].append(s)
            if (j+1)%32==0:clock(label+' score checkpoint '+str(j+1))
    save(label.upper()+'_COUNTER_AUDIT.json',dict(n=len(audits),all_thresholds_match=True,status_counts=dict(collections.Counter(q['status'] for q in audits)),rows=audits))
    return grouped
def pilot():
    p=verify();assert read('ORACLES.json')['pass_oracles'];clock('Stage B before pilot')
    ps=generate('pilot',p['namespaces']['pilot'],IDS,32,p['matched_support']['mean']);ss=score_packets('pilot',ps)
    from scipy.stats import mannwhitneyu
    oldp=rows(LANE2/'generated/pilot_packets.jsonl');olds=rows(LANE2/'generated/pilot_scores.jsonl')
    refs={law:{**{k:[s[k] for s in olds if s['law']==law] for k in C.SCALARS},'S2':[s['values']['S2'] for s in oldp if s['law']==law]} for law in ['m16','full']}
    result={}
    for i in IDS:
        q=[z for z in ps if z['id']==i];sr=ss[i];tests=[]
        for ref in refs:
            for k in list(C.SCALARS)+['S2']:
                vals=[s[k] for s in sr] if k!='S2' else [x['values']['S2'] for x in q]
                u=mannwhitneyu(vals,refs[ref][k],method='asymptotic',alternative='two-sided');tests.append(dict(reference=ref,item=k,U=float(u.statistic),p=float(u.pvalue),corrected_p=min(1.,14*float(u.pvalue))))
        structure={k:sum(s['hits'][k] is True for s in sr) for k in C.THRESHOLDS}
        power=min(t['corrected_p'] for t in tests)<.05 or min(structure.values())>=4
        med={k:C.quantile([s[k] for s in sr],.5) for k in ['flatness','T_bc']};kill=[]
        if sum(s['doubles'] for s in sr):kill.append('adjacent doubles')
        for k,x in med.items():
            lo,hi=p['cheap_gate'][k]
            if not lo<=x<=hi:kill.append(k+' median outside expanded envelope')
        result[i]=dict(power=power,power_tests=tests,structure=structure,cheap_medians=med,kill=kill,pilot_card=C.summarize(sr),S2=summary_s2(q),drop=summary_s2(q,'drop_E1W1',48),repairs=sum(x['repairs'] for x in q),roundtrip_packets=len(q),roundtrip_characters=sum(x['roundtrip_characters'] for x in q),verdict='KILL' if kill else 'UNTESTABLE' if not power else 'ELIGIBLE')
    survivors=[i for i in PRIORITY if result[i]['verdict']=='ELIGIBLE'];selected=survivors[:6]
    for i in survivors[6:]:result[i]['verdict']='CUT'
    save('PILOT.json',dict(cells=result,selected=selected,cut=survivors[6:],n_per_law=32))
    clock('Stage B pilot complete checkpoint')
def main_cohorts():
    p=verify();selection=read('PILOT.json');clock('Stage B before main')
    ps=generate('main',p['namespaces']['main'],selection['selected'],128,p['matched_support']['mean']);ss=score_packets('main',ps);out={}
    for i in selection['selected']:
        q=[z for z in ps if z['id']==i];card=C.summarize(ss[i]);s2=summary_s2(q);drop=summary_s2(q,'drop_E1W1',48)
        failures=card['failed']+([] if s2['inside'] else ['S2'])
        if any(s['pass'] is None for s in card['structure'].values()):failures+=['UNKNOWN structure item']
        out[i]=dict(card=card,S2=s2,drop=drop,failed=failures,verdict='KILL' if card['doubles'] else 'CANDIDATE' if card['pass'] and s2['inside'] else 'PARTIAL',repairs=sum(x['repairs'] for x in q),roundtrip_packets=len(q),b_tail=dict(k=sum(s['b']>=C.SCALARS['b'] for s in ss[i]),n=len(q)),displaced_mean=(sum(z for x in q for z in x['displaced'])/sum(len(x['displaced']) for x in q)) if q[0]['displaced'] else None)
    save('ENCODERS.json',dict(cells=out,pilot=selection['cells'],selected=selection['selected']))
    clock('Stage B complete checkpoint')
def manifest():
    qs=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file() and not any(x in p.parts for x in ['cache','tmp','pycache'])]
    save('GENERATED_MANIFEST.json',dict(files=qs,total_bytes=sum(x['bytes'] for x in qs),ignored_bulk_only=True));clock('manifest checkpoint')
if __name__=='__main__':
    {'freeze':freeze,'pilot':pilot,'main':main_cohorts,'manifest':manifest,'check':verify}[sys.argv[1]]()
