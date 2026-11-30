"""Render the short result, retain replay inputs and remove owned bulk traces."""
import shutil

from mp2130_run import OUT, ROOT, WORK, pin, read, stamp, write

NOTE = ROOT/'notes/MOVEPROPOSE_20261130.md'
LINK = '../'+str(OUT.relative_to(ROOT))


def prune():
    keep = {'sheet.json','legal.json','result.json','packet.json','first-FI2-partial.json'}
    deleted = []
    for folder in ('known','replay','diagnose','development','fresh','P40'):
        root = WORK/folder
        for path in root.rglob('*'):
            if path.is_file() and path.name not in keep and 'evaluator' not in path.parts:
                deleted.append((str(path.relative_to(WORK)), path.stat().st_size))
                path.unlink()
    target = WORK/'tmp'
    if target.is_dir():
        deleted += [(str(path.relative_to(WORK)),path.stat().st_size) for path in target.rglob('*') if path.is_file()]
        shutil.rmtree(target)
    prior = read(OUT/'RETAINED.json') or {'removed_files':0,'removed_bytes':0}
    paths = [pin(path) for path in sorted(WORK.rglob('*')) if path.is_file()]
    write(OUT/'RETAINED.json',dict(kept=paths, kept_bytes=sum(x['bytes'] for x in paths),
                                  removed_files=prior['removed_files']+len(deleted),
                                  removed_bytes=prior['removed_bytes']+sum(size for _,size in deleted),
                                  reason='Retain the fresh known-key sheet, replay and panel results, solver-only packets, any answer seals and source files. Frozen binaries and prior packets are read-only inputs pinned in the stage receipts.'))
    for name in ('STAGE1_PROGRESS.json','STAGE2_PROGRESS.json','STAGE3_PROGRESS.json'):
        final = OUT/name.replace('_PROGRESS','')
        progress = OUT/name
        if final.is_file() and progress.is_file():
            progress.unlink()


def number(value):
    return f'{value:,.2f}' if isinstance(value,(int,float)) else '—'


def count(row):
    if row['count_status']=='EXACT':
        return f"{row['count']:,}"
    return f"≥{row['count']:,}" if row['count'] else 'unresolved'


def short_failure(row):
    if row is None:
        return '—'
    if row['read']:
        return f"Read {row['named']:,}, replayed all nine"
    if row['status']=='AWAKE_LIMIT':
        return 'Clock cap, '+row.get('miss','unresolved')
    return row.get('miss',row['status'])


