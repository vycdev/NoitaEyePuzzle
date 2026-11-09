"""Compact lane-one closeout with scoped claims and preserved historical pins."""
from tk1231_common import *
NEXT='Build a full-size known-plaintext TC2 key solver using lazy action supports and fresh synthetic controls.'
def load(n,default=None):return read(R/(n+'.json')) if (R/(n+'.json')).exists() else default

def fold_pending():
    ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();fold=[]
    for p in subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD','notes/pending'],text=True).splitlines():
        if not p.endswith('_IDEAS_ROWS.md'):continue
        raw=subprocess.check_output(['git','show','HEAD:'+p]);assert (ROOT/p).read_bytes()==raw;s+='\n\n<!-- FOLDED1231_FINAL '+p+' '+sha(raw)+' -->\n'+raw.decode();(ROOT/p).unlink();fold.append(p)
    ledger.write_text(s);dump('LEDGER_FINAL_FOLD1231',dict(paths=fold))
def fmtbound(r):
    if r.get('status')=='INFEASIBLE_POOL':return 'infeasible within pool'
    return str(r.get('minimum',r.get('k_min'))) if r.get('minimum',r.get('k_min')) is not None else '['+str(r.get('lower'))+','+str(r.get('upper'))+']'
def null_post_bounds():
    data=load('DROP_NULLS1231')
    if not data:return
    sk=read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json');models={m['name']:m for m in read(R/'DROP_NULL_FREEZE1231.json')['models']};rows=[]
    for q in data['quantiles']:
        row=dict(q)
        if q['pool']=='P_ALL':
            removed=models[q['model']]['removed'];targets=sorted({(w['j'],w['other_start']+t) for j,w in enumerate(sk['windows']) if j not in removed for t in range(w['length'])});ub=len(targets)
            for field in ['q01','q05']:
                lo,hi=q[field];assert lo!='infinity' and lo<=ub
                row[field]=[lo,ub if hi=='infinity' else min(hi,ub)]
            row['universal_release_upper']=ub
        rows.append(row)
    dump('NULL_POST_BOUNDS1231',dict(utc=utc(),source=pin(R/'DROP_NULLS1231.json'),quantiles=rows,proof='Every P_ALLcase admits release of all targets of all retained windows. No literal run remains, so arbitrary complete bijective charts are a legal equality-law witness. Thus each minimum is <= the distinct active target count, and so are its empirical quantiles. Raw frozen solver results are preserved; only this universal upper is intersected with their bound intervals. No new solver call or raw Eye read.',labels_withheld=True))

