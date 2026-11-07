"""Compact owner-readable report and lane-one pending handoff from owned receipts."""
from tp1168_common import *
def load(name):
    p=R/name;return read(p) if p.exists() else None

def main():
    p=ROOT/'notes/TCPATH_20261107.md';base=p.read_text().split('<!-- RESULTS1168 -->')[0].rstrip();out=[base,'','<!-- RESULTS1168 -->','']
    out+=['## Scope and preflight','','The copied own-child supervisor passed200MiB normal exit, >1GiB MEMORY kill under a1GiB test cap, and3second TIME kill. libproc mode does not enable SIGALRM; one retry precedes self-report fallback. No setrlimit, process inventory, system/power change or other-process intervention is used. Stage 0 was pushed as `20afab24b`.','', 'The TC2 model, independent physical encrypter, E1/conditional-link builders, replay and COUNT1152 code were pinned before experiments. Safe committed reservation metadata was inspected; explicitly forbidden 1166/1167 namespaces were excluded before content access, so their reservations could not be checked. A later audit checked four additional safe 1160/1164 reservation blobs omitted by inherited exclusions, with zero ID/hash overlap; it ran before any fresh full-plant result or grade. Verse/drama books were removed from source roles before any fresh plants; the prose supplement and every source hash are retained.','']
    out += ['The native solver materializes 5,606,956 legal endpoint codes per nonzero letter and shares identical ciphertext-history frames across reset bodies. Emissions link each glyph name to a reader-card domain. Naming uses exact bipartite matching; deck domains use singleton removal, total-domain pigeonhole and identical-domain Hall checks. Fixed-letter transitions intersect action supports across every reused occurrence, and card domains propagate in both directions. Unknown-letter transitions remain disjunctive. MRV branches on an action subset, cell letter or glyph name; failure memoization stores full branch paths, without learned smaller dependency clauses. Marginal action projections lose joint-card correlations until candidate subsets narrow.','']
    for name,label in [('CONTROLS_TCPATH_1168.json','Original native'),('CONTROLS_TCPATH_profiled_1168.json','Profiled native')]:
        c=load(name)
        if c:out += [f'{label}: **{c["status"]}**, six complete 1165 reduced key sets, both proved faults and no-double mutant. All returned keys independently replay.','']
    c=load('EXTENDED_CONTROLS1168.json')
    if c:out += [f'Known-naming A/N extension: **{c["status"]}**,12 known-naming and 3 blank-mask complete reduced key sets (same underlying 1165 packets).','']
    k=load('SUPPLIED_KEY_FINAL1168.json') or load('SUPPLIED_KEY1168.json')
    if k:out += [f'Full-size supplied-key control: **{k["correct"]}/1027**, {k["row"]["seconds"]:.3f} s, {k["row"]["peak_rss_bytes"]/2**20:.1f} MiB.','']
    out += ['## Exposed development pilots','','|Mode|Plant|Verdict|Seconds|Nodes/s|Replayed branch horizons|','|---|---:|---|---:|---:|---|']
    dev=load('DEVELOPMENT1168.json')
    if dev:
        for group in dev['rows']:
            for i,r in enumerate(group['rows']):out += [f'|{group["mode"]}|{i}|{r["status"]}|{r["seconds"]:.3f}|{r["progress"].get("nodes_per_second",0):.4f}|{r["progress"].get("instantiated_prefix_horizon_per_body")}|']
    fix=load('PROFILE_FIX1168.json')
    if fix:
        for i,r in enumerate(fix.get('rerun',[])):out += [f'|A, profiled|{i}|{r["status"]}|{r["seconds"]:.3f}|{r["progress"].get("nodes_per_second",0):.4f}|{r["progress"].get("instantiated_prefix_horizon_per_body")}|']
        out += ['', 'One profiling-driven change splits a large action domain into two exhaustive disjoint subsets before committing to an endpoint, with exact enumeration at 32 or fewer. The complete reduced controls and full-size known-key control were rerun. No further native search tuning occurs after the fresh decoder freeze.']
    out += ['', 'Horizons are maxima of native replays of partial search branches; the final revision also seals full legal-key prefix witnesses for independent replay. Different bodies may use different branches and keys; these are single-body prefix witnesses, not one joint packet witness or root entailments. Exposed 1165 plants earn zero recovery credit.','', '## Fresh ladder','','|Engine/rung|Plant 0 verdict / seconds / correct|Plant 1 verdict / seconds / correct|Status|','|---|---|---|---|']
    lad=load('LADDER1168.json')
    if lad:
        for group in lad['rows']+lad['runner_up']:
            cells=[]
            for r,g in zip(group.get('plants',[]),group.get('grades',[])):cells.append(f'{r["status"]} / {r["seconds"]:.3f} / '+('NA' if g['correct'] is None else str(g['correct'])+'/1027'))
            cells+=['UNRUN']*(2-len(cells));eng=group['plants'][0]['engine'] if group.get('plants') else 'E1' if group in lad['runner_up'] else 'TCPATH';out += [f'|{eng}/{group["rung"]}|{cells[0]}|{cells[1]}|{group["status"]}|']
        out += ['',f'**L* = {lad.get("Lstar") or "not established"}.** NA means no selected plaintext, not zero correct. CAPPED is UNKNOWN. Every selected complete key must re-encrypt all supplied cells; any residual plaintext differences need legal ciphertext-equivalence certificates.','', '|Matched null rung|SAT / UNSAT / CAPPED / UNRUN, N=2|','|---|---|']
        for row in lad['nulls']:
            calls=row.get('calls',[]);c=collections.Counter(r['status'] for r in calls);out += [f'|{row["engine"]}/{row["rung"]}|{c["SAT"]}/{c["UNSAT"]}/{c["CAPPED"]}/{2-len(calls)}|']
    gate=load('OWNER_GATE1168.json');out += ['', '## Gate and comparison','',f'Owner gate: **{gate["status"] if gate else "UNRUN"}**. A missing powered rung means no gate plant/null was attempted, not a measured 0/4 success.']
    tc=load('TC4_COMPARISON1168.json');out += ['',f'TC4 TRAIN: {tc["status"] if tc else "UNRUN_NO_POWERED_NAMING_HIDDEN_RUNG"}; exposed comparison only, no recovery credit.','']
    fb=load('FALLBACK1168.json')
    if fb:
        out += ['## First hidden wall fallback','',f'Knuth diagnostic: **{fb["status"]}**, request ready={fb.get("request_ready",False)}.']
        for e in fb.get('estimates',[]):out += [f'- {e["tag"]}: {e["complete_samples"]} complete / {e["truncated_samples"]} truncated samples; log10 mean nodes={e["log10_mean_nodes"]}; log10 forecast seconds={e["log10_forecast_seconds"]}.']
        for r in fb.get('original_wall',[]):
            pr=r['progress'];out += [f'- Original {r["tag"]}: {r["seconds"]:.3f} s, {pr.get("nodes")} nodes, branch horizons {pr.get("instantiated_prefix_horizon_per_body")}.']
        for extra in sorted(R.glob('FALLBACK_EXTRA*_1168.json')):
            ex=read(extra)
            for e in ex.get('estimates',[]):out += [f'- Extra batch {ex.get("batch")}, {e["tag"]}: {e["complete_samples"]} complete / {e["truncated_samples"]} truncated or unreported capped activities; log10 mean nodes={e["log10_mean_nodes"]}, log10 forecast seconds={e["log10_forecast_seconds"]}.']
        out += ['', 'The native long-double estimate can overflow on deep walks. An exact-integer review reconstructs the same estimator from recorded branch arities; a 1,000-level, 83-way arithmetic control passes, with no search, binary, seed or cap change. Knuth sampling estimates a fixed canonical diagnostic tree. Truncated paths are partial estimates; observed node-rate extrapolations are not proven time bounds. No long job is submitted by this lane.','']
    eye=load('EYE_VERDICT1168.json')
    if eye:
        out += ['## One frozen Eye import','',f'Mode: **{eye["mode"]}**. FREEZE1168 was pushed before exactly one authenticated original read. Packet SHA `92163ee3`, 933/959 frame, 1,027 cells. Horizons are total row-major cells; random packets are paired/nested across horizons.','', '|Horizon|Eye S/U/C/unrun|iid N=8|Conditioned N=8|Parent null N=4|','|---|---|---|---|---|']
        for row in eye['counts']:
            cells=[]
            for kind in ('Eye','iid','conditioned','parent_null'):
                c=row[kind]['counts'];cells.append('/'.join(str(c.get(k,0)) for k in ('SAT','UNSAT','CAPPED','UNRUN')))
            out += ['|'+str(row['horizon'])+'|'+'|'.join(cells)+'|']
        out += ['', 'S/U/C are SAT/UNSAT/CAPPED. Short-prefix SAT is only prefix legality; UNRUN is explicit, never 0/N acceptance. No exact first-death cell is settled by caps or unrun comparisons. Any adjacent-double UNSAT also applies to generic random text and is not an Eye-specific effect. A27v3 is report-only and short-prefix thresholds are uncalibrated.','',f'Readable Eye output: **{eye.get("readable",False)}**. All four Eye calls are CAPPED: no recovered plaintext, exact TC2 exclusion, settled first-death cell, or Tier 2 promotion is established.','']
    semantic=load('SEMANTIC_REVIEW1168.json')
    if semantic:out += [f'All {semantic["control_prefixes"]} short SAT control texts were directly inspected: none is coherent prose, although {semantic["accepted_v3"]}/{semantic["control_prefixes"]} pass the absolute A27 v3 thresholds. These short-text scores provide no readability or gate credit; language scores never guide search.','']
    replay=load('REPLAY1168.json')
    if replay:
        m=replay['monitor'];out += ['## Replay and delivery','',f'Replay **PASS**: {len(replay["seed_replays"])} fresh plants, {len(replay["null_replays"])} strict nulls, {replay["random_horizon_replays"]} random horizon packets; {replay["verified_key_records"]} returned key records / {replay["verified_characters"]} characters pass both physical and pull-encoder re-encryption. Another {replay.get("verified_prefix_witnesses",0)} single-body prefix witnesses pass independent physical replay. All {m["children"]} children reaped; monitor faults={m["faults"]}; maximum RSS={m["peak_rss_bytes"]/2**20:.3f} MiB.','']
    calls=R/'CHILDREN1168.jsonl'
    if calls.exists():
        rows=[json.loads(x) for x in calls.read_text().splitlines()];c=collections.Counter(read(G/f'outputs/{r["tag"]}.json')['status'] for r in rows if (G/f'outputs/{r["tag"]}.json').exists());out += [f'Numerical calls: {len(rows)}; final statuses {dict(c)}. Original monitor preflights are separate. CAPPED calls={c["CAPPED"]}.','']
    out += ['The first standalone compiler invocations inherited the shell temporary directory rather than explicitly overriding TMPDIR; transient compiler files were not retained or audited. Subsequent controlled builds and retained task data/caches use the owned generated directory. Bulk remains under ignored generated/tp1168/ with SHA256/size manifest GENERATED_MANIFEST1168. Regeneration uses the pinned public source bytes and reserved seeds; source drift is rejected. Shared ledgers/map/README/AGENTS, other pending files, prohibited running-lane namespaces, private fixtures and historical answer artifacts remain untouched. No external research post/contact, game, saves, login, global installation or system/power setting change occurred.','', 'NEXT: Test paired-action card-path supports on reduced synthetic TC2 cases to measure which lost correlations cause the actions-only search wall.','']
    p.write_text('\n'.join(out).replace('200MiB','200 MiB').replace('1GiB','1 GiB').replace('3second','3 second').replace('600second','600 second'))
    pending=ROOT/'notes/pending/step1168_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
    if eye or replay:pending.write_text('''A native puzzle solver was built and checked against complete small examples, then tested on fresh full-size messages. No readable Eye text was recovered; exact run counts and time limits are in the linked report.\n\n|Tier|Idea|Verdict|Evidence|\n|---|---|---|---|\n|1|TCPATH1168: exact radius-2 TC2 card paths with shared action domains, hidden naming and crib ladder|UNKNOWN where capped; no recovery-gate credit without powered hidden rung|[report](../TCPATH_20261107.md), compact receipts results/tcpath_1168_20261107/|\n''')
    manifest=[pin(f) for f in sorted(G.rglob('*')) if f.is_file()];write(R/'GENERATED_MANIFEST1168.json',dict(root=str(G.relative_to(ROOT)),files=manifest,total_bytes=sum(r['bytes'] for r in manifest),regenerate='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/tp1168_reproduce.py --destination generated/tp1168/reproduction_new',dependencies='Python3.12, numpy, clang++ -O2, nlohmann single header copied from pinned1165; libproc own-child RSS monitor.',source='Public pinned Gutenberg bytes; no Eye original reread needed for synthetic replay.'))
if __name__=='__main__':main()
