"""PREFIXDFS1332: independent checks, compact receipts and lane-one ledger."""
from pd1332_run import *
import csv, re

def oracle():
    background();clock('stage0_brute_naming_replay_before',True)
    call(['clang++','-O3','-std=c++17',ROOT/'scripts/cr1327_tiny.cpp','-o',G/'oracle'],'compile_oracle',120)
    call([G/'oracle',G/'inputs/tiny.in',G/'inputs/tiny.warm',G/'outputs/brute_naming.json','unused'],'brute_naming_replay',300)
    dump('SEAL_brute_naming',dict(output=pin(G/'outputs/brute_naming.json'),utc=utc()))
    v=read(G/'outputs/brute_naming.json');s=read(R/'CORRECTNESS.json')
    assert v['status']=='PASS' and v['brute_naming_SAT_tuples']==s['tiny']['zero_tuples']==4
    dump('BRUTE_NAMING',dict(status='PASS',replay=v,source=pin(ROOT/'scripts/cr1327_tiny.cpp'),argument='The fresh oracle checks naming feasibility iff pair-conflict zero on every17161 tuple; the new DFS independently enumerates exactly that zero-conflict tuple set, including all four tuple IDs in CORRECTNESS.'))
    checkpoint('stage0_brute_naming_replay',tuples=v['move_tuples'],naming_trials=v['naming_trials'])

def audit():
    clock('audit_before');s=read(R/'STAGE0.json');assert s['power_stop']
    for old in read(R/'INPUT_PINS.json')+read(R/'PROTOCOL.json')['sources']:
        assert pin(ROOT/old['path'])==old
    for p in R.glob('SEAL_*.json'):
        v=read(p)['output'];assert pin(ROOT/v['path'])==v
    true=[]
    for la in ('en','fi'):
        p=read(ROOT/f'generated/cr1327/inputs/p43_{la}_75.json');ans=read(ROOT/f'generated/cr1327/answers/p43_{la}_75.json');v=read(G/f'outputs/true_{la}.json')
        assert v['moves']==ans['key']['T'];assert legal(ans['key'],43)
        iv=independent(p,dict(q=list(range(43)),T=v['moves']));assert iv['conflicts']==0 and iv['depth']==766
        assert certificate(p,ans['key'],ans['plaintext']) and physical(ans['plaintext'],ans['key'],43)==p['ciphertext']
        true.append(dict(language=la,independent_prefix_conflicts=iv['conflicts'],prefix_emissions=iv['depth'],full_physical_characters=sum(map(len,ans['plaintext']))))
    active=set();peak=0
    for e in map(json.loads,(R/'CHILDREN.jsonl').read_text().splitlines()):
        if e['event']=='launch':assert e['pid'] not in active;active.add(e['pid']);peak=max(peak,len(active))
        else:assert e['pid'] in active and e['returncode']==0;active.remove(e['pid'])
    assert not active and peak==1
    assert read(R/'BRUTE_NAMING.json')['status']=='PASS'
    dump('AUDIT',dict(status='PASS',true_keys=true,all_seals_and_sources_unchanged=True,all_children_reaped=True,peak_native_workers=peak,one_numerical_thread=True,random_wrong_row_checks_against1327=400,no_Eye_access=True,owner_gate_credit=0,readable_new_recovery=False,scope='True-key replays use supplied synthetic answers; no beam recovery or null run. Power estimates are true-spine diagnostics, not tree-size bounds.'))
    checkpoint('audit_complete',native_workers=peak)

def quantile(v,q):
    if not v:return None
    v=sorted(v);t=(len(v)-1)*q;i=int(t);return v[i]+(v[min(i+1,len(v)-1)]-v[i])*(t-i)