def report():
    pilot=load('PILOT1231');replay=load('REPLAY1231');dp=load('DECODE_PILOT1231');drop=load('DROP_ACTUAL1231',dict(rows=[]));null=load('NULL_POST_BOUNDS1231',load('DROP_NULLS1231',dict(quantiles=[])));comp=load('COMPONENT1231',dict(rows=[]));cf=load('COPYFREE1231');di=load('D83_ACTUAL1231',dict(rows=[]))
    lines=['# TKNEAR2 — step1231, lane1','', '**No readable Eye text appeared.** The faster exact chart completion matches all 30 independent oracle cases and all 74 previously resolved pilot minima. It settles all six old unknown one-change cases at minimum zero. Each zero alternative has a scalar-replayed complete bijective chart witness. Faster completion therefore exposes loss of localization power in the equality law, rather than restoring it. A chart witness is weaker than a legal complete TC key.','', 'Start: 2026-11-09T16:10:22Z. Hard deadline: 20:10:22Z. Every UTC second on the owner-declared nonsleeping Mac is charged as awake time. Initial free20080000KiB (19.15GiB); no file deletion was needed. Launch6GiB/stop3GiB; new bulk under3GiB. Temporary files/caches/binaries/inputs/answers/outputs stay under ignored generated/tk1231. Python was absent from the shell PATH, so every run uses /Users/vycdev/eyeloop/venv/bin/python explicitly. No package installation.','', 'One resource qualification: the auxiliary scalar/greedy witness replay overlapped the first paired decoder calls for about11seconds. This briefly exceeded the requested two numerical workers. The overlap is recorded in RESOURCE_QUALIFICATION1231; all subsequent numerical work uses bounded two-worker waves. No unrelated process was touched.','', 'Stage 0 reservations cover every committed JSON reservation metadata file, including only the allowed metadata from steps 1228 and 1230. PINS1231 checks1229at508dba19f, S3at02816852c, decoder/lawatdbb58bf22, A27v3and inherited sealed Eye/eight direct parent metadata. No Eye/parent bytes were opened in source qualification. Fresh books were checked by numeric/provider IDs, normalized titles, URLs and Finnish-versus-Swedish counts before any plant and rechecked against the committed set before the reservation push.','', '|Language|Source|','|---|---|']
    for b in load('SOURCES1231')['books']:lines.append(f'|{b["language"]}|{b["book"]}: {b["title"]} ([public text]({b["url"]}))|')
    lines += ['', 'The source law is unchanged from step 1229: normalize public prose to A27 and project it onto retained copy equalities. It is patched prose, not an uninterrupted natural document. Seed ranges and dependencies are committed in RESERVATIONS1231 and GENERATED_MANIFEST1231.','', 'Exact completion uses DSATUR to find and replay full legal chart assignments, then incremental one-hot SAT with cardinality clauses if greedy completion fails. Only the whole case deadline may stop completion; the old2-second inner cap is removed. Hitting-set calls receive the entire remaining case budget. No oracle disagreement occurred, so the requested10xlegacy fallback was not needed. Per-case times are in ORACLE1231 and REPLAY1231; replay total '+f'{sum(r["seconds"] for r in replay["rows"]):.3f}s, maximum{max(r["seconds"] for r in replay["rows"]):.3f}s.'+' CHART_REPLAY1231 independently checks92,340lifted equalities for the six old unknown zero alternatives.','', '|Pool|Language|Zero-change exact0|One-change localization|POWERED|','|---|---|---:|---:|---|']
    for p in pilot['powers']:lines.append(f'|{p["pool"]}|{p["language"]}|{p["zero_exact"]}/10|{p["one_localized"]}/10|{p["POWERED"]}|')
    lines += ['', 'All 80 fresh pilot minima are exact. Fifteen of the 40 one-change plants admit zero-release equality-chart alternatives. Main structural POWERED=False; FIT_FEW/FIT_MANY/NULLLIKE labels,200full controls/200clause-pattern+100realizable main nulls, all18Eye minimization and eight-parent structural calls are withheld under the Stage2conditional. This does not end the step. At that stopping point the inherited all18full-pool Eye bound was[2,196]. No direct all18minimization or own all18null percentiles were entered. The separately frozen tail may tighten the full-closure bounds by containment, without a new full18fit.','', 'The decoder uses the16windows excluding whole clauses10/11and frees(7,97),(8,95), zero-based body/cell. Every incoming copy tie at a released cell is removed; outgoing uses and109opening/17mask ties remain. Each maximal retained run receives a fresh map. Released plaintext letters are never guessed or supplied. Both decoder arms share the same source equalities; the joint arm adds glyph-chart/segment transport propagation. Supplied-key EN/FI controls in both arms recover4,108/4,108characters overall; four fault calls areUNSAT.','', '|Decoder pilot arm|Certified>=98% plants /4|POWERED|','|---|---:|---|']
    if dp:
        for p in dp['powers']:lines.append(f'|{p["engine"]}|{p["solved"]}/4|{p["POWERED"]}|')
        lines+=['', 'Each arm received four fresh2EN/2FIplants plus one matched null,560seconds percall, at most two workers. Alltenoutputs were sealed and pushed before answer reveal. Nulls are the unchanged24within-body-swap controls preserving protected copy/opening cells, body histograms and no doubles; they are not preproved mathematically TC-impossible. Complete candidates must pass independent literal physical and pull-based all-body re-encryption. Missing candidates are not scored as zero correct characters. REQUEST_DRAFT_1231 is unsubmitted; lane3 retains the job line.']
    if comp['rows']:
        lines+=['','|Synthetic component supplied|Status|Correct /1027|Seconds|','|---|---|---|---:|']
        for r in comp['rows']:lines.append(f'|{r["tag"]}|{r["status"]}|{r.get("correct")}|{r["seconds"]:.3f}|')
        lines+=['','These newly frozen component checks are diagnostics and earn no owner-gate credit; the A/B panel is not regraded.']
    if cf:lines+=['', 'Copy-free TC/K0 retains only109opening+17mask ties. Its2-plant/1-null joint pilot POWERED='+str(cf['POWERED'])+'; statuses '+', '.join(r['status'] for r in cf['rows'])+'.']
    if null['quantiles']:
        lines+=['','The ordered tail uses separately checked minimal action-support cuts: forward lifting observationu to chartt needs actionsu..t-1, while backward lifting includes the observed equal letteru. The equations and released-cell objective stay unchanged;30small oracle cases and all80prior minima must replay before the tail freeze. The original sensitivity pilot is never regraded. The tail measures single-window drops and adds an explicit16-window reference distribution using the unchanged1229null generators. Clause-pattern nulls preserve per-window patterns and coordinates but can disagree on shared physical cells; realizable nulls are full legal TC encodings of unrelated public text. Finite-cap quantiles are intervals, with unproved restricted-pool upper bounds shown as infinity. Full-pool uppers also use the universal witness that releases every active target, leaving no copied-run equations; raw solver receipts stay preserved. They are not exact minimum distributions or population confidence intervals. All tail null distributions and actual-call freezes were pushed before their named Eye calls. No parent bytes enter this tail.','', '|Sixteen-window reference pool|Null kind|N|Exact minima|1% interval|5% interval|','|---|---|---:|---:|---|---|']
        for q in null['quantiles']:
            if q['model']=='skel16_reference':lines.append(f'|{q["pool"]}|{q["kind"]}|{q["n"]}|{q["exact"]}|{q["q01"]}|{q["q05"]}|')
    raw_nulls=load('DROP_NULLS1231')
    if raw_nulls and raw_nulls.get('rows'):
        times=[r['seconds'] for r in raw_nulls['rows']];lines+=['',f'Null solver caps are nominal4seconds; actual per-case wall times include non-preemptible Python construction and thread contention: mean{sum(times)/len(times):.3f}s, maximum{max(times):.3f}s. Every elapsed second is charged to the hard task budget. The raw timing rows are preserved; capped bounds are not exact-minimum samples.']
    if drop['rows']:
        lines+=['','|Removed window(s)|Pool|Eye minimum/bounds|Certified below null1% lower bounds|','|---|---|---|---|']
        for r in drop['rows']:lines.append(f'|{r["model"]}|{r["pool"]}|{fmtbound(r)} ({r["status"]})|{r.get("below_empirical_null_min")}|')
        lines+=['','No single-window-drop fit label is promoted: the sensitivity pilot failed and the scan is exploratory. A false comparison flag means the available bounds do not certify an advantage; it is not proof of a null-like result. Twenty nulls resolve the empirical minimum, not a population1stpercentile.']
    contain=load('ALL18_CONTAINMENT1231')
    if contain:
        lines+=['','The all18closure receives a pure containment deduction from the sealed subset results, not another Eye fit. Full18minimum is at least every subset lower bound. A subset witness remains valid if every target of each omitted window is also released, supplying a full18upper in the same pool. An infeasible subset makes the full closure infeasible in that pool. Eight full-size synthetic extensions pass independent scalar replay before any tail Eye call.','', '|Pool|Deduced full18status|Lower|Upper|','|---|---|---|---|']
        for r in contain['rows']:lines.append(f'|{r["pool"]}|{r["status"]}|{r["lower"]}|{r["upper"]}|')
        lines+=['','These are equality-chart statements. They supply no complete legal TC key, plaintext, missing main-null distribution, fit label or owner-gate credit.']
    if di['rows']:
        lines+=['','The static common-naming dihedral question is a separate law from dynamicTC run splitting. The Stage1case-budget exact hitting engine is reused; general chart coloring alone cannot enforce dihedral membership, so incremental bit-vector SAT enforces exact modular rotations/reflections and all-different common naming. Twelve independent exhaustive D3/D5cases check it, including forbidden3cycles and fixed-point patterns.','', '|Pool|Dihedral Eye bound|At most6refuted|Powered|','|---|---|---|---|']
        for r in di['rows']:lines.append(f'|{r["pool"]}|{fmtbound(r)}|{r.get("at_most6_refuted")}|{r["powered"]}|')
    if load('INPUT_REPLAY1231'):
        lines+=['','Deterministic input replay regenerates80sealed sensitivity packets into a new owned destination:160/160input-and-answer hash comparisons pass, without reading original answers or any Eye/parent input.']
    if load('CONTROLLER_BOUNDARY1231'):
        lines+=['','A coordinator boundary was reloaded after future-stage code was edited following import. Only this clone Git index was locked until all three unchanged copy-free calls finished at their frozen caps. The copy-free function AST matches its pushed loaded revision. A fresh wrapper releases the owned lock, pushes all sealed outputs before grading, and resumes only unstarted stages. No scientific call repeats; the sandbox denied the initial psinspection before any process signal.']
    props=[]
    for p in sorted(R.glob('RUNG_proposal*.json')):
        x=read(p);props.append((p.stem,x));lines+=['',p.stem+': '+str(x.get('powers'))+'.']
    gate_files=[p for p in R.glob('*GATE1231.json')]+[p for p in R.glob('RUNG_GATE_*.json') if 'FREEZE' not in p.name and 'SEAL' not in p.name];recs=[p for p in R.glob('*RECOVERY1231.json')]+list(R.glob('RUNG_RECOVERY_*.json'))
    lines+=['',f'Owner gate result files:{len(gate_files)}. Recovery result files:{len(recs)}. No readable Eye text. No Tier2promotion, family exclusion from a cap, job submission or external research posting. The exact main/skeleton constraints, empirical null comparisons and capped decoder outcomes are kept separate.','', 'Prior1226scope(new2193) is mapped without reopening continuing-transport hosts: SWAP T1gatePASSwith capped Eye call; fixed Saddle host-prefix inconsistency; strict all-spans-nonliteral admission rejects Eye/eight parents at17/18, not a general SWAP-family exclusion.','', 'No step1228/1230scientific result was opened or analyzed; only committed reservations and committed pending rows were used for bookkeeping. No longjob path/clone/process or non-copy marathon design was used; no private fixture, historical Eye answer, game/Steam/save/login, contact, unrelated-process intervention, system/power setting or event log was accessed. AGENTS.md and historical scientific pins remain unchanged. Compact receipts and exact reproduction recipes are under results/tknear2_1231_20261109; bulk is ignored generated/tk1231.','', 'NEXT: '+NEXT,'']
    (ROOT/'notes/TKNEAR2_20261109.md').write_text('\n'.join(lines))

