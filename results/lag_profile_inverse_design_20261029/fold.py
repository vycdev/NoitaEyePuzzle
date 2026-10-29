"""Lane1 documentation fold. Preserve every handoff nonheading content line."""
from common import *
import re
import subprocess

NEXT='Derive a source-state-augmented first-moment model for the exact TC+BE(3) law and validate its pooled profile analytically before another inverse-design search.'
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
def relocate(s):return re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',s)
def rowcount(s):
    lines=s.splitlines();total=0
    def sep(x):return bool(re.match(r'^\|\s*[-:]+',x))
    for i,line in enumerate(lines):
        if line.startswith('|') and not sep(line) and not(i+1<len(lines) and sep(lines[i+1])):total+=1
        elif re.match(r'^Tier\s*1\s*\|',line):total+=1
    return total
def main():
    clock('before_stage4_ledger_fold')
    original=json.loads((OUT/'LEDGER_FOLD.json').read_text()) if (OUT/'LEDGER_FOLD.json').exists() else dict(handoffs=[],prior_step122_handoffs=40,prior_step122_rows=111)
    files=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
    blocks=[];reports=[];new=[];blocked=[]
    for path in files:
        match=re.search(r'step(\d+)',path.name)
        if match and int(match[1])==156:
            blocked.append(dict(path=str(path.relative_to(ROOT)),reason='Task forbids reading step156 outputs; left untouched.'))
            continue
        raw=path.read_bytes();text=raw.decode();step=int(match[1]) if match else path.stem
        assert step not in [x['step'] for x in original['handoffs']]
        text=relocate(text)
        # Only metadata discovery is used when the handoff lacks a report link.
        candidates=re.findall(r'notes/([A-Za-z0-9_]+\.md)',text)+re.findall(r'\]\(([^)]+\.md)\)',text)
        rps=list(dict.fromkeys((ROOT/'notes'/x).resolve() for x in candidates if (ROOT/'notes'/x).resolve().is_file()))
        source_commit=git('log','-1','--diff-filter=A','--format=%H','--',str(path.relative_to(ROOT)))
        if not rps:
            names=git('show','--name-only','--format=',source_commit).splitlines()
            rps=[ROOT/x for x in names if re.match(r'^notes/[^/]+\.md$',x) and x!='notes/IDEAS.md']
        assert rps,(step,'missing source report')
        body=re.sub(r'^#.*\n','',text,count=1).strip() if text.startswith('#') else text.strip()
        blocks.append(f'### Step {step} handoff\n\n{body}\n\nSource report: '+', '.join(f'[{p.name}]({p.name})' for p in rps)+'.')
        reports.extend(rps);new.append(dict(step=step,path=str(path.relative_to(ROOT)),
              sha256=hashlib.sha256(raw).hexdigest(),research_rows=rowcount(text),
              source_commit=source_commit,nonheading_lines=[line for line in text.splitlines() if line.strip() and not line.startswith('#')]))
    handoffs=original['handoffs']+[{k:v for k,v in x.items() if k!='nonheading_lines'} for x in new]
    count=len(handoffs);rows=sum(x['research_rows'] for x in handoffs)
    daily=[
      'On October 29, 2026, the inverse-design check reproduced two saved deck calculations and the full earlier analytic result exactly.',
      'Its simple five-parameter model could not keep enough returns in the middle while reducing them sufficiently at later positions.',
      'The model also failed to reproduce the known two-group deck control, so this is a limit of the method and does not rule out that cipher.',
      f'We folded {count} new lane handoffs containing {rows} research rows, retaining their incomplete checks, stops and qualified findings.',
      'No readable Eye text appeared, and the next useful calculation must include the later source edits before trying inverse design again.'
    ]
    path=ROOT/'notes/IDEAS.md';ledger=path.read_text();pos=ledger.find('\n## ')
    assert pos>=0;ledger='\n'.join(daily)+'\n'+ledger[pos:]
    own='''## Inverse return-lag design — October 29, 2026

Owner/orchestrator step158/lane1, synthetic Tier1. [Report](LAG_PROFILE_INVERSE_DESIGN_20261029.md), [freeze](../results/lag_profile_inverse_design_20261029/FROZEN.json), [interval certificate](../results/lag_profile_inverse_design_20261029/INTERVAL_CERTIFICATE.json). No Eye array read/hash/fit or step156/Q4 output access; no cipher SIGNAL, Tier2 promotion or owner recovery-gate credit.

| Date / tier / ID | Hypothesis and expected observation | Test | Result | Limits |
| --- | --- | --- | --- | --- |
|2026-10-29 / Tier1 / LPI158-replay|The published first-moment implementation reproduces its saved predictions.|Original analytic.main plus uniform16/tc16 shared cells; independent83-state recursion.|NOTHING / PASS:full ANALYTIC object and2/2 five-bin predictions exact.|No historical outputs overwritten; local list/array adapter error corrected before comparison.|
|2026-10-29 / Tier1 / LPI158-grid|A two-class/fork/refractory moment law reaches all five lag envelopes at S2 in50..84.|Freeze5 parameters;37,282,501 spectral/support combinations; reader overlap continuous.|UNCLEAR / EMPTY finite grid:395,519 first-four survivors,late minimum.026207 exceeds.023627 upper;outward interval verification passes.|Annealed single-fork reduction only;not a continuum or TC-family exclusion;negative-roundoff boundary subset distinguished in report.|
|2026-10-29 / Tier1 / LPI158-control|The same inverse reduction must contain known TC+BE3 parameters.|Same grid against exact pooled121 counts; six matrix checks,144 independent affine LP cases.|UNCLEAR / UNRELIABLE:control region empty,17–32 binds;matrix max error5.21e-16.|Missing later differing letters/source state and fixed-key reuse;cannot select a physical encoder or claim support inference.|
|2026-10-29 / Tier1 / LPI158-gate|A reliable feasible point should separate in32+32 pilot,then128-cardv4 screen.|Binding stage2 gate.|NOT_RUN:0pilot/0screen/0confirmation packets;no readable text.|No F_early/F_late/slope/D66/JOINT/structure or hit counts;no shape lead;stop respected.|

NEXT: '''+NEXT+'\n\n'
    if 'LPI158-replay' not in ledger:
        p=ledger.index('\n## ')+1;ledger=ledger[:p]+own+ledger[p:]
    if blocks:
        heading='## Lane handoffs folded during step158 — October 29, 2026\n\n'
        if heading in ledger:
            p=ledger.index(heading)+len(heading);ledger=ledger[:p]+'\n\n'.join(blocks)+'\n\n'+ledger[p:]
        else:
            p=ledger.index('## Flat return-rate theory')
            ledger=ledger[:p]+heading+'Documentation only; original stops and qualifiers retained.\n\n'+'\n\n'.join(blocks)+'\n\n'+ledger[p:]
    for record in new:
        assert all(line in ledger for line in record['nonheading_lines']),record['path']
    path.write_text(ledger)
    summary=(f'Step158: first-moment replay exact; frozen five-parameter inverse grid empty, late minimum .026207 versus .023627 upper. '
             f'Mandatory TC+BE3 control also empty: method UNRELIABLE, no pilot/screen/confirmation or cipher exclusion. '
             f'Folded {count} new handoffs/{rows} rows (cumulative {40+count}/{111+rows}), preserving incomplete prerequisites and qualifiers; no readable text.')
    path=ROOT/'data/research-map.json';data=json.loads(path.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    if new or not any(h.get('summary')==summary for h in data['history']):
        node['observed']+=' '+summary;data['history'].insert(0,dict(date='2026-10-29',summary=summary))
    node['next']=NEXT+' No Eye-key fitting or support-domain pruning is authorized by this reduction.'
    reports.append(ROOT/'notes/LAG_PROFILE_INVERSE_DESIGN_20261029.md')
    for report in reports:
        rel=str(report.relative_to(ROOT))
        if not any(e['path']==rel for e in node['evidence']):node['evidence'].append(dict(path=rel,label='Step158 synthetic inverse-design/fold receipt'))
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** The [inverse lag-profile study](notes/LAG_PROFILE_INVERSE_DESIGN_20261029.md) reproduced the earlier analytic predictions exactly, then found no feasible point in its frozen five-parameter grid. Its late returns stay too high when the first four bins fit. The known TC+BE(3) control also fails, so this reduction is unreliable and excludes no cipher family; the pilot and screen were not run.

Lane1 folded {count} new handoffs containing {rows} research rows into the [idea ledger](notes/IDEAS.md), for a cumulative {40+count} handoffs/{111+rows} rows across steps122 and158. Their incomplete prechecks, stops and qualified findings remain explicit. The [research map](research-map.html) links the evidence. The owner's [98% plus certified-equivalence recovery gate](AGENTS.md) is unchanged and has not been passed.

Next proposed task: {NEXT[0].lower()+NEXT[1:]}

The [earlier flat-return study](notes/FLAT_HAZARD_THEORY_20261029.md) remains unchanged:133/157 simulations passed its strict all-bin rule and24 failed. Historical corrections and receipts remain in the ledger, map and [frozen report](REPORT.md). Generated bulk is ignored with reproduction manifests. No external research post was made.

Build the map with `python scripts/build_research_map.py` and check it with `node tests/test_research_map.cjs`.
''')
    for record in new:(ROOT/record['path']).unlink()
    save('LEDGER_FOLD.json',dict(handoffs=handoffs,new_handoffs=count,new_research_rows=rows,
         cumulative_handoffs=40+count,cumulative_research_rows=111+rows,
         latest_snapshot_added=[r['step'] for r in new],blocked=blocked,
         all_original_nonheading_lines_preserved=True,scope='Documentation fold only; linked experiment/Eye outputs not opened.'))
    print(json.dumps(dict(folded=count,rows=rows,added=[r['step'] for r in new],blocked=blocked)),flush=True)
    clock('stage4_ledger_checkpoint')

if __name__=='__main__':main()
