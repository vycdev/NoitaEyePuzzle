"""Build the human report and integrate lane handoffs; never reads raw Eye input."""
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import sys
spec=importlib.util.spec_from_file_location('shifted_run',Path(__file__).with_name('run.py'))
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
ROOT,OUT=M.ROOT,M.OUT
NEXT='Test delayed onset of aligned shared continuations on fresh m8 synthetic plants against the frozen return-lag profile.'
def fmt(x):
    if x is None:return 'missing'
    return f'{x:.6g}'
def cell(d):return f"{fmt(d['median'])} [{fmt(d['central95'][0])}, {fmt(d['central95'][1])}]; {fmt(d.get('rank'))}"
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])
def row_count(text):
    return sum(1 for line in text.splitlines() if line.startswith('|') and
      line.split('|')[1].strip().lower() not in ['id','tier','tier1 row','date','date / tier / id'] and
      not re.match(r'^\|[\s:|-]+\|?$',line))
def normalize_links(text,parent):
    def fix(m):
        target=m.group(1)
        if '://' in target:return m.group(0)
        p=(parent/target).resolve()
        if p.is_relative_to(ROOT) and p.is_file():return ']('+os.path.relpath(p,ROOT/'notes')+')'
        return m.group(0)
    return re.sub(r'\]\(([^)]+)\)',fix,text)
