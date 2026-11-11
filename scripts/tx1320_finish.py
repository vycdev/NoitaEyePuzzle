"""Compact receipts, independent replay, and lane-one ledger upkeep."""
from tx1320_run import *

def physical(p,key,text):
    hits=0;total=0
    for b,row in enumerate(text):
        cards=dict(enumerate(key['q']))
        for t,x in enumerate(row):
            hits+=cards[p['readers'][x]]==p['ciphertext'][b][t];total+=1
            cards={r:cards[(key['T'][x][r]+1)%p['n']]for r in range(p['n'])}
    return hits,total

def replay():
    clock('replay_before');rows=[]
    oldr=ROOT/'results/tcchron2_1309_20261111'
    assert pin(OG/'search')==read(oldr/'FINAL_ROUNDTRIP.json')['binary']
    assert pin(OG/'search.cpp')==read(oldr/'WORK.json')['native']
    oldrows={r['tag']:r for r in read(ROOT/'results/jointround_1316_20261111/STAGE0.json')['rows']}
    for r in read(R/'STAGE0.json')['rows']:
        assert r['correct']==oldrows[r['tag']]['correct']
        wp=r['tag']+'.'+r['selected']+'.warm'
        assert (OG/'outputs'/wp).read_bytes()==(JG/'outputs'/wp).read_bytes()
    for pp in read(R/'RESTORE.json')['pins']:assert pin(ROOT/pp['path'])==pp
    for pp in read(R/'STAGE2_INPUTS.json')['pins']:assert pin(ROOT/pp['path'])==pp
    assert pin(R/'FREEZE.json')==read(R/'STAGE2_INPUTS.json')['freeze']
    assert pin(ROOT/'scripts/tx1320_soft.py')==read(R/'FREEZE.json')['source']
    assert pin(ROOT/'scripts/tx1320_run.py')==read(R/'FREEZE.json')['runner']
    for ss in [R/'STAGE2_SEAL.json',*R.glob('SEAL_*.json')]:
        for pp in read(ss)['outputs']:assert pin(ROOT/pp['path'])==pp
    assert pin(G/'search')['sha256']==pin(OG/'search')['sha256']
    todo=[]
    for r in read(R/'BASIN_STARTS.json')['rows']:
        p=read(G/'inputs'/(r['tag']+'.json'))
        for suffix in ('.initial','.native'):todo.append((r['tag']+suffix,p,parse(G/'outputs'/(r['tag']+suffix))))
    for tag in tags():todo.append((tag,read(OG/'inputs'/(tag+'.json')),read(G/'outputs'/(tag+'.warm.json'))))
    for r in read(R/'STAGE3.json').get('rows',[]):todo.append((r['tag'],read(G/'inputs'/(r['tag']+'.json')),parse(G/'outputs'/(r['tag']+'.native'))))
    for tag,p,o in todo:
        a=read(G/f'answers/p29_{p["language"]}.json');hits,total=physical(p,o['key'],o['plaintext'])
        assert legal(o['key'],29) and violations(o['plaintext'],p['ties'])==0 and hits==o['reader_hits']
        assert certificate(p,o['key'],o['plaintext'])==(hits==total)
        rows.append(dict(tag=tag,physical_hits=hits,total=total,**metrics(p,o,a)))
    active_pids=set();peak=0;events=[json.loads(s)for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    for e in events:
        if e['event']=='launch':assert e['pid']not in active_pids;active_pids.add(e['pid']);peak=max(peak,len(active_pids))
        else:assert e['pid']in active_pids and e['reaped']and e['returncode']==0;active_pids.remove(e['pid'])
    assert not active_pids and peak<=2
    dump('REPLAY',dict(status='PASS',rows=rows,physical_characters=sum(r['total']for r in rows),all_children_reaped=True,peak_children=peak,zero_tie_violations=True,unchanged_inputs=True))
    clock('replay_checkpoint')

def mixture_diagnostics():
    rows=[]
    for tag in tags():
        d=read(G/'outputs'/(tag+'.smoother.json'))
        counts=d['mixtures']['allowed_by_letter']
        assert counts==[68356 if j in (0,14)else 756 for j in range(27)]
        rows.append(dict(tag=tag,seconds=d['seconds'],mixtures=d['mixtures'],selected_iterations={k:v['selected_iteration']for k,v in d['diagnostics'].items()}))
    projections=sum(r['mixtures']['projections']for r in rows)
    candidate_weights=projections//26*(25*756+68356)
    dump('MIXTURE_DIAGNOSTICS',dict(rows=rows,projections=projections,legal_candidate_weights=candidate_weights,max_stochastic_error=max(r['mixtures']['max_stochastic_error']for r in rows)))

def fold_pending(text):
    folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        pp=pin(p);body=p.read_text();marker='<!-- FOLDED1320 '+pp['path']+' '+pp['sha256']+' -->'
        def rebase(m):
            target=m[2]
            if not target.startswith('../'):return m[0]
            dest=(p.parent/target.split('#',1)[0]).resolve()
            if (ROOT/'notes'/target.split('#',1)[0]).resolve().exists()or not dest.is_relative_to(ROOT):return m[0]
            return m[1]+os.path.relpath(dest,ROOT/'notes')+('#'+target.split('#',1)[1]if '#'in target else '')+m[3]
        body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase,body)
        already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(pp['path'])+' '+pp['sha256']+r' -->',text))
        if not already:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        pp['already_folded']=already;folded.append(pp);p.unlink()
    event('LEDGER_FOLD',dict(rows=folded));return text

