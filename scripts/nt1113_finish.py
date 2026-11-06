"""Independent puzzle replay, bounded manifests and owned-path closeout."""
from nt1113_sources import *
def literal_call(m,packet,inv,pt,label):
 data=[' '.join(map(str,[m['n'],m['A'],len(packet)]))]+[' '.join(map(str,u))for u in m['actions']]+[' '.join(map(str,inv))]
 for c,p in zip(packet,pt):data+=[' '.join(map(str,[len(c),*c])),' '.join(map(str,p))]
 text='\n'.join(data)+'\n';q=subprocess.run([str(G/'literal')],input=text,text=True,capture_output=True,check=True)
 assert int(q.stdout)==sum(map(len,packet));return dict(label=label,characters=int(q.stdout),input_sha256=hashlib.sha256(text.encode()).hexdigest())
def independent():
 clock('stage5_independent_before');rows=[];seen=set();selection_checks=0
 lm=np.memmap(G/'tables/selector27.bin',dtype='<f8',mode='r');offset={};count=0
 for order in range(1,6):offset[order]=count;count+=27**order
 def independent_score(pt):
  z=0.
  for body in pt:
   ctx=0
   for t,r in enumerate(body):z+=float(lm[offset[min(t+1,5)]+ctx*27+r]);ctx=(ctx*27+r)%27**4
  return z
 for inp in sorted((G/'inputs').glob('*.txt')):
  out=G/'outputs'/f'{inp.stem}.json'
  if not out.exists():continue
  if inp.stem.startswith('nt1113_comparison'):
   assert not read(out)['top'];continue
  vals=list(map(int,inp.read_text().split()));it=iter(vals);n,A,nb,cap,look,language,topk,allflag,probes,seed,supplied,truth=[next(it)for _ in range(12)]
  actions=[[next(it)for _ in range(n)]for _ in range(2)];packet=[]
  for _ in range(nb):packet.append([next(it)for _ in range(next(it))])
  m=dict(n=n,A=A,bank=list(range(A)),actions=actions);output=read(out)
  candidates=[(r['inverse_naming'],r['plaintext'])for r in output['top']]+[(inv,literal_decrypt(m,packet,inv))for inv in output['all_namings']]
  if language:
   for r in output['top']:assert abs(r['score']-independent_score(r['plaintext']))<1e-9
   if output['all_namings']:
    ranked=sorted([(inv,literal_decrypt(m,packet,inv))for inv in output['all_namings']],key=lambda r:(-independent_score(r[1]),r[1],r[0]))
    assert [inv for inv,pt in ranked[:len(output['top'])]]==[r['inverse_naming']for r in output['top']];selection_checks+=1
  for k,(inv,pt)in enumerate(candidates):
   key=json.dumps([actions,packet,inv]);digest=hashlib.sha256(key.encode()).hexdigest()
   if digest in seen:continue
   seen.add(digest);assert pt is not None;rows.append(literal_call(m,packet,inv,pt,inp.stem+':'+str(k)))
 seal=read(R/'PILOT_INPUT_SEAL1113.json');replay=[]
 for c in seal['rows']:
  x=read(ROOT/c['answer']['path']);m=x['model'];assert m['name']==c['member'];rebuilt=natural_windows(m,c['seed'],c['book'])
  assert rebuilt==x,'NATURAL_SEED_REPLAY'
  child,cert=strict_null(x['ciphertext'],c['null_seed']);assert child==read(ROOT/c['null']['path'])['ciphertext'];assert (json.dumps(cert,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()==(ROOT/c['null_certificate']['path']).read_bytes()
  rows.append(literal_call(m,x['ciphertext'],inverse(x['naming']),x['plaintext'],'true_plant'+str(c['case'])))
  replay.append(dict(case=c['case'],book=c['book'],seed=c['seed'],source_offsets=x['source']['offsets'],plant_exact=True,naming_exact=True,null_seed=c['null_seed'],null_changes=cert['changes'],null_exact=True,rejections_exact=True,source_windows_continuous=True))
 assert selection_checks==16
 write(G/'independent_rows.json',rows);write(R/'INDEPENDENT_RECHECK1113.json',dict(status='PASS',separate_literal_cpp=pin(ROOT/'scripts/nt1113_literal.cpp'),namings=len(rows),characters=sum(r['characters']for r in rows),detail=pin(G/'independent_rows.json'),zero_disagreements=True,all_reported_namings=True,plant_witnesses=4,independent_selector_top_sets=selection_checks,selector_score_check=True,Eye_reads=0));write(R/'SEED_REPLAY1113.json',dict(status='PASS',rows=replay))
 clock('stage5_independent_complete',namings=len(rows),characters=sum(r['characters']for r in rows))
def disposition(stage):
 pilot=read(R/'PILOT1113.json');assert pilot['status']=='NAMETREE_WALL'
 clock(f'stage{stage}_before')
 if stage==3:write(R/'EYE_CENSUS_DISPOSITION1113.json',dict(status='NOT_AUTHORIZED',reason='Stage2 did not end POWERED_AND_PRICED;0successful complete plants, capped searches and nonqualifying natural49framing. NoFREEZE1113, Eye packet read/hash, Eye-parent null generation or Eye census.',Eye_reads=0,Eye_hashes=0,Eye_census_calls=0,EMPTY_verdicts=0))
 else:write(R/'OWNER_GATE_DISPOSITION1113.json',dict(status='NOT_REACHED',reason='No authorized Eye census or Eye-legal member list; Stage2NAMETREE_WALL. Gate and decode sweep prerequisites fail.',gate_plants=0,gate_nulls=0,Eye_decode_calls=0,owner_gate='98%plusproven-equivalence unchanged',readable_Eye_text=False))
 clock(f'stage{stage}_complete');checkpoint(f'stage{stage} prerequisite disposition no Eye access')
def manifest():
 # Do not hash this mutable manifest or administrative clock/log files into itself.
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not any(v in p.parts for v in ['cache','tmp'])and p.suffix not in ['.log']and p.name!='.gitignore':files.append(pin(p))
 write(R/'GENERATED_MANIFEST1113.json',dict(files=files,owned_scripts=[pin(p)for p in sorted((ROOT/'scripts').glob('nt1113_*'))if p.is_file()],runtime=dict(python=sys.version,numpy=np.__version__,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],worker_threads=1),report=pin(ROOT/'notes/NAMETREE_20261106.md'),regeneration=['PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_stage0.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_stage1.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_sources.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_natural_probe.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_opening_hunt.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_stage2.py seal','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_stage2.py run','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_source_retry.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_source_metadata.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_compact.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/nt1113_finish.py independent'],dependencies='Python3.12,numpy,clang++17;one serial worker and one numerical thread; no installations. Stage0 freshness/catalogue is a historical snapshot and will see later reservations on rerun. Plant/naming/null generation replays from pinned local public sources and seeds.',scope='Only owned generated/nt1113 files, exact allowlisted historical inputs; never Eye, scratch, protected outputs or other clones writes.'))
def report():
 p=read(R/'PILOT1113.json');seal=read(R/'PILOT_INPUT_SEAL1113.json');hunt=read(R/'NATURAL_SOURCE_FEASIBILITY1113.json');ind=read(R/'INDEPENDENT_RECHECK1113.json');elapsed=clock('stage5_report_before')
 plants=p['plants'];nulls=p['nulls'];calls=plants+[q for r in nulls for q in r['calls']]
 assert not any(r['readable']for r in calls),'READABLE_SYNTHETIC_OUTPUT_REQUIRES_EXPLICIT_REPORT'
 lines=['# NAMETREE — step 1113','',
 'No readable decoded text appeared. **NAMETREE_WALL:** the complete search passes all finite controls, but the bounded pilot yields no complete naming. Every cap remains UNKNOWN and excludes no Marathon 90 member. No Eye read, hash, census, owner gate or decode sweep occurs.','',
 f'Start **2026-11-06T08:04:26Z**; maximum 12,600 measured awake seconds. Report at {elapsed:.3f} seconds on this nonsleeping Mac. Production uses one serial worker and one numerical thread; engineering uses at most two workers. Every stage has a pushed checkpoint. Persistent task files use owned paths; bulk, temporary files and caches use generated/nt1113.','',
 '## Model, algorithm and soundness','',
 'All 122 MEMBERS1109 literal members are unchanged. Within a member, all bodies reset to one injective 83-card glyph naming. The emitted glyph has a unique physical rank; it must be below 27, and its rank parity chooses the next permutation. Naming is the only hidden key. The selector table is unchanged, SHA256 5d1340fbcfc43f6406136809f4f3dd4edbe33a2b9d649a3ba95ffe1dfb55426a. The report-only A27 v3 rule remains cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69.','',
 'NAMETREE branches exhaustively on the first unresolved glyph in local-clock/body order. After every assignment, all nine bodies advance through their known glyphs. Lookahead intersects unoccupied-site domains at every occurrence with a determined deck. When all possible ranks of an unresolved glyph have one parity, its action is determined, so lookahead continues without choosing its site. It iterates to a fixed point and checks an all-different matching over every unassigned glyph. An empty domain or matching deficit rejects the node. Language only orders children and selects among complete legal namings; no language score prunes.','',
 'These are necessary constraints: a legal completion must put each glyph in each applicable read-bank image and must supply an injective matching. A determined parity fixes the action independently of the unresolved rank. Therefore propagation cannot remove a legal completion. DFS partitions the surviving sites into disjoint exhaustive children. Every complete leaf is literally decoded; unused glyph sites have a factorial number of irrelevant completions, represented canonically. See SOUNDNESS1113.md. Caps never produce EMPTY verdicts.','',
 '## Required controls','',
 'All 16 original NAMEBEAM1112 reduced cases enumerate all 5,040 namings and agree on the entire legal naming set. Lookahead-off, language-off mutants reproduce all 1112 full-naming counts. Four full-size supplied namings retain all 4,108 characters. Four impossible consecutive-repeat faults are proved before calls from disjoint read-bank/action images, and all four return exactly EMPTY. There are zero control disagreements and zero control repairs.','',
 'Knuth estimates are validated first on all 16 reduced trees with 20,000 uniform probes each. Exact node and canonical-leaf counts agree with estimates within the predeclared maximum of six standard errors or 5%. Every pilot call then uses 2,000 probes. Knuth estimates are descriptive estimates, not legality certificates.','',
 '## Opening artifact and source limitation','',
 'The 1112 artifact was real. Its union-find builder draws unrelated windows when sharing geometry changes at clocks 2, 5, 9, 20, 24, 28, 32, 36 and 49. Body 1 receives two separately selected four-character windows at clocks 24–27 and 32–35. These joins can create non-prose character sequences even though every fragment comes from prose; no random characters were injected.','',
 f'The repaired fail-closed audit checks {read(R/"RESERVATIONS1113.json")["audit"]["observations"]:,} allowlisted metadata observations over steps 1004 and 1006–1113, asserting the filename allowlist before each content batch. Missing and excluded descriptors are listed in RESERVATIONS1113.json. It reserves 181 IDs before new source reads. The source-only feasibility hunt considers 39 predeclared prose titles: 29 text books supply 6,969 window/member pairs, and ten entries are confirmed Sound-only catalogue records after their text URLs return 404. It finds zero exact 49-mask pairs for the three distinct seeded pilot members. This finite scan is restricted to word-boundary windows with three distinct next characters at the 24-character fork; it proves nothing about all natural language.','',
 'The diagnostic cohort uses nine continuous prose windows per plant, all 36 exact reset forks, and no artificial joins anywhere. It does **not** preserve the historical first-49 equality mask. That departure is sealed before search and prevents qualifying POWERED credit, regardless of outcomes. The requested natural-opening cohort with unchanged full framing is therefore not established. No weaker cohort is presented as a valid owner-gate calibration.','',
 f'Books are {[c["book"]for c in seal["rows"]]}. One book supplies two independently seeded plants, a disclosed source dependence. Original titles without a complete natural fork tree are replaced in the predeclared source order before any naming search. Normalization removes punctuation and case; starts are word boundaries, while body ends may cut words. All four planted source texts pass A27 v3.','',
 '## Sealed tree-size pilot','',
 'Plant seeds 1113200000–3 and strict-null seeds 1113250000–3 are pushed before search. Plants expose their true members. Every strict synthetic-parent null is searched across all 15 or 16 retained members of its family. The nulls preserve their actual parent first 49 cells literally, every reset fork, histograms, no adjacent repeats, detected spans and borders. They change 785, 771, 793 and 779 cells. They cannot preserve a historical mask absent from their parents.','',
 '|Plant|Member|Visited nodes|Observed leaves|Knuth mean nodes|Standard error|Beam 4096 truth drop: depth / pool rank|',
 '|---:|---|---:|---:|---:|---:|---|']
 for r in plants:
  d=r['beam4096']['drop'];lines.append(f'|{r["case"]}|{r["member"]}|{r["nodes"]:,}|{r["complete_leaves"]}|{r["estimated_nodes"]:.4g}|{r["estimated_nodes_se"]:.4g}|{d["depth"] if d else "survives"} / {d["true_rank_in_pool"] if d else "—"}|')
 lines+=['',
 'Every planted true naming is separately certified legal by physical decryption and exact re-encryption. Thus each plant has at least one legal naming, even though the search returns none. **Total plant and null legal-naming counts remain unknown.** No probe reaches a complete leaf; its zero leaf estimate and zero empirical standard error supply no useful bound. Node estimates also have very large variance and are not certified tree sizes.','',
 '|Null|Family calls|Visited nodes|Observed leaves|Knuth node mean range|',
 '|---:|---:|---:|---:|---|']
 for r in nulls:
  cc=r['calls'];lines.append(f'|{r["case"]}|{len(cc)}|{sum(q["nodes"]for q in cc):,}|{sum(q["complete_leaves"]for q in cc)}|{min(q["estimated_nodes"]for q in cc):.4g}–{max(q["estimated_nodes"]for q in cc):.4g}|')
 lines+=['',
 f'**POWERED={p["POWERED"]}; PRICED={p["PRICED"]}.** Complete selected plants meeting 98% plus certified equivalence: {p["plants_success"]}/4. Completed empty or unreadable null searches: {p["nulls_pass"]}/4. No null returns readable text, but caps provide no readability discrimination. The diagnostic forecast for 122 members on two workers is {p["forecast_122_members_2_workers_seconds"]:.5g} seconds. It uses the maximum Knuth node estimate times measured seconds per visited node, then multiplies by 122/2. This is a noisy point forecast, excludes probe overhead, is not a worst-case bound and is not a valid forecast for the absent Eye-matched framing. It does not justify a 40-minute census.','',
 'In the capped DFS traversal, the first rejected node occurs at depths 8, 21, 6 and 8 for plants 0–3. Their largest fully rejected depth rows contain 1,111,236 nodes at depth 22; 1,791,130 at depth 31; 1,522,819 at depth 26; and 1,910,924 at depth 18. Domain lookahead rejects 192 nodes on plant 2 and none on the other plants; Hall rejects none on these traversed prefixes. Most rejection is a later assigned glyph falling outside the read bank. These are traversal-specific losses, not global cutoffs: random probes reach different surviving depths and each true naming remains legal.', '',
 'TREE_PROFILES1113.json reports visited and constraint-legal nodes by depth for each plant. Every full per-call profile is also pinned in ignored storage. Counts stop at the cap; they are not complete depth censuses. The beam now loses truth at depths 7, 11, 9 and 10, compared with 4, 4, 4 and 3 in 1112. Because books and members differ, that delay is descriptive and does not isolate a causal artifact effect. Both the beam and the complete search still fail on the continuous prose.','',
 '## Eye and gate disposition','',
 'Stage 3 is prohibited because Stage 2 does not end POWERED_AND_PRICED. No FREEZE1113 or long-job request is issued. There are zero Eye packet reads or hashes, Eye-parent nulls, census calls and Eye EMPTY verdicts. Stage 4 has no Eye-legal member set, so it generates zero owner-gate plants or nulls and makes zero Eye decode calls. The owner recovery rule remains 98% plus proven equivalence with exact re-encryption and unreadable matched nulls.','',
 '## Independent closeout','',
 f'The separate literal glyph-card C++ decrypter and encrypter verify {ind["namings"]} distinct reported, control and plant namings across {ind["characters"]:,} characters, with zero disagreements. Null unreadability can be certified only after every complete leaf is graded; a top-five list cannot certify a larger legal set. All 16 finite top selections and reported selector scores also agree with an independent Python scorer. All four plants, naming draws, source offsets, strict nulls and rejection histories replay exactly. Hash/size manifests bind ignored bulk, public sources, binaries and inputs. Final validation checks frozen bytes, sealed inputs and depth/count identities.','',
 'A runner permission error after plant 0 completed was corrected by preserving the copied 1112 binary executable mode. Its identical saved search output was reused; no search setting, source draw, cap or selector changed. This is a wrapper correction, not a control repair. Python import and syntax checks initially created owned bytecode files under scripts/__pycache__. All were removed; final replay and verification launches set PYTHONDONTWRITEBYTECODE before starting Python.','',
 'No protected fixture, scratch tree, historical answer, kt1110/tt1111 output, long-job storage, queue-generated output, game, save, login, contact, external research post, installation, unrelated-process intervention, persistent setting or power/event log is accessed. Shared IDEAS, README, AGENTS, research-map files and other pending files remain untouched. No research-map build runs.','',
 'NEXT: Build a sound future-action relaxation that propagates rank-under-27 constraints through unresolved parity choices, and validate its tree-size reduction on these sealed synthetic plants before any new Eye proposal.','']
 (ROOT/'notes/NAMETREE_20261106.md').write_text('\n'.join(lines))
 pending='All sixteen small tests matched a separate exhaustive search, but every full packet reached its search cap without yielding a complete naming. The earlier opening joins were real, the replacement prose missed the required opening pattern, and no Eye text was accessed or recovered.\n\n|Tier|Hypothesis|Expected observation|Test|Result|Numerical evidence|\n|---|---|---|---|---|---|\n|1|Exact joint naming constraints may make the legal tree small enough to enumerate.|Natural plants complete while strict nulls are empty or unreadable.|Complete DFS, determined-action multi-body domains, Hall matching; language orders and selects only.|UNCLEAR: NAMETREE_WALL; no readable output or family exclusion.|16/16 exact legal sets; 4/4 supplied witnesses; 4/4 proved EMPTY faults; 4 plants and 62 null-member calls capped at 2,000,000 nodes each, zero observed complete leaves, 2,000 probes per call; nonqualifying first-49 framing; zero Eye/gate calls. See notes/NAMETREE_20261106.md.|\n'
 (ROOT/'notes/pending/step1113_IDEAS_ROWS.md').write_text(pending)
 write(R/'PRESERVATION1113.json',dict(Eye_reads=0,Eye_hashes=0,Eye_fit=0,gate_calls=0,protected_access=False,shared_ledger_edits=False,research_map_build=False,other_clone_writes=False,external_posts=False,other_process_intervention=False,global_installs=False,worker_threads=1,owner_gate_unchanged=True,historical_pins=[dict(path=q['path'],unchanged=pin(q['path'])==q)for q in read(R/'PINS1113.json')['files']]))
 assert all(q['unchanged']for q in read(R/'PRESERVATION1113.json')['historical_pins'])
 manifest();clock('stage5_complete');checkpoint('stage5 independent reencryption seed replay manifest and report')
if __name__=='__main__':
 mode=sys.argv[-1]
 if mode=='independent':independent()
 elif mode in ['3','4']:disposition(int(mode))
 elif mode=='report':report()
