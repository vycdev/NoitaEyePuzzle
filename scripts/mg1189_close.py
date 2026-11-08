"""Independent literal-key replay, resources, manifests and lane1 handoff."""
from mg1189_run import *

def replay_all():
 returned=[];cells=0;regenerated=[]
 a=read(G/'answers/supplied_control.json');wrong=a['key']|dict(tau=[0]*27)
 bad=replay(a['config'],wrong,a['sigma'],a['plaintext'])
 mismatches=[dict(body=b,cell=t,expected=y,wrong_tau_glyph=x)for b,(rr,ss)in enumerate(zip(bad,a['ciphertext']))for t,(x,y)in enumerate(zip(rr,ss))if x!=y]
 assert mismatches
 write(R/'PROVED_FAULT_REPLAY1189.json',dict(status='PASS',mismatch_cells=len(mismatches),first_mismatch=mismatches[0],proof='With AF coordinates, sigma and source letters fixed, this literal scalar mismatch makes the wrong-tau puzzle UNSAT.'))
 for ip in sorted((G/'inputs').glob('*.json')):
  spec=read(ip)
  if not isinstance(spec,dict)or'config'not in spec or'ct'not in spec:continue
  op=G/'outputs'/ip.name
  if not op.exists():continue
  o=read(op);check(o,spec['config'],spec['ct'])
  for label,w in [('full',o if o.get('status')=='SAT'else None),('prefix',o.get('prefix_witness'))]:
   if w:
    n=sum(map(len,w['plaintext']));cells+=n;returned.append(dict(input=pin(ip),output=pin(op),kind=label,cells=n,independent_reencryption=True))
 for ap in sorted((G/'answers').glob('*.json')):
  a=read(ap);assert replay(a['config'],a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
  if'provenance'in a:
   pt,prov=source_packet(a['language'],a['seed']);key,sig=draw(a['seed'],a['config']);assert(pt,prov,key,sig)==(a['plaintext'],a['provenance'],a['key'],a['sigma'])
  regenerated.append(dict(answer=pin(ap),seed_replay='provenance'in a,full_physical_replay=True))
 write(R/'REPLAY1189.json',dict(status='PASS',returned_keys=len(returned),returned_cells=cells,returned=returned,planted_inputs=regenerated,method='Literal scalar rank computed by direct comparison across83sites; modular source powers/body charts/previous-letter clock evaluated independently of native caches. Every returned full and prefix key checked; no cached native forward tables used.'))
 return returned,cells

def report(res,returned,cells):
 power=read(R/'POWERED1189.json');gate=read(R/'OWNER_GATE1189.json')if(R/'OWNER_GATE1189.json').exists()else dict(status='NOT_RUN_AFTER_WALL')
 death=read(R/'FIRST_DEATH1189.json')if(R/'FIRST_DEATH1189.json').exists()else dict(rows=[],rank=None,verdict='UNKNOWN')
 eye=read(R/'EYE_DECODE1189.json')if(R/'EYE_DECODE1189.json').exists()else read(R/'EYE_NOT_RUN1189.json')if(R/'EYE_NOT_RUN1189.json').exists()else dict(status='NOT_RUN')
 if(R/'ALERT1189.json').exists():eye=dict(status='READABLE_SAT_PENDING_VERIFICATION',alert=pin(R/'ALERT1189.json'))
 bits=read(R/'DECODER_FREEZE1189.json')['paid_bits'];now=dt.datetime.now(dt.timezone.utc)
 lines=['# M1GATE — step1189, lane3','', 'No A27v3-readable Eye text appeared.'if not(R/'ALERT1189.json').exists()else'An A27v3-readable Eye SAT appeared; stopped for verification.','',f'Started {START.isoformat()}; report {now.isoformat()}; charged awake {(now-START).total_seconds()/60:.3f} minutes of210. The loop restart resumed the original window. One numerical worker, one library thread, 6 GiB per monitored child; the long job was read only through its status command.','',f'M1-3 is a second profile-compatible member selected for decodability on exposed synthetic plants, independently of any new Eye outcome. It is a subset of M1-6. Its paid key is **{bits["total_bits"]:.12f} bits = {bits["AF_bits"]:.12f} AF + {bits["tau_bits"]:.12f} tau**, with3^27={bits["tau_choices"]} numeric tau choices; no 3! quotient. The inherited canonical rank/shared-shift quotient and exact alias certificate are retained.','', 'The cached native engine and full-first wrapper are unchanged. Stage 0 passes 12 r=3 reduced exhaustive solution-set comparisons, two reset-fault boundary checks and an injectivity fault, 1,027/1,027 supplied-key replay, and the requested wrong-tau proved fault. The source is the 1183 segmented word-boundary suffix law, using PG98 (A Tale of Two Cities) and PG13580 (Helsinkiin), disjoint from committed 1183/1186 source metadata. One book per language limits transfer. The SOURCES receipt inherited a historical-use sentence about 1186 books 1400/11940; its actual selected book records are98/13580.','', 'The solver sees ciphertext only at R. Source answers, solver inputs and selected outputs occupy separate procedural files under one executor; there is no independent evaluator or OS-enforced blindness. Every batch output is sealed before grading. Nulls preserve each body’s first 49 glyphs and full histogram, shuffling only its tail under the frozen seed.','', '## Fresh R ladder','', '|Case|Status|Correct/1027|Seconds|','|---|---|---:|---:|']
 for i,g in enumerate(power['grades']):lines.append(f'|{"plant"if i<2 else"null"}{i%2}|{g["status"]}|{g.get("correct","—")}|{g.get("seconds",0):.3f}|')
 lines +=['',f'POWERED1189: **{power["status"]}**. Both plants need ≥1,007 correct plus certified equivalence; both nulls must be UNSAT. Owner R gate: **{gate["status"]}**.']
 if'grades'in gate:
  lines+=['','|Gate case|Status|Correct/1027|Seconds|','|---|---|---:|---:|']
  for i,g in enumerate(gate['grades']):lines.append(f'|{"plant"if i<4 else"null"}{i%4}|{g["status"]}|{g.get("correct","—")}|{g.get("seconds",0):.3f}|')
 lines+=['',f'Eye recovery decode: **{eye["status"]}**. '+('Exactly one 600-second full-first call; any UNSAT boundary localization spends the remaining same cap.'if'one_full_first_call'in eye else'No ciphertext-only recovery is authorized after a failed gate. The separately frozen leftover tests ask prefix legality only.'),'','## Exact first-death comparison','','A cell is the one-based body-major failed position. Censored intervals give all feasible remaining death cells, including 1,028 for full survival when not excluded. A 240-second control probe chooses the frozen fallback; it is separate from the equal-cap ranking.','', '|Input|Cap seconds|Status|Death interval|Solved prefix|','|---|---:|---|---|---:|']
 for x in death['rows']:lines.append(f'|{x["label"]}|{x["cap"]}|{x["status"]}|{x["interval"]}|{x["solved_horizon"]}|')
 lines+=['',f'Rank: {json.dumps(death.get("rank"))}. Verdict: **{death["verdict"]}**. An unresolved boundary remains UNKNOWN, with no exclusion or recovery credit. The 1186 record froze exact body-major ranking but provided no numerical SURVIVAL_EXCESS threshold; 1189 explicitly froze the descriptive all-controls rule before Eye access. It cannot promote censored results.']
 if(R/'MENU1189.json').exists():
  menu=read(R/'MENU1189.json');fc=read(R/'PREFILTER_COUNTS1189.json');rates=read(R/'MENU_RATE1189.json')
  lines+=['','## M1-6 C12 fallback menu','','The full first 12 letters of every body match the 1186 C12 gate, rather than the shorter 1179 consumer projections. Its existing 4/4 owner-gate pass is inherited; no R-gate credit is claimed. FREEZE1189M was pushed before the first Eye byte, including before the always-run prefix work. The sound prefilter relaxes globalAF choices and retains only necessary phase-coincidence constraints. All 4 true gate cribs survive, 2 proved reset faults reject, and 24 fresh supplied-key support controls survive.','',f'Banks: 1,024 forms + 1,240 LEGACY = {sum(menu["counts"]["real"].values())} real entries and equal-count decoys. Counts: {json.dumps(menu["counts"])}. MENU_EXCESS: **{menu["MENU_EXCESS"]}**. First-death fallback ran first; then 8 real and 8 decoy 30-second full-engine timing probes, followed by measured-rate paired sizing. Estimated pair rate {rates["estimated_pair_seconds"]:.3f}s; target {rates["target_paired_prefix"]}. All admitted calls retain equal 30-second caps.','',f'Cell 3 and whole-prefilter counts: {json.dumps(fc["banks"])}. A cell 3 revival permits differing previous-letter tau; other constraints may still reject the entry. CAPPED/UNRUN survivors remain unknown. MENU_EXCESS needs ≥4 more real SATs and both full banks complete, per 1179; it is a descriptive menu label.']
 if(R/'SCALING_PILOTS1189.json').exists():lines+=['','Scaling exposed pilots (not fresh gate evidence): '+json.dumps([{k:v for k,v in x.items()if k in ('r','status','reason','grades')}for x in read(R/'SCALING_PILOTS1189.json')['rows']])]
 lines+=['','## Verification and scope','',f'Independent physical replay passes **{len(returned)} returned full/prefix keys / {cells:,}cells**. Resource receipts cover {res["monitored_children"]} children, all reaped, peak RSS {res["peak_rss_bytes"]/1024**2:.2f} MiB. No helper remains running. All generated data/temp/cache writes are repository-local; only owned task files are committed. The final generated manifest supplies SHA-256 and size for each bulk file, dependencies and regeneration commands.','', 'No shared ledger/map/README/AGENTS edits, other-lane output access, private-fixture reads/hashes/searches, game/account/login data, external posting/contact, global installs, unrelated-process operations, system/power settings or event logs. The puzzle remains unsolved; capped searches are UNKNOWN within the stated finite family.','', 'Receipts: [pins](../results/m1gate_1189_20261108/PINS1189.json), [freeze](../results/m1gate_1189_20261108/FREEZE1189.json), [ladder](../results/m1gate_1189_20261108/POWERED1189.json), [first death](../results/m1gate_1189_20261108/FIRST_DEATH1189.json), [replay](../results/m1gate_1189_20261108/REPLAY1189.json).','', 'NEXT: Build and validate an incremental M1 prefix-frontier solver on synthetic controls.']
 (ROOT/'notes/M1GATE_20261108.md').write_text('\n'.join(lines)+'\n')
 handoff=['# Step1189 Tier1 rows','','M1-3 was frozen as a second profile-compatible member and tested on fresh ciphertext-only plants with matched nulls. The owner gate and Eye recovery scope follow the frozen results; capped first-death searches remain UNKNOWN.','', '|ID|Hypothesis / expected observation|Test|Result|Numerical line|','|---|---|---|---|---|',f'|1189-R|M1-3can recover fresh R plants with hidden naming/tau|2plants+2matchednulls600seach; sealed outputs|{power["status"]}|'+str([(g['status'],g.get('correct'),g.get('seconds'))for g in power['grades']])+'|',f'|1189-GATE|Fresh R recovery authorizes one Eye decode|3/4≥1007plus legal equivalence; allnullscomplete/noA27v3|{gate["status"]}|Eye:{eye["status"]}|',f'|1189-DEATH|Eye prefix survives farther than frozen controls|Equal-cap exact body-major frontier|{death["verdict"]}|Rank:{json.dumps(death.get("rank"))}|']
 if(R/'MENU1189.json').exists():
  m=read(R/'MENU1189.json');handoff.append(f'|1189-MENU|One-letter memory revives1179forms|M1-6C12soundfilter+paired30scalls|{m["MENU_EXCESS"]}|{json.dumps(m["counts"])}|')
 (ROOT/'notes/pending/step1189_IDEAS_ROWS.md').write_text('\n'.join(handoff)+'\n')
 return dict(power=power['status'],gate=gate['status'],Eye=eye['status'],first_death=death['verdict'])

def main():
 clock('stage4_before');returned,cells=replay_all();monitors=[]
 from mg1189_regenerate import main as regenerate
 regenerate()
 write(R/'SCOPE1189.json',dict(writes='Owned mg1189 scripts, results/m1gate_1189_20261108, generated/mg1189, report and one pending handoff only.',initial_discovery='The first filename-only rg --files discovery included notes/results/scripts with1179/1186 filename globs. This was broader than the exact-path preference; subsequent content reads were exact task allowlists. No scratch search or protected/private fixture content/hash access occurred.',other_lanes='No LPFRONT mf1188 or MARATHON103 m103_1187 outputs read or written.',longjob='Only ~/eyeloop/longjob_runner.sh status; no job files or submissions.',packages_installed=False,shared_files_edited=False))
 for p in sorted((G/'logs').glob('*.monitor.json')):
  x=read(p);assert x['reaped']and x['peak_rss_bytes']<=6*1024**3
  monitors.append(dict(receipt=pin(p),reason=x['reason'],seconds=x['seconds'],peak_rss_bytes=x['peak_rss_bytes'],reaped=True))
 res=dict(numerical_workers=1,library_threads=1,memory_per_child=6*1024**3,monitored_children=len(monitors),all_monitored_reaped=True,peak_rss_bytes=max(x['peak_rss_bytes']for x in monitors),rows=monitors)
 write(R/'RESOURCES1189.json',res)
 f=read(R/'FREEZE1189.json');assert pin(G/'mg1189_solver')==f['engine']
 for p in f['code']:assert pin(ROOT/p['path'])==p,('FREEZE_DRIFT',p['path'])
 for p in f['inherited_pins']:assert pin(ROOT/p['path'])==p,('INHERITED_DRIFT',p['path'])
 write(R/'REGENERATE1189.json',dict(commands=['PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/mg1189_run.py stage0','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/mg1189_run.py ladder','Conditional PASS: mg1189_run.py gate; conditional WALL: mg1189_menu.py prepare','mg1189_post.py freeze; mg1189_post.py run; conditional WALL: mg1189_menu.py run','mg1189_scale.py; mg1189_close.py'],note='Use a fresh owned output root/start window for a full historical rerun. Existing scientific receipts and outputs are intentionally not overwritten. Source packet and key seed regeneration is verified by REPLAY1189; timing/log bytes are historical.',dependencies=dict(python=sys.version,numpy='in supplied venv',compiler='Apple clang C++17',packages_installed=False),seeds=pin(R/'RESERVATIONS1189.json')))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1189.json',dict(files=files,total_bytes=sum(x['bytes']for x in files),bulk_ignored=True,regeneration=pin(R/'REGENERATE1189.json'),verified_regeneration=pin(R/'INPUT_REGENERATION1189.json'),exact_regeneration_command='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/mg1189_regenerate.py',engine_build='clang++ -std=c++17 -O3 scripts/cd1186_solver.cpp -o generated/mg1189/regenerated/mg1189_solver'))
 summary=report(res,returned,cells);clock('stage4_verified',summary=summary)
 write(R/'FINISH1189.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),summary=summary,all_monitored_reaped=True,report=pin(ROOT/'notes/M1GATE_20261108.md'),handoff=pin(ROOT/'notes/pending/step1189_IDEAS_ROWS.md')))
 checkpoint('stage4 independent replay resources manifest report and lane1 handoff')

if __name__=='__main__':main()