def write_results():
    s0, s1, s2, s3 = (read(OUT/f'STAGE{i}.json') for i in range(4))
    p40 = read(OUT/'P40_PACKETS.json')
    checks = read(OUT/'STAGE2_CHECKS.json')
    fault = read(OUT/'BLOCKER.json')
    lines, daily = [], []
    branch = s1['branch'] if s1 else 'unselected'
    selected = {'both':'shared sizes and body-guided proposals','shared':'shared sizes',
                'widened':'body-guided proposals','unselected':'no branch'}[branch]
    cpu0 = s0.get('replay',{}).get('cpu_s') if s0 else None
    readable = bool(s0 and s0.get('replay',{}).get('read'))
    if s3 and s3['status']=='PASS':
        lead = f"The new chain read {s3['successes']}/4 fresh synthetic sheets and neither control returned a legal key."
        next_task = ('Run the sealed P40 synthetic recovery gate within its frozen budget.' if p40 else
                     'Seal the P40 synthetic recovery gate for the frozen chain.')
    elif s3:
        lead = f"The new chain read {s3['successes']}/4 fresh synthetic sheets. The pilot missed its bar."
        next_task = 'Benchmark a compact opening formula that links repeated glyphs on fresh English practice sheets with the sizes withheld.'
    elif s2:
        lead = f"The new chain read {s2['reads']}/10 opened synthetic sheets using {selected}. The development bar kept the fresh pilot closed."
        next_task = 'Measure how many extra crib cells make the true move reachable on fresh synthetic sheets with weak 30-cell openings.'
    elif s1:
        lead = 'The supplied-size replay diagnosed the five old misses. The development panel ended before it reached its bar.'
        next_task = 'Finish the selected proposer checks on the opened synthetic sheets within the declared budget.'
    else:
        lead = 'The frozen replay prerequisite stopped the new proposer study.'
        next_task = 'Reproduce the frozen synthetic FI2 read with the pinned three solver links.'
    if readable:
        lead = 'Readable synthetic text appeared. '+lead
    lines += ['# Why the 30-cell crib missed the space move','',lead,'']
    if s1:
        lines += ['| Opened sheet | True size | Forced cards / wires | Compatible moves | Old-chain proposals / rank of true move | Diagnosis | New chain / CPU s |',
                  '| --- | ---: | ---: | ---: | ---: | --- | --- |']
        labels = ('EN1','EN3','FI2','fresh-EN2','fresh-FI1','EN2','FI1','FI3','fresh-EN1','fresh-FI2')
        for label in labels:
            row = s1['rows'].get(label)
            dev = s2['rows'].get(label) if s2 else None
            if row:
                fields = (row['size'],f"{row['forced_cards']} / {row['forced_wires']}",count(row),
                          f"{row['proposals']} / {row['judge_rank'] or '—'}",row['classification'])
            else:
                fields = (dev['true_size'] if dev else '—','—','—','—','—')
            detail = '—' if dev is None else f"{short_failure(dev)} / {number(dev['cpu_s'])}"
            lines.append('| '+' | '.join(map(str,(label,*fields,detail)))+' |')
        c = s1['counts']
        lines += ['',f"S means supplying the size brought back the true move. U means the chain omitted it and the opening admits more than 2,000 legal moves. O records another cause. The tally was **{c.get('S',0)} S, {c.get('U',0)} U, {c.get('O',0)} O**, selecting {selected}. Counts marked ≥ are replay-certified lower bounds. [Rules]({LINK}/PREREG.json) · [Diagnosis and CPU breakdown]({LINK}/STAGE1.json)", '']
        other = [(name,r['reason']) for name,r in s1['rows'].items() if r['classification']=='O']
        if other and all('stage clock' in reason for _,reason in other):
            lines += [' and '.join(name for name,_ in other)+' reached their allotted stage time without an opening witness.','']
        elif other:
            lines += ['The other cases were '+', '.join(f'{name} ({reason})' for name,reason in other)+'.','']
        timing = [f"{name} {number(row['frozen_cpu_s'])} CPU s" for name,row in s1['rows'].items()]
        lines += ['The isolated-size chain spent '+', '.join(timing)+'. Its opening formulas, move enumeration and judges are timed separately in the receipt.','']
        if s1['rows'].get('EN1',{}).get('forced_wires') == 83:
            lines += ['The earlier two-wire result on EN1 was a lower bound. At the supplied size the longer query proved all 83 wires. The three recovered true moves each ranked first.','']
    if s0 and readable:
        lines += [f"The frozen cc2123-v1 build and three links matched their hashes. A new key and ciphertext gave a zero-double, 1,027-cell round trip. The archived fresh FI2 recovered all 1,027 cells and replayed all nine bodies in {number(cpu0)} CPU seconds. [Replay]({LINK}/STAGE0.json)",'']
    if checks:
        freeze = read(OUT/'CC2130_FREEZE.json')
        limit = freeze['config']['proposal_cpu_s']
        lines += [f"The proposer matched brute force on {len(checks['toys'])} toys and accepted all {len(checks['planted_assignments'])} separately pinned legal assignments. One solver reused opening clauses across all sizes, with {limit:,} CPU seconds for proposals. The starter kept the card positions from each opening witness and filled the unobserved positions from the sheet's seed. [Checks]({LINK}/STAGE2_CHECKS.json) · [Freeze]({LINK}/CC2130_FREEZE.json)",'']
    if s2:
        lines += [f"Development rescued {s2['rescued']}/5 misses and retained {s2['retained']}/5 former reads in {number(s2['cpu_s'])} CPU seconds. Reads required at least 1,007 names and exact re-encryption of all nine bodies. The number matching all 1,027 names was {s2.get('verbatim',0)}. Each sheet had a 2,400-CPU-second allowance. [Development]({LINK}/STAGE2.json)",'']
    if s3:
        lines += ['| Fresh sheet or control | Verdict | Named cells | CPU s |','| --- | --- | ---: | ---: |']
        for name,row in s3['rows'].items():
            short = ('Exact replay' if row['read'] else short_failure(row)) if row['role']=='plant' else ('Legal key' if row['legal_key'] else 'Keyless' if 'KEYLESS' in row['status'] else 'Unresolved')
            name = name.removeprefix('mp2130-')
            lines.append(f"| {name} | {short} | {row['named'] if row['named'] is not None else '—'} | {number(row['cpu_s'])} |")
        protocol = read(OUT/'STAGE3_PROTOCOL.json')
        links = ', '.join(f"[PG {row['id']}]({row['catalog']})" for row in protocol['books'].values())
        details = ['The pilot outputs were sealed before grading.']
        w4 = s3['rows'].get('W4',{})
        if w4.get('status') == 'UNRESOLVED' and w4.get('proposals') == 0:
            details.append('W4 reached the shared proposal cap with zero candidates.')
        for label,row in s3['rows'].items():
            if row['read'] and not row['verbatim']:
                detail = label.removeprefix('mp2130-')
                detail = detail[0].upper()+detail[1:]
                details.append(f"{detail} differs in {1027-row['named']} names, and its legal key reproduces every glyph.")
        lines += ['',f"{' '.join(details)} [Pilot]({LINK}/STAGE3.json) · {links}",'']
    if fault:
        lines += [fault['summary'],'']
    p40_text = 'P40 was sealed and left unrun.' if p40 else 'P40 stayed unsealed.'
    if not s3:
        p40_text = 'The fresh sheets and both controls stayed unrun. '+p40_text
    start = read(OUT/'START.json')
    lines += [f"{p40_text} The run started at {start['recorded_intake_utc'][11:19]} UTC. The initial filename inventory went beyond the input list. The research reads used the named synthetic archives. The retained files provide the solver pins, sheets and replay receipts. [Inventory]({LINK}/RETAINED.json)",'',f'NEXT: {next_task}','']
    NOTE.write_text('\n'.join(lines))
    tally = ', '.join(f"{s1['counts'].get(k,0)} {k}" for k in 'SUO') if s1 else 'diagnosis unrun'
    result = f"{tally}. {selected.capitalize()}."
    if s2:
        result += f" Opened {s2['reads']}/10 with {s2['rescued']}/5 misses rescued and {s2['retained']}/5 old reads retained."
    result += f" Fresh {s3['successes']}/4 with {'an' if s3['english'] else 'zero'} English read{'s' if not s3['english'] else ''}." if s3 else ' Fresh pilot unrun.'
    daily += [f"The earlier method again read all nine practice messages on its Finnish replay in {number(cpu0)} CPU seconds." if readable else 'The earlier method did not clear its replay check.',
              f"The five old failures broke down as {s1['counts'].get('S',0)} helped by giving the shuffle size, {s1['counts'].get('U',0)} with too many compatible shuffles, and {s1['counts'].get('O',0)} with other causes." if s1 else 'The supplied-size comparison did not finish.',
              f"The chosen test used {selected} to find shuffle candidates from the opening." if s1 else 'The result did not select a new search method.',
              f"The new method read {s2['reads']} of ten previously opened practice sheets." if s2 else 'The new method did not finish its practice test.',
              (f"The new-book trial read {s3['successes']} of four practice sheets, and the next task is to {next_task[0].lower() + next_task[1:]}" if s3 else
               f"The new-book trial stayed unrun, and the next task is to {next_task[0].lower() + next_task[1:]}")]
    status = ('PILOT '+s3['status']) if s3 else 'DEVELOPMENT '+s2['status'] if s2 else 'INCOMPLETE'
    write(OUT/'TRACKED_ROW.json',dict(date='2026-11-30',step=2130,solver='cc2130-v1' if checks else 'cc2123-v1 diagnostic',
          setting=f'Unit-advance one-mover Separator16, sizes 8–16, {selected}',cells_per_body=30,
          result=result,budget='2,400 CPU seconds per sheet. Stage 1 at most 45 awake minutes.',status=status,report=pin(NOTE)))
    write(OUT/'CLOSEOUT.json',dict(daily=daily,next=next_task, limits='Synthetic one-mover sheets and 30-cell equality openings. Eight or more toys check only their finite key spaces. Capped sizes remain unresolved.',
          branch=branch, p40_sealed=bool(p40), readable_synthetic=readable))


if __name__ == '__main__':
    prune()
    write_results()
    stamp('CLOSEOUT_CLOCK',status='RESEARCH_FINISHED',hard_awake_s=14400)
