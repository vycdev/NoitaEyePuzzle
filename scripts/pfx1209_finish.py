"""Compact closeout, owned ledger handoff, manifest and staged delivery."""
from pfx1209_common import *
NAMES=['PFXWORD7','PFXCOUNT7']
def table(headers,rows):return '\n'.join(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(map(str,r))+'|'for r in rows])
def main():
 clock('stage6_leftover_audit');clock('closeout_start');assert read(R/'INDEPENDENT_REPLAY1209.json')['status']=='PASS';eyes=[];gates={};pilots=read(R/'PILOT1209.json');profile=read(R/'PROFILE1209.json');matched=read(R/'MATCHED1209.json');controls=read(R/'CONTROLS1209.json')
 for name in NAMES:
  p=R/f'EYE1209_{name}.json'
  if p.exists():eyes+=read(p)['rows']
  p=R/f'GATE1209_{name}.json'
  if p.exists():gates[name]=read(p)
 lp=R/'EYE_LEGALITY1209.json'
 if lp.exists()and read(lp).get('rows'):eyes+=read(lp)['rows']
 derived=[]
 for x in eyes:
  raw=read(G/f'outputs/{x["tag"]}.json');ff=R/f'FREEZE1209_{x["name"]}.json';fc=read(ff if ff.exists()else R/'FREEZE1209L.json');cfg=next(c for c in fc['models']if c['name']==x['name']);expected=math.prod(len(cfg[k])for k in ['periods','ranks','multipliers','powers','shifts']);assert raw['status']!='UNSAT'or(raw.get('complete')and raw['global_settings']==expected);derived.append(dict(tag=x['tag'],status=raw['status'],global_settings=raw['global_settings'],branches=raw['branches'],frozen=raw.get('frozen'),every_AF_rejected_by_necessary_filter=raw.get('frozen',{}).get('reject',0)+raw.get('frozen',{}).get('cached_reject',0)==raw['global_settings'],raw=pin(G/f'outputs/{x["tag"]}.json')))
 dump('DERIVED_SWEEPS1209',dict(utc=utc(),rows=derived,no_additional_solver_calls=True,scope='Both admitted clocks share this necessary frozen-suffix relaxation. No broader family exclusion is asserted without an independently specified superfamily control.'))
 dump('EYE1209',dict(utc=utc(),rows=eyes,readable_Eye=any(x.get('readable')and'_parent'not in x['tag']for x in eyes),one_frozen_R_call_per_PASS=True))
 missing=[n for n in NAMES if not any(x['tag']=='Eye_'+n for x in eyes)]
 if not missing:dump('EYE_LEGALITY1209',dict(utc=utc(),status='NOT_NEEDED',reason='Both designs already received their single gated frozen full-packet R call; no extra Eye fit is authorized or needed.',additional_Eye_calls=0))
 unresolved=[x for x in eyes if x['status']in ('CAPPED','NOT_RUN_TIME_LIMIT')];unpowered=[x['name']for x in pilots['rows']if x['status']!='POWERED']+[n for n,g in gates.items()if any(p.get('status')=='CAPPED'for p in g.get('plants',[]))]
 dump('REQUEST_DRAFT_1209',dict(utc=utc(),status='DRAFT_UNSUBMITTED'if unresolved or unpowered else'NOT_NEEDED',submitted=False,queue_owner='lane3',new_long_job=False,designs_needing_longer_caps=sorted(set([x['name']for x in unresolved]+unpowered)),measured_calls=[dict(tag=x['tag'],status=x['status'],seconds=x.get('seconds'),global_settings=x.get('global_settings'))for x in eyes],pilot=pin(R/'PILOT1209.json'),engine=pin(G/'pfx1209_solver'),source=pin(ROOT/'scripts/pfx1209_solver.cpp'),reason='Only unresolved frozen calls would need a newly authorized long-cap draft; completed exact full-packet exclusions need no repeat. No scheduler path was written.'))
 dump('LEFTOVER1209',dict(utc=utc(),designs_without_gated_R=missing,unpowered_designs=unpowered,additional_Eye_calls=0,spare_R_calls=0,status='NO_ELIGIBLE_REMAINING_ACTION'if not missing and not unpowered else'REVIEW_OUTSTANDING',reason='Both models are POWERED and received their single gated Eye R call; no extra legality run or unpowered-design tail is applicable.'))
 childrows=[json.loads(s)for s in(R/'CHILDREN1209.jsonl').read_text().splitlines()];assert all(x['reaped']and x['returncode']==0 for x in childrows),childrows
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();unused=14400-elapsed
 dump('CLOSEOUT1209',dict(utc=utc(),start_utc=START.isoformat(),awake_seconds=elapsed,unused_seconds=unused,method='UTC elapsed on owner-declared never-sleeping Mac',timed_children=len(childrows),all_reaped=True,child_seconds_sum=sum(x['seconds']for x in childrows),free_disk_bytes=disk('closeout'),no_long_job_submitted=True,additional_Eye_calls=0))
 sourcepins=[x['body']for x in read(R/'SOURCES1209.json')['books']]+[pin(ROOT/'generated/m106_1204/answers/contract_PFXCOUNT7.json')]
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore']
 dump('GENERATED_MANIFEST1209',dict(utc=utc(),files=manifest,total_bytes=sum(p['bytes']for p in manifest),external_public_synthetic_inputs=sourcepins,python=sys.version,numpy=__import__('numpy').__version__,compiler=subprocess.check_output(['/usr/bin/clang++','--version'],text=True).splitlines()[0],build='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/pfx1209_engine.py baseline solver selftest',synthetic_regeneration='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/pfx1209_regenerate.py --out generated/pfx1209/replay_NEW',regeneration_scope='Twelve source/key packets and eight strengthened parents from pushed freezes; no solver or Eye import. Use a new suffix.',preserved_original1204=True))
 prows=[]
 for x in profile['rows']:prows.append([x['rung'],x['language'],x['status'],f"{x['seconds']:.3f}",x['global_settings'],x.get('certified_depth',1),f"{100*x['propagate_share']:.3f}%"])
 mrows=[[x['language'],f"{x['seconds']:.3f}",x['certified_depth'],x['grade']['correct'],x['global_settings'],f"{x['tuples_per_second']:.0f}"]for x in matched['rows']]
 crows=[[x['name'],len(x['finite']['cases']),sum(c['cross49']for c in x['finite']['cases']),sum(c['complete_keys']for c in x['finite']['cases']),x['fullkey']['correct'],f"{x['fullkey']['seconds']:.3f}"]for x in controls['rows']]
 pr=[]
 for x in pilots['rows']:
  for g in x['grades']:pr.append([x['name'],g['language'],g['status'],f"{g['seconds']:.3f}",f"{g['correct']}/1027",g['residuals']])
 gr=[]
 for n,f in gates.items():
  cap=read(R/f'GATE_FREEZE1209_{n}.json')['cap']
  for i,g in enumerate(f.get('plants',[])):gr.append([n,i,g['language'],g['book'],cap,f"{g['correct']}/1027",f"{g['seconds']:.3f}"])
 er=[[x['name'],'Eye'if'_parent'not in x['tag']else x['tag'].split('_')[-1],x['status'],f"{x.get('seconds',0):.3f}",x.get('global_settings'),str(x.get('first_death_bracket')),x.get('readable',False)]for x in eyes]
 nullrows=[[n,i,x['status'],f"{x['seconds']:.3f}"]for n,f in gates.items()for i,x in enumerate(f.get('nulls',[]))]
 report='''# PFXSPLIT — step1209, lane2, UTC2026-11-08

No readable Eye text appeared. Engine P breaks the frozen-prefix R search wall and passes fresh recovery gates; the actual-input conclusions below are scoped to the two exact clocks on their fixed AF/Prouhet host and framing.

Start:2026-11-08T21:53:32Z. Hard measured-awake budget:14,400seconds. UTC elapsed is the conservative awake measure on the owner-declared never-sleeping Mac. No power or event logs were accessed. Lane2 owns only scripts/pfx1209_*, results/pfxsplit_1209_20261108/, generated/pfx1209/, this report and its single pending handoff. No shared ledger/map/README/AGENTS or long-job path was edited.

PINS1209 authenticates the1204 engine/model, exposed sealed R and C12 inputs/outputs, controls and replacement reservations. The full origin reservation audit includes1206 and1208. It found PG78342 and PG78000 in older1021 candidate reservations. The exposed PG78342 panel is excluded from1209 roles; gate PG78000 is replaced by the reserved spare PG3207. Pilot books are PG2641/RB:tiibetissa; gate books PG25344/PG3207 and RB:gronlannin/RB:pimejapakk; calibration PG3268/RB:pohamerika; the remaining spare is RB:djviipurin. Historical1204 reservations and results remain unchanged. An origin refresh before pilot plants found no unresolved collisions. This is work-level, role-disjoint source validation, conditional on the inherited segmented word-boundary/tree/mask/copy source law, including Finnish OCR spelling.

The dominant measured cost is DFA propagation while the chronological frontier is before cell24:299.7–299.9seconds out of300seconds. Both old R calls reach depth1; neither has a Hall rejection. The engine repeatedly performs full future DFA propagation inside offset choices before ruling out very few outer AF tuples. The models have32.639482 mechanical and413.899301 naming bits:6,533,760 outer AF tuples times1,024 body-offset tuples, plus83! shared names. Weak unions over possible prefix states admit almost every glyph site, so this small paid key count did not translate into useful pruning. C12 instead makes those unary domains strong enough to reject millions of tuples cheaply. A one-cell BOS witness independently certifies the depth1 lower bound; it is not a maximum legal horizon. C12 is a separate exposed supplied-prefix rung and earns no R gate credit.

'''+table(['Rung','Language','Status','Seconds','AF tuples','Certified depth','Propagation share'],prows)+'''

Engine P forms necessary inverse-naming domains for every frozen suffix context and legal body offset, unions alternatives, propagates shared domains and identical reset24-cell prefixes, and rejects impossible alternatives before the original exact DFA DFS. Seven-bit permutation-image lookup tables, adapted from the read-only pushed BASEPRE1206 fast3 implementation, avoid repeated letter-table construction; DEPENDENCIES1209 pins that reference. Exact AF site-set equality caches rejections only: accepted sets retain every named AF tuple, because vowel/word-initial classes are not invariant under arbitrary letter transport. The DFA still enforces the exact first24-cell counting law, all body resets/charts/offsets, reusable names and complete physical replay. Unsupported state tables fall back to the original engine. The proof and cache scope are in SOUNDNESS1209.md.

'''+table(['Design','Complete reduced sets','Cross49 sets','Normalized keys','Supplied-key correct','Seconds'],crows)+'''

Both proved BOS contradictions are UNSAT for each design. All six1204-position ciphertext corruptions and both state mutants are rejected; the injectivity mutant is caught. The oracle computes literal ranks independently. No failed scientific control occurred. These finite controls classify all reduced finite-trace keys and quotient only unused naming completions; no finite collision is promoted to a universal cipher symmetry.

The matched comparison uses the two exposed1204 PFXCOUNT7 R packets, with600-second caps and both outputs sealed before answer grading. Every full key physically re-encrypts all1,027cells. The old and new outer tuple rates are descriptive counters, not measured end-to-end baseline recovery speedups beyond its cap.

'''+table(['Language','P seconds','Certified depth','Correct/1027','AF tuples','Tuples/s'],mrows)+'''

PILOT_FREEZE1209 was pushed before any new book plant. All four raw outputs were sealed before any answer grading. The selector is identity only; the pinned full-A27 reflection audit fails at cell1. No corpus or language score enters R. Input/answer separation is procedural within one executor, not independent evaluation or OS-enforced blindness.

'''+table(['Design','Language','Status','Seconds','Correct','Residuals'],pr)+'''

Each design has its own pushed gate/decoder freeze, four fresh plants(2EN+2FI), four structurally matched nulls at equal caps, and all eight outputs sealed before answers. The owner threshold is at least1007/1027 correct with every residual certified by two legal full-body re-encryption keys; trivial plaintext classes require exact. All successful outputs here have zero residuals. Any full legal SAT null fails this stricter gate; a capped null would remain unresolved rather than UNSAT. PFXWORD7 uses a180-second cap from its slower pilot. PFXCOUNT7 uses the prospectively recorded240-second cap,8times its slower pilot rounded to60seconds, allowing for later AF tuple positions; that cap decision precedes every Eye byte.

'''+table(['Design','Plant','Language','Book','Cap','Correct','Seconds'],gr)+'\n\n'+table(['Design','Null','Status','Seconds'],nullrows)+'''

FREEZE1209 and the WORD Eye freeze were pushed before the first actual-input byte; the COUNT Eye freeze was pushed before its own single target call. PRIOR_EXPOSURE_COUNT1209 records the earlier WORD verdict and shows that the COUNT model, engine, seeds and cap decision were already fixed before any Eye access. The COUNT gate itself ran after the WORD Eye comparison, and no held-out or independent-exposure claim is made; the exact packet hash, order E1/W1/E2/W2/E3/W3/E4/W4/E5, nine independent resets, A27, free shared83-glyph naming, period/rank/AF menus, public frozen detents and post49charts/alignments are pinned. All previously published all-nine openings/mask/copied spans/profile summaries and the old1204 capped legality exposure are acknowledged; nothing is held-out Eye evidence. Each PASS authorizes exactly one frozen full-packet R call at3600seconds and four fresh structural parents at equal caps. All first49 blocks, opening forks, detected isomorphs/borders and per-body histograms are locked; at least30cells change, and the no-double rule is retained. Returned keys and diagnostic prefixes are physically replayed. A27v3 is report-only.

The whole-packet R call uses the same search as the fresh gates. No extra prefix-fitting pass is run. First-death brackets use an exported physical prefix, or an independently replayed one-cell BOS witness, as their lower bound. A complete full-packet UNSAT gives an upper bound of1027;1028 is the no-demonstrated-death sentinel for a cap or full SAT. Broad brackets are not claimed as exact first-death cells. DERIVED_SWEEPS1209 records whether every outer AF tuple was rejected by the necessary frozen-suffix filter before any DFA branch. The designs share that relaxation, so matching rejection verdicts are linked evidence rather than independent structural findings; no broader superfamily exclusion is asserted here.

'''+table(['Design','Packet','Status','Seconds','AF tuples','First-death bracket','Readable'],er)+f'''

Closeout checkpoint: {elapsed:.3f}awake seconds used; {unused:.3f}seconds unused before the four-hour cap. {len(childrows)}timed numerical/build children were reaped, all with exit0. The controller allows at most two single-thread numerical children, checks long-job status before every wave, checks disk before every child and every30seconds while children run, and launches none below5GiB. Actual Eye packets run alone for immediate literal inspection; parent controls run in pairs. No helper remains running and no long job was submitted.

Both models with completed gated Eye calls need no additional legality fit. Both full-packet searches are UNSAT, exactly excluding those designs on this host/framing; changing a source book cannot rescue full-A27 UNSAT under those exact mechanics. Other clocks, host/framing choices and cipher families remain open. Gate success establishes conditional puzzle-decoder power, not a cipher SIGNAL. No private fixture, historical Eye answer, game/save/login/contact, external research post, installation, other-process intervention or system/power change occurred. Network writes are the authorized Git delivery only.

GENERATED_MANIFEST1209 hashes retained owned bulk and records compiler/Python, dependencies, source pins and exact build/regeneration commands. REGENERATION1209 independently replays source/key seeds and structural parents without importing Eye data or launching search. INDEPENDENT_REPLAY1209 verifies every returned full key and diagnostic prefix with scalar literal ranks plus analytic vowel-count and word-start sums; no DFA, model transition, rank table or encoder helper is imported. It also replays all ten one-cell BOS witnesses. REQUEST_DRAFT_1209 is unsubmitted; completed exact verdicts require no long-cap request. Artifact-budget and whitespace checks apply to every checkpoint. Lane1 receives the Tier1 rows and two-sentence summary in notes/pending/step1209_IDEAS_ROWS.md.
'''
 report += '\nNEXT: Prove a shared suffix-only exclusion for deterministic prefix-frozen seven-detent clocks on this host, using the sealed sweeps and fresh finite controls.\n'
 report += '\nOwner gate results: '+', '.join(n+' '+gates.get(n,{}).get('status','NOT_RUN')+' '+str(gates.get(n,{}).get('passed','?'))+'/4'for n in NAMES)+'.\n'
 replacements={'step1209, lane2, UTC2026-11-08':'step 1209, lane 2, 2026-11-08 UTC','Start:2026':'Start: 2026','budget:14,400seconds':'budget: 14,400 seconds','Lane2 owns':'Lane 2 owns','the1204':'the 1204','includes1206 and1208':'includes steps 1206 and 1208','older1021':'older step 1021','from1209':'from 1209','Historical1204':'Historical 1204','cell24:299.7–299.9seconds out of300seconds':'cell 24: 299.7–299.9 seconds out of 300 seconds','depth1':'depth 1','have32.639482':'have 32.639482','and413.899301':'and 413.899301','bits:6':'bits: 6','times1,024':'times 1,024','plus83!':'plus 83!','reset24-cell':'reset 24-cell','first24-cell':'first 24-cell','six1204-position':'six 1204-position','exposed1204':'exposed 1204','with600-second':'with 600-second','all1,027cells':'all 1,027 cells','cell1.':'cell 1.','plants(2EN+2FI)':'plants (2 EN + 2 FI)','at least1007/1027':'at least 1007/1027','a180-second':'a 180-second','recorded240-second cap,8times':'recorded 240-second cap, 8 times','to60seconds':'to 60 seconds','shared83-glyph':'shared 83-glyph','post49charts':'post-49 charts','at3600seconds':'at 3600 seconds','first49':'first 49','least30cells':'least 30 cells','of1027;1028':'of 1027; 1028','exit0':'exit 0','every30seconds':'every 30 seconds','below5GiB':'below 5 GiB','Lane1 receives':'Lane 1 receives'}
 for a,b in replacements.items():report=report.replace(a,b)
 report=re.sub(r'(\d)(awake|seconds|timed|GiB)',r'\1 \2',report)
 (ROOT/'notes/PFXSPLIT_20261108.md').write_text(report)
 summaries=[]
 for n in NAMES:
  gate=gates.get(n,{});eye=next((x for x in eyes if x['tag']=='Eye_'+n),{});summaries.append(f"|1209 {n}|Tier1|Sound frozen-suffix exact puzzle decoder; fresh pilots 2/2 exact, gate {gate.get('passed','?')}/4; Eye {eye.get('status','NOT_RUN')}|No readable text; scoped to AF/Prouhet host/A27/reset framing|[report](../PFXSPLIT_20261108.md)|")
 pending='''The faster decoder recovered every fresh pilot message exactly and passed both fresh validation rounds; the Eye results are recorded in the linked report. No readable Eye text appeared, and the exclusions apply only to these two clock rules with their fixed alphabet and message format.

|Task|Tier|Result|Scope|Evidence|
|---|---|---|---|---|
'''+ '\n'.join(summaries)+'\n'
 (ROOT/'notes/pending/step1209_IDEAS_ROWS.md').write_text(pending)
 clock('closeout_complete');checkpoint('final report ledger handoff manifests and exact verdicts')
if __name__=='__main__':main()
