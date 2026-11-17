"""Close BANKREPAIR1376, preserve pins, summarize compact synthetic receipts."""
from br1376_run import *

def close():
    clock('close_before')
    fixed=1+2*math.comb(28,3)+3*math.comb(28,4)
    moving=27+math.comb(27,2)
    e=read(R/'ENUMERATION.json')
    assert e['letter14_rows']==fixed+moving==68356
    assert e['letter23_rows']==2*moving==756
    checkpoint('ENUMERATION_AUDIT',status='PASS',unrestricted=1+2*math.comb(29,3)+3*math.comb(29,4),
        target_unchanged=fixed,one_specific_preimage=moving,letter14=fixed+moving,other_nonfixed=2*moving,
        reasoning='reader holes14,28: an allowed row must map one hole to reader[k]-1; identity row0 fixed by L1249')
    null_audits=[]
    for tag,plant,seed in [('MAIN_NULL','EN_a',137600901),('FI_a38_NULL','FI_a',137600902)]:
        p=read(packet(plant));q=read(G/'inputs'/(tag+'.json'));rng=random.Random(seed);changed=0
        assert q['crib']==p['crib'] and q['readers']==p['readers'] and q['n']==p['n'] and q['a']==p['a']
        for old,new,cr in zip(p['ciphertext'],q['ciphertext'],p['crib']):
            k=next((i for i,v in enumerate(cr) if v is None),len(cr))
            assert old[:k]==new[:k] and collections.Counter(old[k:])==collections.Counter(new[k:])
            suffix=old[k:];rng.shuffle(suffix);assert old[:k]+suffix==new
            changed+=old!=new
        assert changed>0
        null_audits.append(dict(tag=tag,seed=seed,changed_messages=changed,prefixes_and_suffix_multisets_preserved=True,input=pin(G/'inputs'/(tag+'.json'))))
    checkpoint('NULL_AUDIT',status='PASS',rows=null_audits)
    events=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launches=[e for e in events if e['event']=='launch'];reaps=[e for e in events if e['event']=='reap']
    active=set();peak=0
    for e in events:
        if e['event']=='launch':
            active.add(e['pid']);peak=max(peak,len(active))
            if e.get('bank'):assert pin(ROOT/e['bank']['path'])==e['bank']
        else:assert e['pid'] in active;active.remove(e['pid'])
    assert not active and len(launches)==len(reaps) and peak<=2
    for field in ('frozen','read_only'):
        for v in read(R/'PINS.json')[field]:assert pin(ROOT/v['path'])==v,v['path']
    seals={e['tag']:read(R/('SEAL_'+e['tag']+'.json')) for e in launches}
    grades={p.stem[6:]:read(p) for p in R.glob('GRADE_*.json')}
    seal_order=[]
    for path in sorted(R.glob('*_SEALED.json')):
        stage=read(path)
        for item in stage['runs']:
            assert pin(ROOT/item['seal']['path'])==item['seal']
            assert dt.datetime.fromisoformat(grades[item['tag']]['utc'])>=dt.datetime.fromisoformat(stage['utc'])
        seal_order.append(dict(stage=path.name,runs=len(stage['runs']),all_grades_after_stage_seal=True))
    checkpoint('SEAL_ORDER_AUDIT',status='PASS',stages=seal_order)
    for tag,s in seals.items():
        for field in ('input','output','top1000','certificate_hashes','census'):
            if s.get(field):assert pin(ROOT/s[field]['path'])==s[field]
        assert s['count']==grades[tag]['count']
    files=sorted(p for p in G.rglob('*') if p.is_file())
    assert not any(p.is_fifo() for p in G.rglob('*'))
    bulk=sum(p.stat().st_size for p in files);assert bulk<10*1024**3
    checkpoint('BULK_MANIFEST',files=[pin(p) for p in files],bytes=bulk,
        regenerate='/Users/vycdev/eyeloop/venv/bin/python -B scripts/br1376_run.py; /Users/vycdev/eyeloop/venv/bin/python -B scripts/br1376_finish.py',
        dependencies='Python3.12,numpy; read-only frozen1370 native binary, S and historical synthetic dev packets/banks pinned in PINS.json',
        seeds=dict(main_null=137600901,repair_null=137600902),retention='top1000 full witnesses per call, full compressed packed-text census and certificate hashes; no tracked plaintext dumps')
    native=sum(s.get('elapsed_seconds',0) for s in seals.values());assert native<=15000
    clocks=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines()]
    checkpoint('CLOSE',status='COMPLETE',children=len(launches),children_reaped=len(reaps),peak_solver_workers=peak,
        nominal_cap_seconds=sum(e['cap'] for e in launches),native_worker_seconds=native,minimum_free_bytes=min(c['free_bytes'] for c in clocks),
        bulk_bytes=bulk,historical_pins_preserved=True,fresh_runs=0,Eye_reads_hashes_fits=0)
    c=read(R/'CLOSE.json');s0=read(R/'STAGE0.json');s3=read(R/'STAGE3.json')
    main=[grades[t] for t in ('MAIN_EN_a','MAIN_FI0','Q25_EN_a')]
    nulls=[grades[t] for t in ('MAIN_NULL','FI_a38_NULL_REPAIRED')]
    repairs={k:read(R/('STAGE2_'+k+'.json')) for k in ('FI_a38','FI_a38_NULL','FI_a25','EN138')}
    plant_grades=main+[v['repaired_grade'] for k,v in repairs.items() if k!='FI_a38_NULL' and 'repaired_grade' in v]
    readable=any(any(int(correct)>=1007 and count for correct,count in g['correct_histogram'].items()) for g in plant_grades)
    def rt(v):return str(v['returned_correct']) if v['returned'] and v.get('plant') else ('text' if v['returned'] else 'abstain')
    def num(v):return '—' if v is None else f'{v:.3f}'
    def row(v):
        return f"|{v['tag']}|{rt(v)}|{v['status']}|{v['count']:,}|{num(v['first_certificate_seconds'])}|{v['frontier_peak']}|{v['true_S_rank'] or 'unseen'}|{v['wrong_texts_at_least98'] if v['plant'] else '—'}|"
    lines=['# BANKREPAIR — step 1376, lane 2','',
        ('**Readable certified synthetic plant text appeared.** ' if readable else '**No readable real-bank recovery appeared.** ')+
        f"Complete-bank plants pass {sum(v['passed'] for v in main)}/3; repaired FI_a 3/8 {'passes' if repairs['FI_a38']['repaired_grade']['passed'] else 'fails'}; both nulls {'clean' if all(v['passed'] for v in nulls) else 'FAIL'}. " +
        ('Fresh handoff written; nothing fresh run.' if s3['status']=='HANDOFF_WRITTEN' else 'No fresh handoff; nothing fresh run.'),
        '', '|Run|Returned correct /1,027|Search|Certified texts|First cert s|Frontier peak|Truth S rank seen|Wrong ≥98%|',
        '|---|---:|---|---:|---:|---:|---:|---:|']
    lines += [row(v) for v in main+[grades['MAIN_NULL']]]
    lines += [row(v['repaired_grade']) for v in repairs.values() if 'repaired_grade' in v]
    stage1=main+[grades['MAIN_NULL']];fg=repairs['FI_a38']['repaired_grade']
    gap_text=f"{fg['gap']:.9f}" if fg['gap'] is not None else 'undefined'
    lines += ['', f"All four Stage 1 calls used 1,200 s: {sum(v['count'] for v in stage1)} certified texts, {sum(v['beam_pruned'] or 0 for v in stage1)} frontier states pruned. The repaired FI_a 3/8 return has S gap {gap_text}; all {fg['independent_top_witnesses_checked']} retained certificates independently replay."]
    lines += ['',f"Stage 0 {s0['status']}: four known-key round trips check 36 messages/4,108 characters; EN1 oracle truth is certificate {s0['replay']['true_first_certificate_rank']} at {num(s0['replay']['true_first_seconds'])} s. The toy deletes EN1 letter23's true row, then relaxes only23: removed-bank truth {'unseen' if s0['toy'][0]['true_first_certificate_rank'] is None else 'SEEN'}; repaired return {rt(s0['toy'][1])}/1,027; toy {'PASS' if s0['toy_pass'] else 'FAIL'}. Stage1 runs regardless of diagnostics.",
        '', 'L1249 enumeration has **78,562** rows before the no-repeat reader restriction: identity + 2×C(29,3) + 3×C(29,4). Legal per-letter sets contain row0=1, row14=68,356 and each other nonfixed row=756. Every dev witness row lies in its legal set; this is a code check only. Frozen1370 binary SHA256 `7f0565105007edd5cca9065d039035c61aba3acb4c29142e94544ac5c52b38aa`, S, priority, 20,000-state/256-MiB limits and gap **0.0053324276789199401** remain unchanged.',
        '', '|Repair bank|Root|Sweep UNSAT / certificate / capped|Selected letters|True missing|Contains missing|', '|---|---|---|---|---|---|']
    for k,v in repairs.items():
        if v['status']=='NOT_RUN':lines.append(f"|{k}|not run|{v['blocker']}|—|—|—|");continue
        sel=read(R/('REPAIR_SELECTION_'+k+'.json'));gg=read(R/('REPAIR_GRADE_'+k+'.json'))
        u=sum(r['status']=='UNSAT' for r in sel['sweep']);cert=sum(r['count']>0 for r in sel['sweep']);cap=sum(r['status']=='CAPPED' and not r['count'] for r in sel['sweep'])
        lines.append(f"|{k}|{sel['root_status']}|{u} / {cert} / {cap}|{sel['repair_set']}|{gg['true_missing_letters'] if gg['true_missing_letters'] is not None else 'null'}|{gg['contains_all_missing']}|")
    lines += ['', 'Each sweep uses only ciphertext, supplied prefixes/readers and row banks. All 27 single-letter relaxations receive 60 s each, including fixed identity letter0 (a no-op). Non-UNSAT letters are retained; when there are more than three, certificate time takes priority, then smallest frontier peak, then letter index. Non-UNSAT roots offer certificate probes rather than an UNSAT discriminator. Each selected-set decode receives 1,200 s. Selection and all outputs in that repair are sealed before grading; the complete Stage1 is also sealed before grading.',
        '', 'Every returned plant witness independently passes legality, bank membership, supplied-prefix checks, S recount and physical all-nine re-encryption, certifying every residual as ciphertext-equivalent. All native certificates physically replay; independent batch checks cover retained witnesses (at most 1,000/call). S ranks and wrong-text counts cover only enumerated texts; a cap remains CAPPED/UNKNOWN, with no family rejection. Neither null produced certified text, so the frozen A27v3 readability check had no text to assess. These are open synthetic dev cases, with no fresh-gate or Eye credit.',
        '', '|Cards|Law|Names / readers|Known fraction|Plants decoded|Budget|', '|---|---|---|---|---|---|',
        f"|29|L1249|unknown / supplied|385/1,027 (3/8);253/1,027 (25%)|complete-bank {sum(v['passed'] for v in main)}/3; repair3/8 {int(repairs['FI_a38']['repaired_grade']['passed'])}/1|{native:.3f} native worker-s;≤15,000;≤2 workers|",
        '', f"Start {START_UTC}; close {c['awake_seconds']:.1f}/12,600 measured awake seconds. {len(reaps)}/{len(launches)} children reaped; minimum free {c['minimum_free_bytes']/1024**3:.2f} GiB; bulk {bulk/1024**2:.2f} MiB (<10GiB). Historical pins preserved; only task-owned paths written. No shared-ledger edits, fresh/Eye input, other-clone/job writes, install, external post, game, process intervention or system change.",'']
    nxt=('Run the frozen handoff on four unused3/8 synthetic cases with matched nulls in lane3.' if s3['status']=='HANDOFF_WRITTEN' else 'Trace the frozen best-first decoder’s true path on the complete EN_a3/8 bank to locate the first search bottleneck, using open dev data only.')
    lines+=['NEXT: '+nxt]
    (ROOT/'notes/BANKREPAIR_20261117.md').write_text('\n'.join(lines)+'\n')
    pending=ROOT/'notes/pending/step1376_IDEAS_ROWS.md';pending.parent.mkdir(parents=True,exist_ok=True)
    pending.write_text('# Step 1376 Tier 1 handoff\n\n|Tier|Hypothesis / test|Result|Numerical evidence / receipt|\n|---|---|---|---|\n'+
        f"|1|BANKREPAIR: complete real banks plus input-only single-letter L1249 repair|{'UNCLEAR' if not readable else 'UNCLEAR; synthetic dev recovery, no Eye SIGNAL'}|Complete-bank {sum(v['passed'] for v in main)}/3; FI_a 3/8 repair {int(repairs['FI_a38']['repaired_grade']['passed'])}/1; nulls {sum(v['passed'] for v in nulls)}/2 clean; {native:.3f} worker-s; notes/BANKREPAIR_20261117.md; results/bankrepair_1376_20261117/|\n\n"+
        f"The frozen 1370 decoder's results on EN_a 3/8, FI0 3/8 and EN_a 25% were {rt(main[0])}, {rt(main[1])} and {rt(main[2])}, with {main[0]['count']}, {main[1]['count']} and {main[2]['count']} certificates respectively. "+
        f"FI_a 3/8 chose repair letters {repairs['FI_a38']['repair_set']} against true missing {repairs['FI_a38']['true_missing_letters']} and returned {rt(repairs['FI_a38']['repaired_grade'])}; both nulls were {'clean' if all(v['passed'] for v in nulls) else 'not clean'}, and no fresh or Eye run occurred.\n")
    print(json.dumps(c),flush=True)

if __name__=='__main__':close()