def tables():
    clock('tables_before');s=read(R/'STAGE0.json');rows=[]
    for row in s['rows']:
        raw=read(G/f'outputs/detection_{row["language"]}.json')
        for w in row['windows']:
            samples=[v for v in raw['samples'] if v['letter']==w['letter']];delays=[v['delay'] for v in samples if v['delay']>=0]
            rows.append(dict(language=row['language'],letter=w['letter'],first_use=w['first_use'],next_first_use=w['next_first_use'],window_emissions=w['next_first_use']-w['first_use'],samples=len(samples),detected=len(delays),censored=len(samples)-len(delays),delay_median=quantile(delays,.5),delay_p90=quantile(delays,.9),legal_rows=w['legal'],surviving_rows=w['survivors'],survival_fraction=w['survivors']/w['legal'],absent=w['first_use']==766))
    with (R/'DETECTION_DEPTH.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    estimates=[dict(language=row['language'],**v) for row in s['rows'] for v in row['estimates']]
    with (R/'TREE_ESTIMATES.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(estimates[0]));writer.writeheader();writer.writerows(estimates)
    controls=[]
    for spec in read(ROOT/'results/conflictrepair_1327_20261116/STAGE1_INPUTS.json')['rows']:
        oldpath=ROOT/f'results/conflictrepair_1327_20261116/CASE_{spec["tag"]}_directed.json';old=read(oldpath)
        controls.append(dict(language=spec['language'],k=spec['k'],letters=spec['corrupted_letters'],first_use_DFS='SKIPPED_POWER_RULE',random_order_DFS='SKIPPED_POWER_RULE',prior1327_directed=dict(correct=old['grade']['correct'],certified=old['grade']['success'],conflicts=old['search']['evaluation']['conflicts'],source=pin(oldpath))))
    dump('BASIN',dict(status='SKIPPED_POWER_RULE',rows=controls,attempted_DFS=0,certified_DFS=0,from_scratch='SKIPPED_POWER_RULE',fresh='SKIPPED_POWER_RULE',null='SKIPPED_POWER_RULE',blocker='Explicit Stage0 stop: both k8 effective multiplicative estimates exceed30000s; no external blocker.'))
    checkpoint('tables_complete',detection_rows=len(rows))

def fold_pending(ledger):
    folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        old=pin(p);text=p.read_text();marker='<!-- FOLDED1332 '+old['path']+' '+old['sha256']+' -->'
        already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(old['path'])+' '+old['sha256']+r' -->',ledger))
        def link(m):
            label,target=m[1],m[2]
            if not target.startswith('../'):return m[0]
            path,sep,anchor=target.partition('#');dest=(p.parent/path).resolve()
            if not dest.is_relative_to(ROOT):return m[0]
            return '['+label+']('+os.path.relpath(dest,ROOT/'notes')+(sep+anchor if sep else '')+')'
        text=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,text)
        if not already:ledger+='\n\n'+marker+'\n'+text.rstrip()+'\n'
        folded.append(dict(**old,already_folded=already,body=text));p.unlink()
    event('LEDGER_FOLD',dict(rows=folded));return ledger,folded

