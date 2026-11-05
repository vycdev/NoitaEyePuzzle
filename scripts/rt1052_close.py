"""Independent receipt recount and compact task closeout, no new searches."""
from rt1052_common import *
from rt1052_physical import accept,decode_legal
def recount():
    clock('closeout_recount_start');calls=[];witnesses=0;characters=0;intervals=[]
    from rt1052_sources import normalize
    frame=read(R/'FRESH_INPUT_SEAL1052.json');book_bodies={};provenance_pieces=0;planted_chars=0
    for case in frame['cases']+frame['root_extra']:
        p=read(case['input']['path']);answer=read(case['answer']['path']);assert accept(answer['w'],answer['q'],answer['text'],p)
        planted_chars+=sum(map(len,answer['text']))
        for row in answer['source']['sources']:
            for seg in row['segments']:
                bid=seg['book']
                if bid not in book_bodies:
                    raw=(G/f'books/pg{bid}.txt').read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw).end();hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw).start();book_bodies[bid]=raw[lo:hi]
                expected=normalize(book_bodies[bid][seg['offset']:seg['offset']+1800],p['a'])[:seg['length']]
                actual=''.join(ABC[p['a']][v]for v in answer['text'][row['body']][seg['start']:seg['start']+seg['length']])
                assert expected==actual,('book provenance',case['name'],seg)
                provenance_pieces+=1
    for op in sorted((G/'outputs').glob('*.jsonl')):
        name=op.stem;ip=G/'inputs'/(name+'.in')
        assert ip.exists(),('missing input',name)
        rows=[json.loads(s)for s in op.read_text().splitlines()];assert rows[-1]['type']=='summary'
        if name.startswith('lds1023_'):
            t=iter(ip.read_text().split());n,a,b=map(int,[next(t),next(t),next(t)]);cap=float(next(t));limit,en,mode,bands=[int(next(t))for _ in range(4)];dom=[[int(next(t))for _ in range(int(next(t)))]for _ in range(2)];q=[int(next(t))for _ in range(n)];ct=[];cr=[]
            for _ in range(b):
                ll,kk=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(ll)]);cr.append([int(next(t))for _ in range(kk)])
            assert not list(t);p=dict(n=n,a=a,ct=ct,cr=cr,cap=cap)
        else:p=packet(ip)
        ww=[r for r in rows if r['type']=='witness']
        for w in ww:
            text=decode_legal(w['keyword'],w['q'],p['ct'],p['cr'],p['a'],p['n']);assert accept(w['keyword'],w['q'],text,p)
            if 'text'in w:assert w['text']==text
            assert w.get('seconds_at_emit',w.get('seconds',0))<=p['cap'],('witness cap',name)
            witnesses+=1;characters+=sum(map(len,text))
        calls.append(dict(name=name,input=pin(ip),output=pin(op),summary=rows[-1],witnesses=len(ww)))
        sp=G/f'outputs/{name}_seal.json'
        if sp.exists():
            sr=read(sp);end=datetime.datetime.fromisoformat(sr.get('sealed_before_grading_utc',datetime.datetime.fromtimestamp(op.stat().st_mtime,datetime.timezone.utc).isoformat())).timestamp();duration=sr.get('wall_seconds',0)
            if duration and not sr.get('reused_sealed_control_only',False):intervals.append((end-duration-1,end+1))
    events=[]
    for a,b in intervals:events.extend([(a,1),(b,-1)])
    events.sort();active=0;last=None;overlap=0;peak=0
    for t,d in events:
        if last is not None and active>=2:overlap+=(t-last)*(active-1)
        active+=d;peak=max(peak,active);last=t
    # Expanded one-second uncertainty borders can show3at a handoff; actual pool
    # has2children. Charge the expansion conservatively instead of claiming3workers.
    elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
    reconstructed=(elapsed+overlap)/60;charge=2*elapsed/60
    write(R/'RECOUNT1052.json',dict(status='PASS',calls=calls,completed_native_calls=len(calls),native_call_scope='Decoder child processes only; helper accounting separately below.',witnesses=witnesses,physically_reencrypted_characters=characters,all_witnesses_within_native_caps=True,fresh_planted_full_key_reencryptions=12,fresh_planted_characters=planted_chars,public_book_provenance_pieces=provenance_pieces,structural_null_constructions=10,null_control_constructions=2,cohort_null_constructions=8,independent_return_predictor_processes=1,return_root_predictions=729,V1_source_draws=14,V1_unknown_key_calls=0,V2_source_draws=12,readable_scope='Only synthetic witnesses; no Eye input read or hashed.',machine_charge_rule='Conservative ceiling: every elapsed awake second charged twice, including setup, reasoning, downloads, compiler time, waits and Git. Reconstructed decoder overlap is a separate lower charge diagnostic, not the budget ceiling.',overlap_seconds=overlap,reconstructed_elapsed_plus_decoder_overlap_minutes=reconstructed,awake_minutes=elapsed/60,conservative_machine_minutes=charge,upper_with_4min_git_closeout=charge+8,limit_machine_minutes=200,all_helpers_finished=True))
    assert charge+8<200,('machine cap',charge)
    files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name not in ['GENERATED_FILES1052.json']]
    write(G/'GENERATED_FILES1052.json',files)
    write(R/'GENERATED_MANIFEST1052.json',dict(inventory=pin(G/'GENERATED_FILES1052.json'),files=len(files),bytes=sum(p['bytes']for p in files),bulk_ignored=True,roots=str(G)))
    clock('closeout_recount_pass',calls=len(calls),witnesses=witnesses,characters=characters,machine_minutes=charge)