def manifest():
    clock('manifest',True);files=[];sealed={}
    for p in R.glob('CALL_*.json'):
        r=read(p)
        if 'recovery' in r.get('tag','').lower():sealed[r['input']['path']]=r['input']
    for p in sorted(G.rglob('*')):
        if p.is_file() and not p.name.endswith('.tmp'):
            rel=str(p.relative_to(ROOT));files.append(sealed.get(rel) or pin(p))
    assert sum(r['bytes'] for r in files)<3*1024**3,'NEW_BULK_LIMIT';chunks=[]
    for i in range(0,len(files),500):p=R/f'MANIFEST1231_{i//500:03d}.json';write(p,dict(files=files[i:i+500]));chunks.append(pin(p))
    import importlib.metadata
    dump('GENERATED_MANIFEST1231',dict(utc=utc(),files=len(files),bytes=sum(r['bytes'] for r in files),chunks=chunks,dependencies={p:importlib.metadata.version(p) for p in ['ortools','python-sat','z3-solver','numpy']},python=sys.version,regeneration='Public source URLs/body hashes inSOURCES1231; normalize usingtk1231_model.corpus; reservations/seeds and each stage freeze pin exact settings. tk1231_stage1 reproduces30small oracle cases and80prior synthetic inputs from1229bulk; tk1231_stage2 pilot regenerates80fresh cases; tk1231_decoder.decoder_plant regenerates A/B and component packets; tk1231_reproduce.py recreates80pilot inputs with160hash checks; tk1231_fastcheck replays the sharper support variant; tk1231_tail regenerates copy-free/null panels; tk1231_dihedral regenerates static group plants. Run only in a new owned destination with current deadline guards, preserving frozen historical outputs. Actual input calls are never implicitly authorized by this recipe.',bulk_ignored=True,Eye_recovery_input_pins_reused_without_rehash=list(sealed)))

