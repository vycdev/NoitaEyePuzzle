"""Compact task-owned report tables; no original puzzle input access."""
from tc2_1165_common import *

def counter(rows,N):
    c=collections.Counter(r.get('status','UNRUN') for r in rows);c['UNRUN']+=N-len(rows)
    return '/'.join(str(sum(v for k,v in c.items() if k.startswith('UNRUN'))) if s=='UNRUN' else str(c[s]) for s in ['SAT','UNSAT','CAPPED','UNRUN'])

def render():
    p=ROOT/'notes/TC2DEC_20261107.md';base=p.read_text().split('<!-- GENERATED_RESULTS1165 -->')[0];lines=['<!-- GENERATED_RESULTS1165 -->','\n## Measured results\n']
    lines+=['|Encoding|Exact reduced controls|Total control wall s|Peak MiB|','|---|---|---:|---:|']
    for label,name in [('E1 finite-site BV','E1_final'),('Incremental binary CNF','CNF'),('Conditional-link CNF','LINKS')]:
        f=R/f'CONTROLS_{name}_1165.json'
        if f.exists():
            r=read(f);lines.append(f'|{label}|{r["status"]}: 6 complete key sets, 2 faults, mutant|{r.get("seconds",0):.3f}|{r.get("peak_rss_bytes",0)/2**20:.3f}|')
        else:lines.append(f'|{label}|NOT_RUN|—|—|')
    lines+=['','E1 completed the first full PASS and remains the frozen winner. The conditional-link fallback uses one retained word per site with guarded frame/read equalities; a latest-touching-swap argument gives the same update, and the complete reduced key-set tests independently check it. Its full-packet diagnostics reuse exposed plants and earn no fresh gate credit.','']
    if (R/'LADDER1165.json').exists():
        lad=read(R/'LADDER1165.json');lines+=['### Full-size synthetic ladder','', '|Encoding / rung|Plant 0: verdict, s, correct/1027|Plant 1: verdict, s, correct/1027|Peak MiB|Status|','|---|---|---|---:|---|']
        for label,rows in [('E1',lad['rows']),('CNF',lad.get('runner_up',[]))]:
            for r in rows:
                cells=[];calls=r.get('plants',[]);grades=r.get('grades',[])
                for i in range(2):
                    if i>=len(calls):cells.append('UNRUN');continue
                    c=calls[i];g=grades[i] if i<len(grades) else {};correct=g.get('correct');cells.append(f'{c["status"]}, {c["seconds"]:.3f}, {correct if correct is not None else "NA"}')
                peak=max((c['peak_rss_bytes']/2**20 for c in calls),default=0);lines.append(f'|{label} / {r["rung"]}|{cells[0]}|{cells[1]}|{peak:.3f}|{r["status"]}|')
        lines+=['',f'**L* = {lad.get("Lstar") or "not established"}.** K is a supplied-key control, not unknown-key recovery. NA means no selected plaintext; it is not zero correct characters. Every cap is UNKNOWN for exclusion. All returned complete texts are physically re-encrypted before grading.','', '|Matched null rung|SAT / UNSAT / CAPPED / UNRUN (N=2)|','|---|---|']
        for rung in ['K','A','N','OPEN_L24','OPEN_L12','R']:
            match=next((r for r in lad.get('nulls',[]) if r.get('engine')=='E1' and r['rung']==rung),None);lines.append(f'|E1 / {rung}|{counter(match.get("calls",[]) if match else [],2)}|')
        lines+=['','The two plant outputs are sealed before their grades are reported. Pilot grades may determine whether candidate-powered null calls are prioritized; this is procedural single-executor evaluation, not OS-enforced blindness. A fresh owner gate, if released, seals all eight plant/null outputs before answer grading.','']
    if (R/'TC4_COMPARISON1165.json').exists():
        r=read(R/'TC4_COMPARISON1165.json');lines.append(f'TC4 exposed TRAIN, naming and full plaintext supplied: **{r["status"]}, {r["seconds"]:.3f}s, {r["peak_rss_bytes"]/2**20:.3f}MiB**, nominal900s allowance. Zero recovery credit.\n')
    if (R/'OWNER_GATE1165.json').exists():
        r=read(R/'OWNER_GATE1165.json');lines+=['### Owner gate','',f'**{r["status"]}.**']
        if r['status'].startswith('NOT_RUN'):lines.append('No fresh gate plant or null was attempted: 0/4 attempted in each cohort, not a measured 0/4 recovery result.')
        else:lines.append('Per-plant correct counts: '+', '.join(str(g.get('correct')) for g in r.get('grades',[]))+'. '+('A 3/4 pass is marginal.' if r.get('marginal') else ''))
        lines.append('')
    if (R/'LINKS_K_CONTROL1165.json').exists():
        k=read(R/'LINKS_K_CONTROL1165.json');last=next((r for r in reversed(k['rows']) if 'receipt' in r),None)
        if last:
            peak=max(last['receipt']['peak_rss_bytes'],last['receipt']['wait4_ru_maxrss_bytes'])/2**20
            lines.append(f'Conditional-link full-size known-key control: **{last["status"]}, {last["seconds"]:.3f}s, {peak:.3f}MiB, {last.get("correct")} /1027correct**.\n')
    if (R/'LINKS1165.json').exists():
        r=read(R/'LINKS1165.json');lines+=['### Conditional-link fallback','', '|Rung|Plant 0|Plant 1|Correct counts|','|---|---|---|---|']
        for row in r['rows']:
            calls=row.get('calls',[]);grades=row.get('grades',[]);cs=[f'{c["status"]} {c["seconds"]:.3f}s, {c["peak_rss_bytes"]/2**20:.1f}MiB' for c in calls];cs+=['UNRUN']*(2-len(cs));lines.append(f'|{row["rung"]}|{cs[0]}|{cs[1]}|{[g.get("correct") for g in grades]}|')
        lines.append('')
    if (R/'EYE_VERDICT1165.json').exists():
        e=read(R/'EYE_VERDICT1165.json');f=read(R/'FREEZE1165.json');lines+=['### One frozen Eye import','',f'Mode: **{e["mode"]}**. The pushed FREEZE1165 precedes the sole original read; framed packet SHA92163ee3, nine933/959reset bodies, all1027cells. The short horizons contain49and98total row-major cells (E1prefix/body); they are not441/882-cell per-body truncations. Eight iid and eight opening-conditioned full packets are nested across horizons, so the horizon cohorts are paired.','', '|Horizon|Eye|iid N=8 S/U/C/unrun|Conditioned N=8 S/U/C/unrun|Parent null N=4 S/U/C/unrun|','|---|---|---|---|---|']
        for h in f['horizons']:
            rows=[r for r in e['rows'] if r['horizon']==h];eye=next((r for r in rows if r['kind']=='Eye'),None);desc=f'{eye["status"]} {eye.get("seconds",0):.3f}s' if eye else 'UNRUN';lines.append(f'|{h}|{desc}|{counter([r for r in rows if r["kind"]=="iid"],8)}|{counter([r for r in rows if r["kind"]=="conditioned"],8)}|{counter([r for r in rows if r["kind"]=="parent_null"],4)}|')
        lines+=['','S/U/C are SAT/UNSAT/CAPPED. An unrun call is explicitly counted and never treated as 0/N acceptance. A SAT at a short horizon proves only prefix legality. Every selected key is re-encrypted at its exact horizon; A27v3 is report-only and its full-length thresholds are uncalibrated for short prefixes. No exact first-death cell is settled by a cap or a coarse pair of horizons. Finite random/null outcomes give key-set comparisons, not a population anomaly or wider-family exclusion.','']
        reviews=R/'SEMANTIC_REVIEW1165.json'
        if reviews.exists():lines.append(read(reviews)['summary']+'\n')
    if (R/'FALLBACK1165.json').exists():
        r=read(R/'FALLBACK1165.json');lines+=['### Prefix scheduling fallback','']
        for row in r.get('rows',[]):
            calls=row.get('calls',[]);lines.append(f'Batch{row["batch"]}: '+('; '.join(f'plant{c["plant"]} {c["status"]} {c["seconds"]:.3f}s, SAT horizon{c["progress"].get("solved_prefix_horizon_per_body")}' for c in calls) if calls else row.get('status','UNRUN'))+'.')
        lines+=['',r.get('request_draft','No request draft.')+'. No long job was submitted by this lane. Partial prefix witnesses are independently re-encrypted and are not projected into full plaintext recovery.','']
    if (R/'REPLAY1165.json').exists():
        r=read(R/'REPLAY1165.json');lines+=['### Replay and delivery','',f'Seed replay: **{r["plants_regenerated"]}plants / {r["source_characters"]}characters**. Independent physical and rotating-coordinate replay checks **{r["returned_keys_independently_reencrypted"]}key/witness records / {r["returned_key_characters"]}characters**, including{r["partial_prefix_witnesses_checked"]}prefix snapshot files. {r["nulls_regenerated"]}strict nulls and{r["random_horizon_packets_replayed"]}random-horizon packets replay exactly. All{r["children_reaped"]}children are reaped, monitor faults={r["monitor_faults"]}, maximum child RSS={r["peak_child_rss_bytes"]/2**20:.3f}MiB, within6GiB.','',f'Numerical calls: **{r["solver_calls"]}**, verdicts **{r["solver_statuses"]}**. The allocator-cap corrections preserve raw status receipts and seals; they do not alter any key, model, source, budget or solver setting.','', 'Exact synthetic-input regeneration (new destination required):','', '```sh','/Users/vycdev/eyeloop/venv/bin/python scripts/tc2_1165_reproduce.py --destination generated/tc2_1165/reproduction_new','```','','The committed GENERATED_MANIFEST1165 gives SHA256 and size for retained owned bulk. Public source bytes are pinned; drift is rejected. This command never opens original Eye data or claims new recovery credit. The replay command is `.../venv/bin/python scripts/tc2_1165_replay.py` on the retained owned outputs. No package was installed. Shared ledgers/map/AGENTS/README and every other pending file remain untouched. No private fixture, scratch search, protected other-task payload, game/save/login, external research post/contact, unrelated-process intervention, system/power setting or event-log access occurred.','']
    p.write_text((base+'\n'+'\n'.join(lines)).rstrip()+'\n')
if __name__=='__main__':render()