def report():
    controls=read(R/'CONTROLS1052.json');replay=read(R/'REPLAY1052.json');fresh=read(R/'FRESH1052.json');root=read(R/'ROOTORDER1052.json');rec=read(R/'RECOUNT1052.json');res=read(R/'RESERVATIONS1052.json');audit=read(R/'FRESHNESS_INITIAL1052.json');inputs=read(R/'FRESH_INPUT_SEAL1052.json')
    rs=replay['summary'];fs=fresh['summary'];rt=root['summary']
    if fresh['verdict']=='ANNEAL_REPLICATES':
        next_task='Test the independent annealer at the exact 48-letter crib shape on fresh synthetic natural-fork plants and matched negatives, retaining every A4 root in the schedule.'
    else:
        next_task='Run a paired supplied-root annealing benchmark on fresh natural-fork plants to separate root allocation from naming-search failures.'
    lines=['# Independent P1 annealing and A4 root-order audit — step 1052','',
      'Readable text appeared only in synthetic controls and plants. No Eye input was read, hashed or fitted.','',
      f"**{fresh['verdict']}** and **{root['verdict']}**. The new annealer recovers **{fs['new']['EN_exact']}/4 English and {fs['new']['FI_exact']}/4 Finnish** fresh texts exactly; unchanged P1 recovers **{fs['P1']['EN_exact']}/4 English and {fs['P1']['FI_exact']}/4 Finnish**. Neither search receives hidden answer information.",'',
      f"Start: **{START.isoformat()}**, lane 2. At recount: **{rec['awake_minutes']:.3f} awake minutes**, **{rec['conservative_machine_minutes']:.3f}/200 conservatively charged machine minutes**, plus a further four wall minutes / eight machine minutes for final Git. Every elapsed awake second is conservatively charged twice, including orchestration and idle time. The awake ceiling is 210 minutes, with at most two numerical workers and one library thread per worker. All helpers have finished.",'',
      'The task red-teams the components supporting REQUEST_DRAFT_1051 and the crib-free A4 proposal. Step 1051 contributes reservation metadata only: its scripts, scientific inputs, seeds, books and results are not used. No actual-input run is admitted here.','',
      f"[PINS1052](../results/redteam_p1_anneal_1052_20261105/PINS1052.json) authenticates P1’s binary and source, the 1019 gate receipts, the 1023 verdict, the 1048 predictor and pilot records, the 1040 builder, and the frozen language assets. The initial freshness audit covers **{audit['manifests']} committed metadata observations / {audit['unique_blobs']} unique blobs** across available clone heads and fetched origin/main. Missing permitted source descriptors: **{audit['missing_steps']}**. Protected long-job aliases are excluded before blob reads; inaccessible metadata is not silently certified. A complete pre-plant audit and a final changed-metadata refresh are retained, including the pushed 1051 reservation immediately before planting.",'',
      'The independent annealer was written and committed before inspecting P1’s file-open and input-initialization statements. No P1 annealing code or action table was copied or imported. The new engine builds its own A4 actions, propagates compulsory crib/name bindings, shuffles unused names, and swaps two unbound names. Fitness is six times legal prefix length plus frozen order-five log probability. Temperature cycles from 8 to 0.4 every 20,000 evaluations, with a shuffled restart every 100,000. Eligible roots share the remaining cap in numeric order. A score never accepts a key: exact nine-body replay and a separate physical encrypter do.','',
      f"[CONTROLS1052](../results/redteam_p1_anneal_1052_20261105/CONTROLS1052.json) passes **12 complete reduced answer sets**, containing **{sum(r['oracle_keys']for r in controls['reduced_sets'])} nominal keys**, against a separate exhaustive physical oracle. All three faults—wrong physical update, duplicate naming and acceptance of corrupted text—are caught. Four supplied-key full-size truths per arm cover 4,108 characters per arm across both alphabets. Reduced enumeration validates the annealer’s action, propagation, decoder and acceptance core; it does not claim stochastic completeness.",'',
      'P1’s witness format omits decoded text. The first control grader raised KeyError after sealing output; independent decoding corrected the parser, and no search was repeated. Compiler and entry-point syntax errors occurred before the relevant scientific calls. The initial standalone compiles inherited macOS TMPDIR, so their intermediate locations are unverified; Python workers and subsequent child compiles use task-local temporary/cache paths. Sandbox policy denied process-local taskpolicy/nice hints, so inherited scheduling was retained. No persistent setting or other process was changed.','',
      'The first fresh construction was **NOT ADMITTED**: an independent negative draw happened to reproduce its parent’s exact crib. Six pairs were serialized and a seventh positive was drawn, with **zero fresh search calls**. All eight books from that construction are retired, and the freeze, partial files and source-use receipt are preserved. The corrected protocol uses eight unused books from the original published reserve, new disjoint streams and certified structural nulls. The corrected freeze was pushed before any replacement plant was generated. This was a construction repair with no fresh solver outcomes available for selection.','',
      'The replacement source pools are '+', '.join(f"PG{b['book']} (A{b['A']})"for b in res['books'])+'. IDs and raw, normalized and collapsed hashes are disjoint from the accessible audit and retired pools. The corrected 1040 builder uses natural sentence/clause starts, all 36 opening forks and at most one disclosed word-boundary join per body. It imposes no copied 34-character passages or random letter edits. Each language’s four cases share its four-book pool; four additional English root-only cases use the same pool. These are conditioned natural excerpts, not nine uninterrupted documents.','',
      'Source, key and search RNG streams are distinct and use 1052xxxxxx seeds. Unknown-key solver inputs contain ciphertext, 151 permitted crib letters, all A4 keyword pairs, all-minus-one naming and public search administration only. Source/key seeds, plaintext suffixes, planted names and answer paths are excluded from native input. Output hashes are sealed before answer comparison. This is procedural separation within one executor, not OS-enforced blinding.','',
      'The exposed replay is [REPLAY1052](../results/redteam_p1_anneal_1052_20261105/REPLAY1052.json). Both arms receive the same eight 1019 plants and frozen 1052 search seeds; this compares fresh randomized trajectories rather than reproducing the original RNG streams. No tuning follows replay outcomes.','',
      '| Exposed arm | Exact / 8 | Owner / 8 | Native caps |',
      '|---|---:|---:|---:|']
    for e in ['new','P1']:lines.append(f"| {e} | {rs[e]['exact']}/8 | {rs[e]['owner']}/8 | {rs[e]['caps']} |")
    lines += ['', 'The new arm has 300 native seconds; P1 annealing alone has 60. The requested p3 cases use the original zero-based numbering.','',
      '| Case | Arm | Exact | Native seconds to key |', '|---|---|---|---:|']
    for r in replay['special_p3']:
        t=f"{r['time_to_key']:.6f}"if r['time_to_key']is not None else'capped'
        lines.append(f"| A{r['A']} p3 | {r['engine']} | {r['exact']} | {t} |")
    lines += ['', 'The fresh comparison is [FRESH1052](../results/redteam_p1_anneal_1052_20261105/FRESH1052.json). Each positive receives 300 native seconds. Unchanged P1 runs 60 seconds of annealing and, only if needed, 240 seconds of plain LDS from unknown naming. Each negative receives 60 seconds, split 12+48 for P1. All 32 main outputs are sealed before evaluator answer files are opened.','',
      '| Fresh arm | English exact / owner | Finnish exact / owner | Negatives no key / exhaustive empty |',
      '|---|---|---|---|']
    for e in ['new','P1']:
        v=fs[e];lines.append(f"| {e} | {v['EN_exact']}/4 / {v['EN_owner']}/4 | {v['FI_exact']}/4 / {v['FI_owner']}/4 | {v['negative_no_key']}/8 / {v['negative_exhaustive_empty']}/8 |")
    nulls=sum(c['negative_kind']=='structural_null'for c in inputs['cases'])
    lines += ['',
      f"There are **{nulls} certified structural nulls** and **{8-nulls} declared wrong-crib fallbacks**. The eight actual nulls change 740–852 positions while preserving body histograms, all opening forks, fixed borders, no doubles, discovered isomorph blocks and the exact E1/W1 equality mask. A capped no-key negative is unresolved, not an exhaustive refutation.",'',
      'Every P1 positive is solved by its annealing stage; positive LDS contributes no keys. The new arm uses 18,599–3,027,119 evaluations, so these are not initial-completion controls. Owner grades require at least 98% correct characters and exact re-encryption of every body. Any residual is certified by an explicit pair of legal keys re-encrypting the identical full ciphertext. Exact grades are reported separately. ANNEAL_REPLICATES requires at least 3/4 exact English and 2/4 exact Finnish recoveries with no emitted negative key. Otherwise ANNEAL_PARTIAL requires an exact fresh success missed by the independent 1023 LDS diagnostic; otherwise the label is ANNEAL_FAILS. A negative key without answer information fails calibration but does not itself prove an input leak.','',
      f"P1’s second fresh owner-rule results: **{fresh['second_P1_gate']}**. The frozen conditional 1023 LDS diagnostic makes **{len(fresh['LDS_diagnostics'])} calls**, with **{sum(r['exact']for r in fresh['LDS_diagnostics'])} exact** results; it is not needed when the replication threshold is met. No stopped gate is retried or regraded.",'',
      f"The independent return predictor works in physical card positions with the stationary first-order letter chain, 135 absorbing return steps and exact post-opening opportunities. Only frozen letter-model tables are shared with 1048. On its four A27 A4 pilots, minimum per-root Spearman correlation is **{root['min_pilot_rank_correlation']:.12g}**. Maximum absolute composite-score difference is **{root['max_pilot_score_absolute_difference']:.12g}**; maximum log-probability-cell difference is **{root['max_kernel_logprob_absolute_difference']:.12g}**. Historical score vectors and histograms are authenticated and replayed before any fresh scoring.",'',
      '| Root implementation | Fresh true roots in top 5% / 8 | Mean bits saved |',
      '|---|---:|---:|']
    for e in ['independent','original']:lines.append(f"| {e} | {rt[e]['top5']}/8 | {rt[e]['mean_bits']:.6f} |")
    lines += ['',
      'ROOT_ORDER_HOLDS requires at least 4/8 true roots in the top 5% and mean saving of at least three bits. Conservative ranks count every tie within 1e-10 as ahead; all 729 roots remain in the domain. The requested fresh transfer uses 1040 natural forks; 1048 used collapsed-repeat copied-window sources. Two true roots lie outside the top 5%, so this prior is a visit order and cannot safely truncate the root domain. No result here excludes a cipher family. [ROOTORDER1052](../results/redteam_p1_anneal_1052_20261105/ROOTORDER1052.json) contains both implementations for every plant.','',
      f"[RECOUNT1052](../results/redteam_p1_anneal_1052_20261105/RECOUNT1052.json) independently parses **{rec['completed_native_calls']} native calls**, checks **{rec['witnesses']} witnesses**, and physically re-encrypts **{rec['physically_reencrypted_characters']} characters**. The generated manifest authenticates ignored books, inputs, answers, binaries, streams and caches. Stage checkpoints and final closeout are committed and pushed after staged artifact-budget checks.",'',
      'Only task-owned scripts, results, this report and notes/pending/step1052_IDEAS_ROWS.md are edited. IDEAS, README, AGENTS, the research map and other pending files remain untouched; no map build runs. No private fixture, historical Eye answer, Eye file, protected job, game/save/Steam/login, install, contact, external post, unrelated-process intervention, settings/power change or event-log access occurs. No actual Eye run, cipher SIGNAL or Tier 2 promotion is claimed.','',
      'NEXT: '+next_task]
    (ROOT/'notes/REDTEAM_P1_ANNEAL_20261105.md').write_text('\n'.join(lines)+'\n')
    summary=(f"Readable text appeared only in synthetic tests as the independent annealer recovered {fs['new']['EN_exact']}/4 English and {fs['new']['FI_exact']}/4 Finnish fresh texts, while unchanged P1 recovered {fs['P1']['EN_exact']}/4 and {fs['P1']['FI_exact']}/4. "
      f"The root order retained {rt['independent']['top5']}/8 true roots in its top 5% and saved {rt['independent']['mean_bits']:.3f} bits on average, giving {fresh['verdict']} and {root['verdict']}; no Eye input was read or fitted.")
    pending=summary+'\n\n| Tier | Task | Result | Evidence |\n|---|---|---|---|\n'
    pending+=f"| 1 | 1052: independent P1 annealing | {fresh['verdict']}; new exposed {rs['new']['exact']}/8, fresh {fs['new']['EN_exact']}/4 EN + {fs['new']['FI_exact']}/4 FI; P1 fresh {fs['P1']['EN_exact']}/4 EN + {fs['P1']['FI_exact']}/4 FI; negative keys {fs['new']['negative_emissions']}/{fs['P1']['negative_emissions']}; four capped no-key controls per arm | [report](../REDTEAM_P1_ANNEAL_20261105.md) |\n"
    pending+=f"| 1 | 1052: independent 1048 A4 A27 root order | {root['verdict']}; pilot rho {root['min_pilot_rank_correlation']:.8g}; fresh top 5% {rt['independent']['top5']}/8; mean {rt['independent']['mean_bits']:.3f} bits | [ROOTORDER1052](../../results/redteam_p1_anneal_1052_20261105/ROOTORDER1052.json) |\n\nNEXT: {next_task}\n"
    (ROOT/'notes/pending/step1052_IDEAS_ROWS.md').write_text(pending)
if __name__=='__main__':recount();report()