def publish():
    clock('closeout',True);fold_pending();null_post_bounds();report();manifest();pilot=load('PILOT1231');dp=load('DECODE_PILOT1231');ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();daily='''<!-- BEGIN_DAILY_STEP1231 -->
## Daily summary — November9,2026, step1231

We built a faster exact way to complete the card charts and checked it against small exhaustive puzzles.
All six old unfinished examples now have valid alternatives with no changed copied letters, which explains why speed alone did not improve sensitivity.
The new English and Finnish practice test still missed its required sensitivity, so its fit labels stayed withheld.
We continued with controlled decoding and comparisons of the copied-passage windows while keeping unfinished searches separate from exclusions.
No readable Eye text appeared, and the remaining evidence is recorded with its limits in the report.
<!-- END_DAILY_STEP1231 -->

''';s=re.sub(r'<!-- BEGIN_DAILY_STEP1231 -->.*?<!-- END_DAILY_STEP1231 -->\s*','',s,flags=re.S)
    rows='\n\n### TKNEAR2 — step1231\n\n|Tier1|Hypothesis|Result|\n|---|---|---|\n'
    rows+='|new2194 / TK1231|Faster exact chart completion restores TC/K0 near-copy sensitivity.|30/30independent small oracle agreements;74/74prior resolved minima replay;6/6unknowns resolve exact0with92,340scalar chart checks. Fresh one-change localization6/6/7/6of10, zero40/40; all80minima exact. UNPOWERED, fit labels withheld. [Report](TKNEAR2_20261109.md).|\n'
    rows+='|new2182 / TK1231|Joint TC/K0 versus1168baseline decodes the16-window skeleton with two free cells.|'+str(dp['powers'] if dp else 'NOT_COMPLETE')+'; supplied-key4,108/4,108characters and4faultUNSATs. No gate credit from supplied components. [Report](TKNEAR2_20261109.md).|\n'
    rows+='|new2192-TC / TK1231|Copy-free TC/K0 needs only109opening/17mask ties.|'+str(load('COPYFREE1231',{}).get('POWERED','notcompleted'))+' powered; exact/capped statuses and ordered window-drop/dihedral/proposal tail stay separately scoped. [Report](TKNEAR2_20261109.md).|\n'
    scan=load('DROP_ACTUAL1231',dict(rows=[]));d83=load('D83_ACTUAL1231',dict(rows=[]))
    rows+='|TK1231-window-drop|Single-window removal distinguishes the Eye from matched copy-pattern nulls.|'+str(len(scan['rows']))+'structural calls; no zero-release admission is possible by the known16window/10-11contradictions. Exact positive minima, finite bounds and own16window null percentiles are separated; no fit label after failed sensitivity. [Report](TKNEAR2_20261109.md).|\n'
    rows+='|TK1231-D83|Incremental binary-coordinate SAT completes common dihedral naming at<=6releases.|12exhaustive D3/D5oracle agreements; fresh power and two-pool six-cell bounds: '+str([{k:r.get(k) for k in ['pool','status','lower','upper','at_most6_refuted','powered']} for r in d83['rows']])+'. Static group law only, no plaintext. [Report](TKNEAR2_20261109.md).|\n'
    for path in sorted(R.glob('RUNG_proposal*.json')):
        prop=read(path);rows+='|TK1231-'+path.stem+'|Most Eye-specific previously untried window-drop release pattern, selected prospectively before fresh decoder plants.|'+str(prop.get('powers'))+'; selection is exploratory and gates remain separately frozen. [Report](TKNEAR2_20261109.md).|\n'
    rows+='|new2193 / TK1231 scope map|Preserve prior1226 distinctions.|SWAP T1gatePASSwith cappedEye; Saddle host-prefix contradiction; strict17/18fact excludes all-spans-nonliteral admission only. [Prior report](CONTGATE_20261109.md).|\n'
    ledger.write_text(daily+s+rows)
    (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**No readable Eye text appeared.** The faster chart solver matches 30 exhaustive cases, but the fresh sensitivity pilot remains unpowered. Both TC/K0 decoder arms recovered 0/4 plants.\n\nThe sixteen-window minimum is 2, and containment gives full-closure bounds of [2,27] in both pools. These are chart results; no complete Eye key was recovered. The report separates exact bounds, capped searches and withheld labels.\n\n[Report](notes/TKNEAR2_20261109.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: '+NEXT+'\n')
    data=read(ROOT/'data/research-map.json');nodes={n['id']:n for n in data['nodes']};n=nodes['coreskel3-1225-s3'];n['title']='S3 literal and near-copy laws1225–1231';n['description']=n['title'];n['observed']+=' Step1231: exact chart completion30/30oracle,74/74resolved replay,6/6old unknowns exact0; fresh TC pilot localization6/6/7/6of10 with40/40zero controls, all80minima exact, UNPOWERED. Released16window joint/baseline decoder and ordered copy-free/window-drop/dihedral tail recorded separately.';n['limits']+=' Faster exact completion reveals equality-law insensitivity; chart admission is weaker than a legal TC key. No fit labels from the failed pilot and no exclusion from capped recovery.';n['next']=NEXT;n['evidence'].append(dict(label='TKNEAR2 exact completion, sensitivity, decoder and ordered tail',path='notes/TKNEAR2_20261109.md'))
    n=nodes['coreskel3-1225-public'];n['observed']+=' Step1231static dihedral tail preserves group-specific completion and reports power separately; seeTKNEAR2.';n['evidence'].append(dict(label='TKNEAR2 dihedral and copy-window comparisons',path='notes/TKNEAR2_20261109.md'));n['next']=NEXT;data['updated']='2026-11-09';write(ROOT/'data/research-map.json',data)
    subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    for p in load('PINS1231')['pins']:assert sha((ROOT/p['path']).read_bytes())==p['sha256']
    old=subprocess.check_output(['git','show','508dba19f:AGENTS.md']);assert old==(ROOT/'AGENTS.md').read_bytes()
    dump('FINAL1231',dict(utc=utc(),charged_awake_seconds=clock('final'),free_bytes=shutil.disk_usage(ROOT).free,oracle=30,prior_replay=74,unknowns_resolved=6,main_POWERED=False,main_Eye_minimum=None,main_original_P_ALL_bounds=[2,196],tail_full18_containment=load('ALL18_CONTAINMENT1231',{}).get('rows'),main_null_percentiles=None,decoder_powers=dp['powers'] if dp else None,copyfree_power=load('COPYFREE1231',{}).get('POWERED'),readable=False,AGENTS_unchanged=True,next=NEXT))
    checkpoint('final scoped report ledger map and manifests',True)
if __name__=='__main__':globals()[sys.argv[1]]()