def finish():
    clock('closeout_before');replay();mixture_diagnostics();s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');s3=read(R/'STAGE3.json')
    passes=sum(r['pass_rule']for r in s1['rows']);warm_passes=sum(r['pass_rule']for r in s2['rows']);pilotp=s3.get('passes',0);pilotn=s3.get('calls',0)
    failed=s2['status']!='PASS'
    answer=('Legal mixtures fail the 25% warm-start rule; lane 1 closes this line after 1309, 1316 and 1320.'if failed else 'Legal mixtures meet the warm-start rule; the fixed-work pilot outcome is recorded below.')
    nxt=('Develop an exact multi-card transition likelihood on tiny synthetic decks to measure which joint state information the projected smoother loses.'if failed else 'Validate the best legal-mixture rung on a newly frozen balanced synthetic cohort with matched nulls.')
    tracked='29 cards, narrow L1249, names unknown:75% EN/FI passes;50% FI only (fresh2/4);25% and below fail;83-card number unchanged'
    if pilotp:tracked=f'29 cards, narrow L1249, names unknown: historical75% EN/FI and50% FI (fresh2/4); reused legal-mixture pilot{pilotp}/{pilotn} passes; no fresh rung;83-card number unchanged'
    readable=f'Readable synthetic text appeared in {passes}/4 oracle basin tests, {warm_passes}/12 legal-mixture warm tests and {pilotp}/{pilotn} pilot calls.'
    starts={r['tag']:r for r in s1['starts']['rows']}
    btable='\n'.join('|'+r['language'].upper()+' '+r['tag'].split('_')[-1]+'|'+str(starts[r['tag']]['correct'])+'→'+str(r['correct'])+'|'+str(starts[r['tag']]['names'])+'→'+str(r['names'])+'|'+str(starts[r['tag']]['moves'])+'→'+str(r['moves'])+'|'+('yes'if r['pass_rule']else 'no')+'|'for r in s1['rows'])
    atable='\n'.join('|'+r['language'].upper()+' '+r['arm']+'|'+str(r['joint_median'])+'|'+str(r['counts'])+'|'+str(r['names'])+'|'+str(r['moves'])+'|'for r in s2['aggregate'])
    config=read(R/'FREEZE.json')['config'];main=s2['pooled']['main'];none=s2['pooled']['NONE'];shuf=s2['pooled']['SHUFFLED'];elapsed=clock('report_clock')
    mainrows=[r for r in s2['rows']if r['arm']!='SHUFFLED']
    missing=[]
    if statistics.median(r['names']for r in mainrows)<29:missing.append('names')
    if statistics.median(r['moves']for r in mainrows)<27:missing.append('exact move rows')
    anatomy=f'Warm names range {min(r["names"]for r in mainrows)}–{max(r["names"]for r in mainrows)}/29; exact moves {min(r["moves"]for r in mainrows)}–{max(r["moves"]for r in mainrows)}/27. The pooled median still misses '+(' and '.join(missing)if missing else 'neither component')+'. Whole-row counts include unused-key ambiguity; exact replay certifies a readable text.'
    note=f'''# LEGALMIX — step1320, lane1

**{answer}** {readable} No Eye input read, hash or fit; reused synthetic development only, no fresh cohort or owner-gate credit.

Stage 0 **PASS**: EN/FI known keys each 1027/1027 with exact nine-body re-encryption; one saved rounding bitwise equal; all eight selected warm counts exact. Saved EN NONE names 17/16, moves 2/2; TRUE names 17/16, moves 2/2. FI NONE and TRUE both names 18/18, moves 5/5. Counts are names/29 and whole exact move rows/27, including the fixed identity.

|25% NONE corruption|Start→final characters/1027|Names/29|Moves/27|Pass|
|---|---|---|---|---|
{btable}

Saved medians define corruption: EN 16.5 names rounded down to 16 and two moves; FI 18 names and five moves. Four unchanged annealer calls use seed 1309001 and 8,392,960 proposals each. These oracle directions do not establish a general character basin. English needs accurate moves in the tested directions; Finnish failed both directions. Frozen component thresholds are EN ≥16 names/27 moves and FI 29 names/27 moves.

The smoother enumerates all 78,562 identity/3-cycle/two-disjoint-swap candidates. The reader rule leaves 756 legal moves for 25 variable letters and 68,356 for one; letter zero is fixed. Weights are proportional to exp(Σ_r log(C[j,r,move(r)]+prior[r,move(r)])/temperature). Pull tables are their exact weighted means, damped .45/.55 with the preceding legal mixture. Names, classes, supplied letters, language scores, chronology and exhaustive rounding stay inherited. This constrains marginals, not the full deck trajectory.

Frozen before 25% grading: temperature {config['temperature']}, {config['iterations']} updates per table, independent refinements resumed from saved 1309 prefix/chronological tables. Four temperatures calibrated on 75% EN only; choose the broadest mixture preserving 1027 characters. Whole-text one-hot controls return 2/2 true keys. Per-table selection minimizes inherited surrogate loss; rounded keys compete by certification then unchanged evaluator score. All 12 outputs were sealed before grades, with no 25% retuning.

|25% cell|1316 median|LEGALMIX characters,2 seeds|Names/29|Moves/27|
|---|---:|---|---|---|
{atable}

{anatomy}

NONE/TRUE pooled median 375.5→{main['legalmix']:g} ({main['gain_joint']:+g}); required 435.5: {'PASS'if s2['gain_rule']else 'FAIL'}. Component basin hits {s2['component_basin_hits']}/8: {'PASS'if s2['component_rule']else 'FAIL'}. SHUFFLED versus NONE pooled gain over 1316: {shuf['gain_joint']:+g} versus {none['gain_joint']:+g}; pooled control {'PASS'if s2['shuffled_control_rule']else 'FAIL'}, both per-language checks pass. Gains versus 1309 are also retained. Stage 3: {s3['status']}, {pilotp}/{pilotn}; the warm-start rule forbids the pilot. Unrun calls are not failures; this does not exclude the puzzle family.

All 50,544 mixture projections finished, covering 169,625,664 legal candidate weights; stochastic error ≤1.43×10⁻¹⁴. Every selected warm key uses a prefix table from iteration 0 or 1; later refinement did not improve the selected start.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-11/1320|Exact legal-mixture smoother→unchanged1309 annealer;L1249,p29|{tracked}|8,392,960 proposals/full call;{config['iterations']} updates/table;12600s total|

Start 2026-11-11T13:49:59Z; report {elapsed:.1f}s charged awake; initial 121.3 GiB free, launches ≥6 GiB. Bulk/temp/cache only generated/tx1320; all children timed/reaped, peak {read(R/'REPLAY.json')['peak_children']}. Independent physical replay: {read(R/'REPLAY.json')['physical_characters']:,} characters. Historical pins, AGENTS and owner gate unchanged; no other-lane experiment inputs, game/accounts, external post, installation, other-process intervention or settings changes. Pending ledger rows folded by hash. [Receipts and regeneration](../results/legalmix_1320_20261111/BULK_MANIFEST.json).

NEXT: {nxt}
'''
    (ROOT/'notes/LEGALMIX_20261111.md').write_text(note)
    ledger=fold_pending((ROOT/'notes/IDEAS.md').read_text());marker='<!-- BEGIN_LEGALMIX_1320 -->'
    body=f'''{marker}
### LEGALMIX — step1320

|Tier|Hypothesis / expected observation|Test|Result / scope|
|---|---|---|---|
|1|Warm starts miss the legal key basin because moves and names have different repair tolerances.|Reproduce eight old keys; four fixed-work oracle name/move corruption calls.|UNCLEAR for general recovery: {passes}/4 certified; saved EN 16–17 names/2 moves, FI 18 names/5 moves. English needs accurate moves in the tested directions; Finnish fails both directions. [Report](LEGALMIX_20261111.md).|
|1|Mixtures over every exact legal move improve 25% warm keys by ≥60 characters or put 2/8 inside the required component basin.|78,562 candidates before reader filter; 75% calibration; eight NONE/TRUE outputs plus four SHUFFLED controls.|{'NOTHING for this lane 1 warm-start line; closed after 1309/1316/1320'if failed else 'UNCLEAR; warm criterion passes'}. Median 375.5→{main['legalmix']}, basin {s2['component_basin_hits']}/8; shuffled rule {s2['shuffled_control_rule']}. No Eye, fresh-cohort or gate credit.|
|1|Legal-mixture correctness preserves known keys and the easier warm control.|One-hot 2/2 true keys; 75% EN no loss; independent full physical replay; unchanged annealer pilot conditional on Stage 2.|UNCLEAR for recovery; correctness PASS; pilot {pilotp}/{pilotn}, {s3['status']}. Bounded failures do not exclude L1249.|

Numerical line: legal-mixture medians {'; '.join(r['language'].upper()+' '+r['arm']+' '+str(r['median'])for r in s2['aggregate'])}; warm passes{warm_passes}/12; pilot{pilotp}/{pilotn}.

Tracked row: 2026-11-11|1320|legal-mixture→unchanged1309|{tracked}|8392960 proposals/call,{config['iterations']}updates/table,12600s total.

NEXT: {nxt}
<!-- END_LEGALMIX_1320 -->
'''
    if marker not in ledger:ledger+='\n\n'+body
    else:ledger=re.sub(re.escape(marker)+r'.*?<!-- END_LEGALMIX_1320 -->\n?',lambda _:body,ledger,flags=re.S)
    summary=f'''<!-- BEGIN_DAILY_STEP1320 -->
## Daily summary — November 11, 2026, step1320

We reproduced all eight saved starts for practice messages with a quarter of their letters supplied.
Their guesses had only two to five completely correct card moves, despite several hundred correct letters.
The separate name and move damage tests recovered {passes} of four practice texts within the same search budget.
The new way of guessing card moves {'missed'if failed else 'met'} the required improvement, and the longer search {'ran'if pilotn else 'was skipped because the rule failed'}.
The real puzzle stayed untouched, the tracked recovery result {'did not advance'if not pilotp else 'remains conditional on reused practice messages'}, and {'this lane closes this warm-start line'if failed else 'fresh validation remains necessary'}.
<!-- END_DAILY_STEP1320 -->

'''
    if '<!-- BEGIN_DAILY_STEP1320 -->'not in ledger:ledger=summary+ledger
    else:ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1320 -->.*?<!-- END_DAILY_STEP1320 -->\n*',lambda _:summary,ledger,flags=re.S)
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    dump('SUMMARY',dict(answer=answer,readable=readable,basin_passes=passes,warm_passes=warm_passes,pilot=s3,tracked_number=tracked,next=nxt,stage2=s2['pooled'],line_closed=failed,owner_gate_credit=0,charged_awake_seconds=elapsed))
    data=read(ROOT/'data/research-map.json')
    for node in data['nodes']:
        if node['id']not in {'deck-shuffles','tc-k0-unpowered-1234'}:continue
        if 'Step1320 LEGALMIX:'not in node['observed']:
            node['observed']+=f' Step1320 LEGALMIX: saved keys EN16–17/29 names,2/27 moves;FI18/29 names,5/27 moves. Key-space oracle basin{passes}/4 certified. Exact legal-mixture pooled warm median375.5→{main["legalmix"]}, basin{s2["component_basin_hits"]}/8; {s2["status"]}, pilot{pilotp}/{pilotn}.'
            node['limits']+=' Step1320 is reused synthetic development, not a fresh cohort, general basin or family exclusion; no Eye fit or owner-gate credit. Lane1 closes the25% warm-start line after1309,1316,1320 if its frozen rule fails.'
        node['next']=nxt
        if not any(e['path']=='notes/LEGALMIX_20261111.md'for e in node['evidence']):node['evidence'].append(dict(label='LEGALMIX1320 exact move mixtures and key-space basin',path='notes/LEGALMIX_20261111.md'))
    (ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    dump('BULK_MANIFEST',dict(utc=utc(),commands=[PY+' -B scripts/tx1320_run.py '+s for s in ('stage0','stage1_prepare','stage1','calibration','onehot','stage2','pilot')]+[PY+' -B scripts/tx1320_finish.py finish'],dependencies=dict(python=sys.version,numpy=np.__version__,native='Unmodified1309 binary; NumPy/SciPy already installed, single thread; no new installations.'),seeds=[1309001,1309002,1320000,1320001,1320002,1320011,1320012],files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()],scripts=[pin(ROOT/'scripts'/n)for n in ('tx1320_run.py','tx1320_soft.py','tx1320_finish.py')]))
    clock('closeout_checkpoint');print(json.dumps(read(R/'SUMMARY.json')),flush=True)

if __name__=='__main__':
    if sys.argv[1]=='finish':finish()
    elif sys.argv[1]=='fold':
        p=ROOT/'notes/IDEAS.md';p.write_text(fold_pending(p.read_text()))