def integrate():
    folded=[];texts=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        b,pin=M.blob(p);text=normalize_links(b.decode(),p.parent);lines=text.splitlines()
        count=row_count(text)
        folded.append(dict(**pin,rows=count));texts.append(text);p.unlink()
    ledger=ROOT/'notes/IDEAS.md';old=M.blob(ledger)[0].decode()
    if '## Shifted return profile — October 29, 2026' in old:raise RuntimeError('Already integrated')
    summary='\n'.join([
      'On October 29, 2026, we measured whether the Eye messages return to shared symbols a few positions away from their first differences.',
      'The shifted return counts were ordinary across all nine requested comparison groups, while the same-position returns arrived later than in those groups.',
      'A small artificial shift test passed its detection check, but the fixed Eye rule kept the larger experiment closed.',
      'Every new artificial message decoded correctly, independent counts agreed, and no readable Eye text appeared.',
      'The next useful test is to delay the start of shared continuations on artificial messages and compare their return timing.'])
    rows=[
      ['2026-10-29 / Tier1 / SR-identity','Off-diagonal profile must reproduce unchanged step90 on its diagonal.','Freeze before Eye/new plants; authenticate10saved files; all3456saved identities.','NOTHING / PASS: Eye66/1152,drop48/1120;3456exact saved S2 checks.','Sole Eye read; no fit or recovery credit.'],
      ['2026-10-29 / Tier1 / SR-shifts','Missing same-position returns may be displaced by1–6letters.','FrozenN6/N3/max against9armA,2armB,2step96,C3-16cohorts.','NOTHING / NO SHIFT: Eye149/88/max24at+1; all9A N6/N3 central95contain; no small-offset column above all plants.','14cohorts/3456packets; finite source/key priors; no universal indel exclusion.'],
      ['2026-10-29 / Tier1 / SR-timing','A divergence kick would concentrate returns in lags1–8.','Frozen diagonal bins1–4/5–8/9–16/17–32,secondary33–64.','UNCLEAR / Eye4/11/17/34,secondary17; early15/66=.227273 below all9A medians/central95.','Descriptive only; opposite early-kick direction, no independent cipher SIGNAL.'],
      ['2026-10-29 / Tier1 / SR-pilot','Frozen indel wrapper increases shifted returns at m8.','64fresh,32EN32FI,9books; one-sided MW versus savedA0n192.','NOTHING / powerPASS p=.00516591873; N6median167.5vs155;0/64corners,0/64triple; Eyegateclosed,mainNOT_RUN.','9156tree rejections/9220plans; accepted law strongly structure-conditioned.'],
      ['2026-10-29 / Tier1 / SR-validation','The shifted statistic and supplied-key plants independently reproduce.','20saved+Eye independent64×13counts;64physicalroundtrips and profiles;16same-seed replays.','NOTHING / PASS65728freshchars,0doubles;16exactbyte replays; historical pins preserved.','No readable Eye text,keyfit,SIGNAL,Tier2 or owner-gate credit.']]
    own='## Shifted return profile — October 29, 2026\n\nOwner/orchestrator step103/lane1, Tier1. [Report](SHIFTED_RETURNS_20261029.md); [frozen protocol](../results/shifted_returns_20261029/PROTOCOL.json). One authorized Eye read computes only the frozen deterministic return profile, with independent recount; no key/plaintext fit or recovery credit.\n\n'+table(['Date / tier / ID','Hypothesis and expected observation','Test','Result and numerical receipt','Limits'],rows)+'\n\nNEXT: '+NEXT+'\n\n'
    handoff=''
    if texts:handoff='## Integrated lane handoffs for step103\n\n'+'\n\n'.join(texts)+'\n\n'
    ledger.write_text(summary+'\n\n'+own+handoff+old)
    M.save('HOUSEKEEPING.json',dict(folded=folded,total_folded_rows=sum(r['rows'] for r in folded),own_rows=len(rows),absent_requested=[n for n in ['step101_IDEAS_ROWS.md','step102_IDEAS_ROWS.md'] if not any(Path(r['path']).name==n for r in folded)],message='No pending fragments present at delivery.' if not folded else 'All present pending fragments folded and deleted; research outputs not used.'))
    data=M.read('data/research-map.json');node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['description']+=' Step103 freezes offset±6/lag64 returns, authenticates saved cohorts and applies a binding64-packet indel-shift pilot; sole Eye computation is the frozen deterministic profile.'
    node['observed']+=' Step103 NO SHIFT: EyeN6=149,N3=88,max24at+1; all9armA N6/N3 central95contain,no small-offset extreme. PilotN6p=.00516591873passes; Eyegateclosed,mainnotrun. Earlydiagonal15/66=.227273 below everyarmA median/central95; descriptive.3456saved identities,20independent+Eye profiles,64physicalroundtrips/65728chars,16exactreplays,0doubles.'
    node['limits']+=' Step103 NO SHIFT is the frozen finite-reference reading,not universal indel exclusion. Whole-plan opening-tree conditioning rejects9156of9220proposals; source edits can cancel or move/delete baseline tokens. Lag timing is descriptive,not fresh held-out evidence or cipher SIGNAL. No Eyeplaintext/keyfit,Tier2 or recoverycredit;98%plusproven-equivalence gate unchanged.'
    node['next']=NEXT
    for path,label in [('notes/SHIFTED_RETURNS_20261029.md','Step103 shifted-return profile and closed main gate'),('results/shifted_returns_20261029/PROTOCOL.json','Step103 frozen offsets,lag bins,source wrapper and gates'),('results/shifted_returns_20261029/EYE_PROFILE.json','Step103 sole authorized Eye return profile'),('results/shifted_returns_20261029/PILOT.json','Step103 binding indel-shift power pilot')]:node.setdefault('evidence',[]).append(dict(path=path,label=label))
    for r,text in zip(folded,texts):
        for target in re.findall(r'\]\(([^)]+\.md)\)',text):
            p=(ROOT/'notes'/target).resolve()
            if p.is_relative_to(ROOT) and p.exists():
                rel=str(p.relative_to(ROOT))
                if not any(v['path']==rel for v in node['evidence']):node['evidence'].append(dict(path=rel,label=Path(r['path']).stem+' folded handoff'))
        # Preserve the handoff result in the ledger and map without running its research.
        node['limits']+=' '+Path(r['path']).stem+' integrated as documentation only; no research outputs rerun by step103.'
    data['history'].insert(0,dict(date='2026-10-29',summary='Shifted returns: EyeN6=149,N3=88,max24at+1; NO SHIFT across9armA cohorts.64fresh m8 indel pilot passesp=.00516592,but Eyegateclosed,mainNOT_RUN. Earlydiagonal15/66belowallAmedians/central95,descriptive.3456saved profiles,64physicalroundtrips,0doubles; no readable Eye text,fit or recoverycredit.'))
    data['updated']='2026-10-29';(ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
def late():
    """Fold handoffs fetched after the first documentation checkpoint."""
    M.clock('Stage5 late handoff before');h=M.read(OUT/'HOUSEKEEPING.json');texts=[]
    data=M.read('data/research-map.json');node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        b,pin=M.blob(p);text=normalize_links(b.decode(),p.parent);h['folded'].append(dict(**pin,rows=row_count(text)));texts.append(text)
        # This is a documentation handoff, not a recomputation or research-input read.
        paragraph=next(v.strip() for v in text.split('\n\n') if v.strip() and not v.lstrip().startswith(('#','|')))
        node['observed']+=' '+p.stem+' handoff: '+paragraph
        node['limits']+=' '+p.stem+' integrated as documentation only; step103 computes no message/cluster cuts and reruns no handoff research.'
        for target in re.findall(r'\]\(([^)]+\.md)\)',text):
            target=(ROOT/'notes'/target).resolve()
            if target.is_relative_to(ROOT) and target.exists():
                rel=str(target.relative_to(ROOT))
                if not any(e['path']==rel for e in node['evidence']):node['evidence'].append(dict(path=rel,label=p.stem+' folded handoff'))
        p.unlink()
    if texts:
        lp=ROOT/'notes/IDEAS.md';old=M.blob(lp)[0].decode();lp.write_text((old+'\n\n## Integrated late lane handoffs for step103\n\n'+'\n\n'.join(texts)).rstrip()+'\n')
        h['total_folded_rows']=sum(r['rows'] for r in h['folded']);h['message']='Fetched handoffs folded into IDEAS/map and deleted; research outputs not read or rerun.'
        h['absent_requested']=[n for n in ['step101_IDEAS_ROWS.md','step102_IDEAS_ROWS.md'] if not any(Path(r['path']).name==n for r in h['folded'])]
        M.save('HOUSEKEEPING.json',h);(ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
    report();M.clock('Stage5 late handoff checkpoint')
def report():
    p=M.read(OUT/'PROTOCOL.json');ref=M.read(OUT/'SAVED_REFERENCE.json');eye=M.read(OUT/'EYE_PROFILE.json')['profile'];pilot=M.read(OUT/'PILOT.json');gate=M.read(OUT/'GATE.json');valid=M.read(OUT/'VALIDATION.json');house=M.read(OUT/'HOUSEKEEPING.json')
    h=(OUT/'PROTOCOL.sha256').read_text().strip();lines=[]
    def add(s=''):lines.append(s)
    add('# Shifted returns — October 29, 2026\n')
    add('**Frozen reading: NO SHIFT.** Eye N6=149 and N3=88 lie inside all nine requested arm-A central95 intervals, and no offset±1..±3 exceeds every plant. The64-packet indel pilot passes its binding power check (**p=0.00516591873**), but the separate Eye gate is closed. The192-per-cell main experiment is **NOT_RUN**. No readable Eye plaintext appeared; this is a deterministic profile comparison, with no key or plaintext fitting.\n')
    add('## Freeze, clock and exact scope\n')
    add(f"Owner/orchestrator step103,lane1,Tier1. Start **{p['start_utc']}**, freeze **{p['frozen_utc']}**. [PROTOCOL.json](../results/shifted_returns_20261029/PROTOCOL.json) SHA-256 **`{h}`** precedes the sole Eye read and every new plant. [CLOCK.jsonl](../results/shifted_returns_20261029/CLOCK.jsonl) checks before/checkpoints after each stage under the10,800-second measured awake cap, using the greater of UTC elapsed and monotonic elapsed on the owner-declared never-sleep Mac. Research validation finishes at463.700awake seconds; delivery/checks remain under the same cap.\n")
    add('One Python controller plus one awaited single-thread Node child at most; numerical,UV and V8 pools1. No subagents or helpers remain. All temporary/cache/bulk writes are repository-local; lane2/lane3 are read-only. No step101/102 research directory is read or written. Hashes of all explicit research/code/source/documentation reads are in [PROVENANCE.json](../results/shifted_returns_20261029/PROVENANCE.json); bulk packets have a committed manifest.\n')
    add('The step90 Python/source module,its imported first-mismatch/S2 code,step96 C6 mask/implementation and A0 wrapper,card-v2 b,step76 totalEye(trial,.6),SAMPLER.diff and m-deck key factory are unedited and hash-pinned. Framing is nine zero-based c1 arrays,c0 excluded. The C6/b mask begins at24,24,24,5,9,5,20,20,20 and keeps876positions. Only already published b/C6 constants are compared; neither is recomputed on the Eye. No per-message cuts,detector,structure items,closures,new cipher mechanism or recovery run is computed.\n')
    add('## Frozen statistic and identity\n')
    add('For each i<j,import the exact step90 eligible pair: first mismatch s must satisfy0<s<min(body lengths). For k1..64 and d−6..+6,count equality between positions s+k and s+k+d only when both positions are in both bodies,i.e. in[0,min lengths). Primary lags are1..32;33..64 is secondary. N6 sums the12 nonzero primary columns;N3 sums±1..±3;max retains tied offsets. Bin shares divide diagonal bin counts by primary S2: the first four sum to1;the33..64 ratio is secondary and is not another component of that sum.\n')
    add(f"Identity **PASS** on the Eye (**S2=66/1152,drop E1/W1=48/1120**) and on **{ref['identity_packets']} authenticated saved packets**, exceeding the required8. A mismatch would have stopped before new plants. All10 requested packet files pass their existing SHA-256/byte manifests; no cohort is missing,regenerated or substituted. ArmA uses92 m8/m16,94 m12/m16/m20,and98 fresh-source m8/m12/m16/m20;the extra94 m16 draw is retained separately. ArmB uses97 m8/m16;96 uses main m8 A0/A2;100 uses C3-16 only. Other laws in shared files are not scored.\n")
    add('Chance comparison is count/83 only for independent uniform labels. Deck dependence and early negative offsets crossing the shared opening prevent treating these opportunities as independent trials. The same opportunity tables hold for every saved/new packet because their exact opening trees and lengths agree; no source-dependent exposure correction is needed.\n')
    add(table(['Lag bin']+[str(d) for d in M.OFF],[[f'{lo}–{hi}']+eye['bin_comparisons'][i] for i,(lo,hi) in enumerate(M.BINS)]));add()
    primary_comp=[sum(r[d] for r in eye['comparisons'][:32]) for d in range(13)]
    add('Primary comparison totals for d−6..+6: '+', '.join(map(str,primary_comp))+'. N6 has '+str(sum(v for d,v in enumerate(primary_comp) if d!=6))+' comparisons;independent-uniform expectation '+fmt(sum(v for d,v in enumerate(primary_comp) if d!=6)/83)+'. N3 expectation '+fmt(sum(v for d,v in enumerate(primary_comp) if 1<=abs(d-6)<=3)/83)+'.\n')
    add('## Eye profile and saved references\n')
    add('Eye **N6=149,N3=88,max off-diagonal=24 at d=+1**. Primary column totals d−6..+6: '+', '.join(map(str,eye['primary_columns']))+'.\n')
    add(table(['Lag bin','Diagonal returns','Share of primary S2'],[[f'{lo}–{hi}',eye['bin_returns'][i][6],fmt(eye['lag_shares'][i])] for i,(lo,hi) in enumerate(M.BINS)]));add()
    add('Every cell below is **median[inclusive central95];Eye two-sided inclusive add-one rank**. Endpoints use ranks7/250 at n256 and5/188 at n192;medians average the middle pair. Rank=min(1,2(1+min(#≤Eye,#≥Eye))/(n+1));these are descriptive ranks,not a new multiplicity-adjusted discovery. N6,N3 and maximum are inside every listed interval.\n')
    add(table(['Saved cohort / n','N6','N3','Maximum nonzero column','rho(N6,C6)','rho(N6,S2)'],[[f"{k} /{v['N6']['n']}",cell(v['N6']),cell(v['N3']),cell(v['max_off_diagonal']),fmt(v['Spearman_N6_C6']),fmt(v['Spearman_N6_S2'])] for k,v in ref['cells'].items()]));add()
    add('The five diagonal-share distributions and ranks are retained separately,including secondary33..64/S2. Eye shares are.060606,.166667,.257576,.515152,.257576.\n')
    add(table(['Saved cohort','1–4','5–8','9–16','17–32','33–64 /S2'],[[k]+[cell(v) for v in c['lag_shares']] for k,c in ref['cells'].items()]));add()
    add('**Descriptive early-lag line:** Eye 15/66=22.7273% at lags 1–8 is **LESS** than every saved cohort median, including both source arms, step96 A0/A2 and C3-16, and lies below every arm-A central95 interval;this is the opposite direction to an early kick at divergence. ArmA medians range46.1885%–62.7555%;the Eye has0or1 reference packet at/below its early share per cohort,two-sided ranks.00778210or.0155642. This timing observation is descriptive only and is not cipher SIGNAL or independent held-out evidence.\n')
    add('### Full primary R table\n')
    add('Each entry is **Eye / saved92 armA m8 median / saved92 armA m16 median** for that exact(k,d). The fresh-source98 and extra94 median matrices are also in SAVED_REFERENCE.json. These are per-cell medians,so their sums need not equal scalar medians.\n')
    a=ref['cells']['92_A_m8']['R_medians'];b=ref['cells']['92_A_m16']['R_medians']
    add(table(['k']+[str(d) for d in M.OFF],[[k+1]+[f"{fmt(eye['R'][k][d])}/{fmt(a[k][d])}/{fmt(b[k][d])}" for d in range(13)] for k in range(32)]));add()
    add('## Indel-shift power pilot and closed main gate\n')
    add('The frozen wrapper begins with the unchanged A0 source and key. At every opening-tree fork,in increasing fork/minimum-body order,it uniformly chooses one child group,then insertion/deletion half each,length1..6,and a position0..8 after the fork. Insertion tokens come from a uniform same-book fragment. Descendants inherit the group edit. Edits use unedited A0 coordinates and apply in decreasing position;ties use reverse fork order. A64-character same-book tail extends the observation before cropping to original lengths. Baseline substitutions and copy events stay as the same carried tokens;an indel can move or delete those tokens. No source/key/score-based replacement occurs.\n')
    c=pilot['cell'];pc=pilot['positive_control']
    add(f"Fresh m8 **64packets,32EN/32FI,all9books**,namespace103000000. Against the fixed step96 main A0 n192,one-sided asymptotic Mann–Whitney with continuity/tie correction gives **U={fmt(pc['U'])},p={fmt(pc['p'])}<.01**. Baseline N6 median155[99,223];pilot167.5[124,219]. Binding power gate **PASS**,without tuning.\n")
    add(table(['Pilot scalar','Median[central95];Eye rank','Eye interval verdict'],[[k,cell(c[k]),'inside' if c[k]['inside'] else 'outside'] for k in ['b','C6','S2','drop_E1W1','N6','N3']]));add()
    add('Pilot corner(b≥110.904,S2≤66):**0/64**;triple corner(also C6≥32.509):**0/64**. These are pilot counts and do not replace an unrun main cell.\n')
    add(f"Structural conditioning requires **{c['total_proposals']} whole edit plans for64 accepted packets**,including **{c['rejections']['opening_tree']} opening-tree rejections**,**0 double rejections**,maximum{c['max_proposals']} plans for one packet. Thus99.3059% of proposals are rejected. Accepted edits are strongly conditioned,can cancel along ancestral branches,and are not an unconditioned independent-indel prior;this limits generalization. Every rejection is for the frozen structural rules.\n")
    add('Eye gate: N6=149 is below every armA upper97.5 endpoint(219–247);no single d in±1..±3 exceeds every plant in all nine cohorts. Therefore **CLOSED**,despite pilot power. Both fresh m8/m12 n192 main cells,main corner/triple counts and LOBO b tails are **NOT_RUN/unavailable**,not zero. No MAIN.json is manufactured;GATE.json records the stop.\n')
    add('The frozen **NO SHIFT** condition holds: EyeN6 andN3 are inside every requested armA central95,and no small-offset column is above all plants. This does not exclude insertions/deletions under every cipher/source prior,or reinterpret the original S2/C6 conflict as solved. No larger run is authorized by this gate.\n')
    add('## Validation, preservation and delivery\n')
    add('**PASS** independent Python recount of all64×13 return and opportunity cells on20 seeded-random saved packets plus the saved sole-read Eye arrays. Independent physical encryption and decoding pass all64new packets/**65,728characters**;all64new profiles also independently match,all lengths/ranges/opening trees/key/source hashes pass,and there are **0 adjacent doubles**. Sixteen same-seed complete packets replay exactly,including rejection counts and edit plans. See VALIDATION.json;no historical source or receipt changes.\n')
    add(f"Same-seed replay SHA-256 `{valid['same_seed_replay']['sha256']}`. All explicit research inputs are preserved and rechecked. Packet data,job arrays,logs,temp/cache remain ignored under generated/,with GENERATED_MANIFEST.json and REPRODUCE.md.\n")
    if house['folded']:add('Delivery handoffs folded into IDEAS and the research map,then deleted: '+', '.join(f"{Path(r['path']).name}({r['rows']}rows)" for r in house['folded'])+f";{house['total_folded_rows']} total rows,plus5own rows.\n")
    else:add('Lane1 fetched origin/main before delivery. **No notes/pending/*_IDEAS_ROWS.md fragments were present**,including step101/step102;**0folded rows**,plus5own Tier1 rows. No Completed section was added to AGENTS.md. The existing research-map node is updated and the required map/artifact checks are recorded in CHECKS.json.\n')
    add('No private fixture,scratch search,historical plaintext answer,game/save/login,download/install,contact,external research post,other-process intervention,system/power setting or event-log access occurs. No readable Eye plaintext,key fit,cipher SIGNAL,Tier2 promotion or recovery-gate credit is claimed. The owner98%-plus-proven-equivalence gate remains unchanged.\n')
    add('NEXT: '+NEXT)
    (ROOT/'notes/SHIFTED_RETURNS_20261029.md').write_text('\n'.join(lines)+'\n')
    (OUT/'REPRODUCE.md').write_text('''# Reproduce step103

Use the repository Python venv (Python3.12,numpy,scipy) and Node;no new installation is needed. All numerical/UV/V8 thread pools are1. Frozen code is run.py and worker.cjs;historical dependencies,source books and saved input hashes are in PROTOCOL.json. Only the exact paths listed there may be read from other clones;never write there. Missing or bad-hash cohorts are skipped,never regenerated.

Original staged commands (from repository root):

```sh
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py references
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py main
/Users/vycdev/eyeloop/venv/bin/python results/shifted_returns_20261029/run.py validate
```

The clock and output-exclusive writes intentionally prevent casual reruns in the completed output directory. For an explicitly authorized replay,use an isolated checkout with only step103-generated outputs absent,an updated declared start for the clock,and the same frozen namespaces/settings;retain the original protocol/receipts. Eye access is exactly one raw read after freeze and saved identities;only the frozen profile is computed. Validation recounts its saved sole-read arrays rather than rereading raw input. No new actual-input run or fitted-key attempt is authorized by this recipe.

Saved cohorts:92A m8/m16;94A m12/m16/m20;98A m8/m12/m16/m20;97B m8/m16;96main m8A0/A2;100C3-16. Every complete packet file authenticates against its prior committed manifest. Namespace103000000 contains64m8pilot draws,halfEN/FI,all9books;103100000/103200000main namespaces are unrun. Indel RNG103000000+trial*193. Validation seeds103900000/103900001. All64new packets round-trip;16same-seed replays are exact. Main is gated off by the Eye profile;do not generate main plants on replay.

After fetching origin/main,deliver.py creates the report,folds present pending handoffs,and updates IDEAS/the existing research-map node. It is a one-shot documentation mutation. Run the map builder/tests and staged artifact checker,then run `run.py provenance` to seal input hashes and the ignored bulk manifest. No other clone or step101/102 research output is written.
''')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='late':late()
    else:M.clock('Stage5 documentation before');integrate();report();M.clock('Stage5 documentation checkpoint')