def finish():
    clock('closeout_before');audit();tables();s=read(R/'STAGE0.json');basin=read(R/'BASIN.json');elapsed=clock('report')
    nxt='Build exact propagation across two unresolved letter moves before branching, starting with the English eight-row first-use bottleneck and a tiny exhaustive oracle.'
    tracked='43 cards,L1249,A27,names unknown,readers supplied,766/1027 known: prefix DFS Stage0 correct; k8 power stop EN/FI; basin0/0,random-order0/0,from-scratch0/0,fresh0/0,null0/0; recovery frontier unchanged'
    delays=[];tree=[]
    for row in s['rows']:
        delays.append(f'|{row["language"].upper()}|{row["detected"]}/200|{row["median"]:.0f}|{row["p90"]:.1f}|{row["surviving_rows_used_median"]:,.0f}|{row["surviving_rows_used_min"]:,}–{row["surviving_rows_used_max"]:,}|')
    for k in (3,8,14,26):
        pair=[next(v for v in row['estimates'] if v['k']==k) for row in s['rows']]
        tree.append('|'+str(k)+'|'+'|'.join(f'{v["effective_nodes"]:.3g}; {v["effective_seconds"]:.3g}s' for v in pair)+'|')
    basinlines=[f'|{r["language"].upper()}/{r["k"]}|not run|not run|{r["prior1327_directed"]["correct"]}; no|' for r in basin['rows']]
    counts=[]
    for j in range(1,27):
        vals=[]
        for row in s['rows']:
            v=next(x for x in row['windows'] if x['letter']==j);vals.append(f'{v["survivors"]:,}'+('*' if v['first_use']==766 else ''))
        counts.append(f'{j}: '+('/'.join(vals)))
    clocks=[json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines()];minfree=min(v['free_bytes'] for v in clocks)/1024**3
    note=f'''# PREFIXDFS — step1332, lane1

**First-use prefix pruning is too late for the requested eight-row search budget. Stage0 passes correctness and triggers the explicit power stop in both languages; no new readable decode appeared.** This is synthetic development, with no Eye read/hash/fit and no recovery-gate credit.

The seven-card DFS enumerates exactly **4 feasible tuples out of17,161**, matching exhaustive checking. A fresh replay independently checks86,483,957 brute card-naming trials and4,495,134 dependency checks. Starting with the true moves first, DFS returns both43-card true keys in26 row trials each, passing all766 supplied emissions; independent physical replay checks2,054 full-text characters. This is a supplied-key check, not unknown-move recovery.

Frozen order: increasing clock, then body0–8, with a global one-to-one origin/glyph map. Emit and check before branching on the first application of a new letter's move. Each catalogue contains every legal L1249 identity,3-cycle or double swap; row0 stays identity. For each language,200 seeded wrong rows replace one true prefix-used row while all others remain true. Delay counts processed emissions after that letter's first use. Quantiles below are conditional on detection:7 Finnish replacements of late letter2 survive every supplied emission and are censored; EN has0 censored. Prefix feasibility does not certify their unsupplied text.

|Language|Detected|Detected delay median|Detected delay90th percentile|Median surviving rows/used letter|Surviving range|
|---|---:|---:|---:|---:|---:|
{chr(10).join(delays)}

Surviving legal rows through the next new letter's emission, **EN/FI by letter ID** (*absent from supplied prefixes): {('; '.join(counts))}. EN has24 used variable letters, FI19. Legal catalogues have13,776 or371,666 rows. [Per-letter delays, sample counts, windows and denominators](../results/prefixdfs_1332_20261116/DETECTION_DEPTH.csv).

|Unknown rows|EN estimated row trials; seconds|FI estimated row trials; seconds|
|---|---:|---:|
{chr(10).join(tree)}

These are **heuristic multiplicative true-spine estimates**, not measured search times or lower bounds: multiply earlier window survivor counts and charge each later full catalogue sweep at its measured cost. Undamaged rows are fixed; absent rows are collapsed to one prefix-feasible completion. Fanouts under wrong ancestors can differ, and time to first readable solution is not established. Even dividing the k8 estimates by100 gives8.27e21s EN /1.37e29s FI, well beyond30,000s. Thus the requested Stage0 rule stops the experiment. The causal issue is visible directly: EN k8 retains371,666 /13,616 /12,075 choices at its first three boundaries, before later emissions can reject them.

|Language/damaged rows|First-use DFS|Random-order DFS control|1327 directed correct; certified|
|---|---|---|---|
{chr(10).join(basinlines)}

Both DFS arms are **SKIPPED_POWER_RULE**, not observed failures. [1327 directed controls](CONFLICTREPAIR_20261116.md) are cited without rerunning. From-scratch development0/0, fresh0/0 and shuffled-text null0/0; no null readability claim or family exclusion follows.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-16/1332|Exact first-use names-free prefix DFS|{tracked}|Stage0 stop;300s basin/1200s later calls unlaunched|

Start **2026-11-16T17:31:35Z**; report{elapsed:.1f}s conservatively charged awake against10,800s. Initial disk35.36GiB; minimum recorded{minfree:.2f}GiB; no launch below6GiB. One single-thread native worker at a time, all timed/reaped. No venv edits/installs; writes remain repository-local, bulk/temp/cache under generated/pd1332. Historical pins, AGENTS and owner98%+equivalence gate unchanged. [Protocol, receipts and regeneration](../results/prefixdfs_1332_20261116/BULK_MANIFEST.json).

NEXT: {nxt}
'''
    (ROOT/'notes/PREFIXDFS_20261116.md').write_text(note)
    ledger,folded=fold_pending((ROOT/'notes/IDEAS.md').read_text())
    block=f'''\n\n<!-- BEGIN_PREFIXDFS_1332 -->
### PREFIXDFS — step1332

|Tier|Hypothesis / expected observation|Test|Result / numerical line|
|---|---|---|---|
|1|First-use DFS enumerates exactly the names-free feasible move tuples.|Seven-card exhaustive move/naming oracle;43-card EN/FI true-first starts.|PASS:4/17161 tuples,86483957 fresh naming trials;both true keys return in26 row trials,766 emissions each. [Report](PREFIXDFS_20261116.md).|
|1|Conflicts appear soon enough to prune before another unknown letter branches.|200 wrong legal rows/language;exhaustive per-letter windows;1327 k3/8/14 and all26 estimates.|NOTHING for frozen power rule:detected delay median/p90 EN37/108.9,FI35/79.6;0EN/7FI censored;median surviving rows13776/223000;k8 effective heuristic8.27e23/1.37e31s. Both exceed30000s;stop.|
|1|First-use order beats random order and prior directed repair at k≥8.|Conditional300s basin and1200s from-scratch/fresh ladder.|SKIPPED_POWER_RULE:DFS0/0,random-order0/0;prior directed0/6 cited only;from-scratch/fresh/null0/0. No readable new recovery,Eye access,owner-gate credit or family exclusion.|

Tracked row:2026-11-16|1332|exact first-use prefix DFS|{tracked}|Stage0 stop,10800s task cap.

NEXT: {nxt}
<!-- END_PREFIXDFS_1332 -->
'''
    if '<!-- BEGIN_PREFIXDFS_1332 -->' in ledger:
        ledger=re.sub(r'\n*<!-- BEGIN_PREFIXDFS_1332 -->.*?<!-- END_PREFIXDFS_1332 -->\n*',lambda m:block,ledger,flags=re.S)
    else:ledger+=block
    daily='''<!-- BEGIN_DAILY_STEP1332 -->
## Daily summary — November 16, 2026, step1332

We built an exact search that chooses each practice-puzzle letter move when that letter first appears.
It found all four answers in the small exhaustive check and preserved both supplied full-size true keys.
Wrong moves usually remained undetected until many later letters had appeared, leaving thousands of early choices open.
The estimated eight-move searches exceeded the declared limit in both languages, so the larger searches stopped under the rule.
No new readable answer appeared, the real puzzle stayed untouched, and the next task is to constrain two unresolved moves together before choosing them.
<!-- END_DAILY_STEP1332 -->

'''
    ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1332 -->.*?<!-- END_DAILY_STEP1332 -->\n*','',ledger,flags=re.S)
    (ROOT/'notes/IDEAS.md').write_text(daily+ledger)
    text=(ROOT/'README.md').read_text();pos=text.index('[Ledger]')
    text='# Noita Eye Messages\n\n**No readable Eye text appeared.** [PREFIXDFS](notes/PREFIXDFS_20261116.md) passes its exact small-puzzle and supplied-key checks, but early letter moves retain thousands of choices before a conflict can be detected. Both eight-row work estimates trigger the power stop; basin and fresh searches were not run. The recovery frontier is unchanged.\n\n'+text[pos:]
    marker='\n\n[HEAVYMOVE]';pos=text.index(marker)
    row='\n|2026-11-16/1332|Exact first-use prefix DFS,p43,names unknown|75%:Stage0 correct;k8 EN/FI power stop;basin/fresh0/0;frontier unchanged|300s basin unlaunched|'
    if '|2026-11-16/1332|' not in text:text=text[:pos]+row+text[pos:]
    # Pending handoffs retain their exact detail in IDEAS; include concise report links here.
    for item in folded:
        for label,path in re.findall(r'\[([^\]]+)\]\(([^)]+\.md)\)',item['body']):
            dest=(ROOT/'notes'/path).resolve()
            if dest.is_file() and dest.is_relative_to(ROOT/'notes') and dest.name!='IDEAS.md':
                link='['+label+']('+os.path.relpath(dest,ROOT)+')'
                if os.path.relpath(dest,ROOT) not in text:text=text.replace('\nNEXT:', '\nConcurrent lane report: '+link+'.\n\nNEXT:')
    text=re.sub(r'NEXT:.*',lambda m:'NEXT: '+nxt,text);(ROOT/'README.md').write_text(text)
    data=read(ROOT/'data/research-map.json');data['updated']='2026-11-16'
    for node in data['nodes']:
        if node['id'] not in {'deck-shuffles','tc-k0-unpowered-1234'}:continue
        observed='Step1332 PREFIXDFS: exact first-use DFS enumerates4/17161 tiny feasible tuples;43-card75% detected wrong-row delay median/p90 EN37/108.9,FI35/79.6 emissions;0EN/7FI censored;median surviving rows13776/223000;heuristic k8 times8.27e23/1.37e31s trigger power stop;basin/random-order/from-scratch/fresh/null0/0.'
        if 'Step1332 PREFIXDFS:' not in node['observed']:node['observed']+=' '+observed
        else:node['observed']=re.sub(r'Step1332 PREFIXDFS:.*?basin/random-order/from-scratch/fresh/null0/0\.',lambda m:observed,node['observed'])
        if 'Step1332 estimates' not in node['limits']:node['limits']+=' Step1332 estimates multiply true-spine window fanouts and are not tree-size bounds or measured basin failures. Synthetic-only;no owner-gate or83-card advancement.'
        node['next']=nxt
        if not any(e['path']=='notes/PREFIXDFS_20261116.md' for e in node['evidence']):node['evidence'].append(dict(label='PREFIXDFS1332 first-use pruning pilot',path='notes/PREFIXDFS_20261116.md'))
        for item in folded:
            for label,path in re.findall(r'\[([^\]]+)\]\(([^)]+\.md)\)',item['body']):
                dest=(ROOT/'notes'/path).resolve()
                if dest.is_file() and dest.is_relative_to(ROOT/'notes') and dest.name!='IDEAS.md':
                    rp=os.path.relpath(dest,ROOT)
                    if not any(e['path']==rp for e in node['evidence']):node['evidence'].append(dict(label=label,path=rp))
    (ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    dump('SUMMARY',dict(answer='Exact prefix DFS passes correctness but fails the declared k8 power test in both languages.',tracked_number=tracked,stage1='SKIPPED_POWER_RULE',stage2='SKIPPED_POWER_RULE',readable_new_recovery=False,no_Eye_access=True,owner_gate_credit=0,next=nxt,charged_awake_seconds=elapsed,folded_pending=[{k:v for k,v in x.items() if k!='body'} for x in folded]))
    bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and 'cache' not in p.relative_to(G).parts]
    dump('BULK_MANIFEST',dict(files=bulk,scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('pd1332_*'))],dependencies='ExistingPython3.12/stdlib;clang++ -O3 -std=c++17;NumPy import precheck2.5.4,no installs,no venv edits. One numerical thread and one native child.',commands=['/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/pd1332_run.py setup','/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/pd1332_run.py pilot','/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/pd1332_finish.py oracle','/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/pd1332_finish.py finish'],restoration='Exact inherited input hashes in INPUT_PINS;setup creates own native packets. Set a new START and empty owned storage for a new timed replay. Catalogue counts/detection samples deterministic;timing estimates depend on machine load. Protocol and source pins preserved. No plaintext bulk committed.'))
    checkpoint('closeout_files_complete')

if __name__=='__main__':
    {'oracle':oracle,'audit':audit,'finish':finish}[sys.argv[1]]()
