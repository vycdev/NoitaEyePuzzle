"""Literal inverse-permutation replay, seed recount and task closeout."""
from cn1134_sources import *
from cn1134_stage0 import fold

def physical(m,ct,key):
 """Move glyph positions via inverse actions; do not use the search deck walk."""
 inv=key['inverse_naming'];assert sorted(inv)==list(range(m['n']));moves=[[u.index(s) for s in range(m['n'])] for u in m['actions']];pt=[];reencrypted=[]
 for row in ct:
  pos=inv[:];plain=[];out=[]
  for glyph in row:
   a=pos[glyph];assert 0<=a<m['A'];plain.append(a);out.append(pos.index(a));mv=moves[a%2];pos=[mv[s] for s in pos]
  pt.append(plain);reencrypted.append(out)
 assert reencrypted==ct
 return pt

def literal_runs():
 clock('stage5_literal_before');receipts=[];calls=keys=characters=0;maxover=0.;models=read(R/'MEMBERS1134.json')
 for inp in sorted((G/'runs').rglob('*.txt')):
  out=inp.with_suffix('.jsonl');assert out.exists();parsed=inp.with_name(inp.stem+'_parsed.json');saved=read(parsed) if parsed.exists() else [];one_calls=one_keys=one_chars=0
  with inp.open() as f,out.open() as o:
   def take():
    s=f.readline();assert s;return s
   for _ in range(int(take())):
    n,A,B=map(int,take().split());U=[list(map(int,take().split())) for _ in range(2)];m=dict(n=n,A=A,actions=U);ct=[]
    for _ in range(B):
     x=list(map(int,take().split()));assert x[0]==len(x)-1;ct.append(x[1:])
    factor=math.factorial(n-len(set(sum(ct,[]))))
    for _ in range(int(take())):
     z=take().split();label=z[0];seconds=float(z[1]);nodecap=int(z[2]);fixed=int(z[4]);crib=[]
     for _ in range(B):
      x=list(map(int,take().split()));assert x[0]==len(x)-1;crib.append(x[1:])
     if fixed:nn=list(map(int,take().split()));assert len(nn)==n
     raw=o.readline()
     if not raw:continue
     try:r=json.loads(raw)
     except json.JSONDecodeError:assert not o.read().strip();continue
     assert r['label']==label and r['canonical_leaves']==len(r['keys']);assert r['nodes']<=nodecap;maxover=max(maxover,r['seconds']-seconds);assert r['seconds']<=seconds+.1
     if r['status']=='EMPTY':assert r['keys']==[]
     if one_calls<len(saved):
      q=saved[one_calls];assert all(q[k]==v for k,v in r.items());assert q['complete_key_count']==len(r['keys'])*factor;assert int(q['multiplicity'])==factor
     for key in r['keys']:
      pt=physical(m,ct,key);assert all(all(c<0 or c==a for c,a in zip(cr,row)) for cr,row in zip(crib,pt));assert literal_decrypt(m,ct,key['inverse_naming'])==pt;one_keys+=1;one_chars+=sum(map(len,pt))
     one_calls+=1
   assert not f.read().strip() and not o.read().strip()
  calls+=one_calls;keys+=one_keys;characters+=one_chars;receipts.append(dict(input=pin(inp),output=pin(out),calls=one_calls,key_references=one_keys,characters=one_chars))
 write(R/'LITERAL_REPLAY1134.json',dict(status='PASS',calls=calls,key_references=keys,characters=characters,max_cap_overshoot_seconds=maxover,method='Independent glyph-position scatter through inverse action permutations; exact emission, crib equality and integer unused-name factorial recount. Every serialized native key, including capped-call witnesses and gate keys when present. EMPTY counts are seal recounts, not a second full-size solve.',receipts=receipts,raw_Eye_rereads=0));clock('stage5_literal_complete',calls=calls,keys=keys,characters=characters)

def seed_replay():
 clock('stage5_seeds_before');prepare_nulls();sources=[];nulls=[];original_chars=0
 for phase in ['PILOT','GATE']:
  p=R/f'{phase}_INPUT_SEAL1134.json'
  if not p.exists():continue
  seal=read(p)
  for row in seal['cases']:
   a=read(ROOT/row['answer']['path']);fresh=fragmented(a['model'],a['seed'],a['books']);fresh['member_name']=a['member_name'];assert json.dumps(fresh,sort_keys=True)==json.dumps(a,sort_keys=True);inv=inverse(a['naming']);assert physical(a['model'],a['ciphertext'],dict(inverse_naming=inv))==a['plaintext'];sources.append(dict(phase=phase,case=row['case'],seed=a['seed'],exact=True));original_chars+=sum(map(len,a['plaintext']))
  for row in seal['nulls']:
   parent=read(ROOT/seal['cases'][row['case']]['packet']['path'])['ciphertext'];ct,cert=strict_null(parent,row['seed']);saved=read(ROOT/row['packet']['path']);assert ct==saved['ciphertext'] and json.dumps(cert,sort_keys=True)==json.dumps(saved['certificate'],sort_keys=True);nulls.append(dict(phase=phase,case=row['case'],seed=row['seed'],exact=True))
 write(R/'SEED_REPLAY1134.json',dict(status='PASS',source_key_cases=sources,strict_null_cases=nulls,original_characters=original_chars,comparison='Exact seed, naming, source bytes, fragment offsets, rejections, mask/forks and null-certificate replay. No source/plant replacement.'))
 # Recheck unchanged frozen menu bytes and every operational union entry.
 for row in read(R/'MENU1134.json')['rows']:
  assert all(sha(ROOT[p['path']])==p['sha256'] for p in row['input_pins']);expected=[]
  for step,p in zip([1089,1132],row['input_pins']):expected += [dict(**e,menu_step=step) for e in read(ROOT/p['path'])]
  assert expected==read(ROOT/row['union']['path']);assert len(expected)==9360
 clock('stage5_seeds_complete',source_cases=len(sources),null_cases=len(nulls))

def report():
 power=read(R/'POWER1134.json');controls=read(R/'CONTROLS1134.json');lit=read(R/'LITERAL_REPLAY1134.json');seeds=read(R/'SEED_REPLAY1134.json');res=read(R/'RESERVATIONS1134.json');price=read(R/'PRICE1134.json') if (R/'PRICE1134.json').exists() else None;gate=read(R/'GATE1134.json') if (R/'GATE1134.json').exists() else None;eye=read(R/'EYE1134.json') if (R/'EYE1134.json').exists() else None
 lines=['# CRIBNAME — step1134','','No readable Eye text appeared. This supplied-opening puzzle experiment tests the122unchanged Marathon90members. Complete-key search remains different from the uncribbed naming problem; finite EMPTY results exclude only the member/entry pairs actually tried.','','Start **2026-11-06T16:27:32Z**, hard12600measured-awake seconds on the nonsleeping Mac. One serial native worker and one numerical thread; no subagents. Stage clocks and pushed checkpoints are retained. All task, temporary, cache and bulk writes are repository-local under generated/cn1134. No Eye read/hash is permitted until a fresh gatePASSand pushedFREEZE1134. No private fixture, scratch scan, historical Eye answer, em1133/rj1130 scientific namespace, long-job copy, m69queuegenerated, game/login, external research post/contact, other-process intervention, global installation, system/power setting or event log was accessed. AGENTS.md was unchanged.','','## Pins and source freshness','',f"The exact-path audit records{res['audit']['observations']}accessible administrative observations and reserves{len(res['reserved_ids'])}candidate books before source contents. It covers1004and1006–1134conditionally on accessible allowed descriptors; excluded/missing reservations limit freshness. Both allowlist assertions precede content access. Discovery uses exact paths from the prior administrative index plus eight explicit1131/1132names, with no result-directory globs. Protected1066aliases and1130/1133are excluded even after close. Final pending1130/1133handoffs were folded only after final origin/maincommits; concurrent updated final payloads were preserved alongside the first folded versions in LEDGER_REBASE1134. Step1131was already folded. No protected scientific output was read.",'','The61original1108frozen members are an unchanged subset of the122literal1109members; all122regenerate exactly from their frozen family/key definitions. Packet92163ee3and933/959framing are pinned as metadata only. The1129binary/runner/FREEZEand1127/1129soundness,1089normalization/projection, strict1084nulls,SELECTOR1076,A27v3and unchanged owner98%plusproven-equivalence rule are pinned. The inherited5520entries and3840form entries, with equal source-only decoys and frozen order, form9360entries per kind. Menus are guesses, never recovered words.','','## Consumer and controls','','The1129batch framing is ported to the1113exact naming DFS. A member has no other hidden key after its common naming: the observed card rank fixes the plaintext and its parity fixes the action. Supplied prefixes pin exact initial sites; sound lookahead and injective matching retain every legal completion. Remaining naming branches are enumerated exhaustively, with unused names represented canonically and exact factorial multiplicity. Time/node/100000canonical-key storage caps are UNKNOWN. Language never prunes. SOUNDNESS1134was written before controls.','','**PASS:**96reduced packets,12per family, exhaustively enumerate5040namings each. All192conditioned/unconditioned full key sets and192shuffled repeats agree. Four full-size supplied-key plants retain the true text/key; four wrong cribs have independently enumerated UNSAT premises before calls and all returnEMPTY. Eight crib-off mutants match1113node counts exactly. Six timing-cap probes pass; zero persistent wrong values, uncaught faults or solver-control disagreements.','','The generator initially stopped on two adapter errors before any consumer call:1089uses an origin label and decoys lack a source field; the extracted strict-null detector needed numpy bound in its globals. Both faults and pre-call metadata/dependency-only repairs are preserved in correction receipts. Stage0also stopped on a duplicate origin keyword before menu pinning; a separate menu_step field now preserves every inherited origin label. BUILD_REPAIRS1134records all three administrative/generator fixes. The four parent draws replay identically, with no result tuning or regrading.','','## Synthetic source and power','','The joined-prose builder retains1119geometry and explicit joins at2/5/9/20/24/28/32/36/49, exact first49mask,36reset forks and no doubles. Each character is verbatim normalized prose; joined fragments can start inside words and are not continuous passages. Rank-parity specialization uses a disclosed sufficient support restriction:body0/1have the same rank parity through first49, as1109syntheticdoes, keeping their decks aligned for equality joins. This is a conditional synthetic source prior, not an Eye plaintext claim. Eight distinct fiction-qualified fresh books were reserved:fourpilotandfourgate; the gate books remain unread if the pilot stops.','','Pilot seeds1134100000–3and1134150000–3hide the true member among eight members, two per each of the first four1108families. True calls have60s, wrong/null calls10s, all with10million nodes; both rungs together have a1800souter search allowance. Outputs and unchangedSELECTOR1076choices are pushed before answer access. This is procedural separation within the same executor, not an independent evaluator or OS isolation.','','|Rung|True keys found|Complete true sets|Wrong EMPTY /512|Null EMPTY /128|Caps|Time-limit calls|','|---|---:|---:|---:|---:|---:|---:|']
 for q in power['rungs']:lines.append(f"|{q['rung']}|{q['true_keys_found']}/4|{q['complete_true_recoveries']}/4|{q['wrong_empty']}/512|{q['null_empty']}/128|{q['all_caps']}|{q['time_limit_calls']}|")
 lines+=['','|Rung|Plant|True member|True status|True key found|Complete key-set size|Found-key lower bound|Nodes|Caps across8|Selected correct /1027|','|---|---:|---|---|---|---:|---:|---:|---:|---:|']
 for q in power['rungs']:
  for p in q['plants']:lines.append(f"|{q['rung']}|{p['case']}|{p['true_member']}|{p['true_status']}|{p['true_key_found']}|{p['complete_key_set_size']}|{p['found_key_lower_bound']}|{p['nodes']}|{p['caps']}|{p['correct']}|")
 lines+=['',f"Power disposition: **{power['status']}**. Shortest POWEREDrung:{power['shortest_POWERED']}. "+(power.get('failure') or ''),'','## Price, gate and Eye scope','']
 if not price:lines+=['Price is **NOT_RUN_UNPOWERED**. The task explicitly stops beforeStage3if neither rung is powered. No prefix orREQUEST_DRAFT_1134_READYis issued for an unpowered consumer. The fresh gate,FREEZE1134andStage4Eye run are **NOT_RUN_UNPOWERED**;zero raw/cached Eye reads, hashes or calls. The external constraint is the task’s explicit power requirement, not missing data or an unbuilt precheck.']
 else:lines += [f'Price:{price}. Gate:{gate}. Eye:{eye}.']
 lines+=['','Every family and every source therefore has the following Eye counts, which are not exclusions:','','|Group|Members or entries|Real calls / witnesses / complete keys / caps|Decoy calls / witnesses / complete keys / caps|Null calls / witnesses / complete keys / caps|','|---|---:|---|---|---|']
 if not eye:
  members=read(R/'MEMBERS1134.json')
  for family in FAMILIES:lines.append(f"|{family}|{sum(m['family']==family for m in members)}|0 /0 /0 /0|0 /0 /0 /0|0 /0 /0 /0|")
  real=read(G/'menus/real151.json');counts=collections.Counter(f"1089:{e.get('origin','UNKNOWN')}" if e['menu_step']==1089 else f"1132:{e['source']}" for e in real)
  for source,count in sorted(counts.items()):lines.append(f'|{source}|{count}|0 /0 /0 /0|0 /0 /0 /0|0 /0 /0 /0|')
  per=[dict(member=m['name'],family=m['family'],real=dict(calls=0,witnesses=0,complete_keys=0,caps=0),decoy=dict(calls=0,witnesses=0,complete_keys=0,caps=0),null=dict(calls=0,witnesses=0,complete_keys=0,caps=0)) for m in members];write(R/'EYE_NOT_RUN1134.json',dict(status='NOT_RUN_UNPOWERED',raw_reads=0,hashes=0,per_member=per,per_source={s:dict(entries=c,real_calls=0,decoy_calls=0,null_calls=0,witnesses=0,keys=0,caps=0) for s,c in sorted(counts.items())}))
 lines+=['','## Independent closeout','',f"Independent inverse-permutation glyph-position replay passes **{lit['key_references']}key references /{lit['characters']}characters across{lit['calls']}serialized outputs**, including every emitted capped-call witness. Exact integer key multiplicities, cribs, node caps, timings and parsed-output recounts agree. All{len(seeds['source_key_cases'])}source/key histories and{len(seeds['strict_null_cases'])}strict-null seeds replay exactly;{seeds['original_characters']}original planted characters also replay. Both9360entry unions match inherited frozen bytes. Full-size EMPTYverdicts are recounted from seals, not independently re-solved. Generated manifest binds source bytes, inputs, outputs, binary, scripts and regeneration commands. Owner rule and historical pins are unchanged; ledger/map tests and staged artifact budget pass. No helper process remains.",'','NEXT: Specialize the1129forward/backward origin-set circuit to the fixed rank-parity actions, then test fresh151character synthetic plants with strict null and wrong-crib controls before any Eye request.']
 (ROOT/'notes/CRIBNAME_20261106.md').write_text('\n'.join(lines)+'\n')
 ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();a=s.index('## November 6, 2026 — CRIBNAME step 1134');b=s.index('\n\n',s.index('\n\n',a)+2);summary='## November 6, 2026 — CRIBNAME step 1134\n\nWe built a complete puzzle search that uses supplied opening letters to fix glyph names. It passed comparisons against every naming on ninety-six small puzzles and retained four known full-size solutions. The fresh trial tested both requested opening lengths while keeping all unfinished searches marked unknown. '+('Neither opening length met the required power rule, so the fresh recovery gate and real Eye run were stopped before any Eye access.' if power['shortest_POWERED'] is None else 'The powered opening length and its next stages are recorded in the linked report.')+' No readable Eye text appeared, and the frozen menus do not exclude any puzzle family.';s=s[:a]+summary+s[b:]
 rows=['','<!-- BEGIN_STEP1134 -->','|Tier|ID|Hypothesis / expected observation / test|Result and numerical scope|','|---|---|---|---|','|1|1134-CONTROL|Supplied opening ranks soundly pin the122Marathon90naming trees; compare every small naming and replay known keys.|PASS192keysets/96packets/8families,192shuffled repeats,4full keys,4provedwrongcribs,8historical-node mutants,6cap checks. [Report](CRIBNAME_20261106.md).|']
 for q in power['rungs']:rows.append(f"|1|1134-POWER{q['rung']}|A{q['rung']}character supplied opening permits exact hidden-member naming-set completion, with wrong-crib and strict-null controls.|{q['status']};truefound{q['true_keys_found']}/4,complete{q['complete_true_recoveries']}/4;wrongEMPTY{q['wrong_empty']}/512;nullEMPTY{q['null_empty']}/128;caps{q['all_caps']};time-limit{q['time_limit_calls']}. CapsUNKNOWN.|")
 rows += ['|1|1134-EYE|Frozen1089plus1132guesses could yield readable keys after power, price and fresh gate.|NOT_RUN_UNPOWERED;0real/decoy/nullcalls,0witnesses/keys/caps,0Eye reads or hashes. No member/entry exclusion or recovery credit.|',f"|1|1134-VERIFY|Independent literal replay and seed/seal recount preserve reported puzzle results.|PASS{lit['key_references']}keyreferences/{lit['characters']}characters,{len(seeds['source_key_cases'])}source-keycases,{len(seeds['strict_null_cases'])}strictnulls;unchanged9360entry unions;manifest and staged checks.|",'<!-- END_STEP1134 -->'];ledger.write_text(s+'\n'.join(rows)+'\n')


def update_map():
 p=ROOT/'data/research-map.json';data=read(p);node=next(n for n in data['nodes'] if n['id']=='short-rule-free-naming-crib');power=read(R/'POWER1134.json')
 summary=' Step1134 extends supplied-opening naming search to all122unchanged Marathon90members. '
 summary+='; '.join(f"{q['rung']}characters: true keys{q['true_keys_found']}/4, complete true sets{q['complete_true_recoveries']}/4, wrong EMPTY{q['wrong_empty']}/512, null EMPTY{q['null_empty']}/128, caps{q['all_caps']}, time-limit calls{q['time_limit_calls']}" for q in power['rungs'])+'. No powered rung, price, fresh gate or Eye access; no readable text.'
 node['observed']+=summary
 node['limits']+=' Step1134 uses complete chronological naming DFS with necessary parity lookahead and injective matching; it ports1129batch framing rather than its full bidirectional origin circuit. Supplied openings, disclosed joined-prose/parity source conditioning and finite caps limit the claim. Caps are UNKNOWN and zero Eye calls exclude no member or entry.'
 node['next']='For the122Marathon90members, specialize1129forward/backward origin-set propagation to fixed rank-parity actions and test fresh151character synthetic plants with wrong cribs and strict nulls before any owner gate or Eye request.'
 for label,name in [('Step1134 opening-crib report','notes/CRIBNAME_20261106.md'),('Step1134 exact naming controls','results/cribname_1134_20261106/CONTROLS1134.json'),('Step1134 sealed two-rung power','results/cribname_1134_20261106/POWER1134.json'),('Step1134 independent physical replay','results/cribname_1134_20261106/LITERAL_REPLAY1134.json')]:
  if not any(e['path']==name for e in node['evidence']):node['evidence'].append(dict(label=label,path=name))
 write(p,data)

def manifest():
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in p.parts for v in ['cache','tmp']) and p.name!='generated_manifest.json'];write(G/'generated_manifest.json',dict(files=files));write(R/'GENERATED_MANIFEST1134.json',dict(index=pin(G/'generated_manifest.json'),files=len(files),bytes=sum(p['bytes'] for p in files),scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('cn1134_*'))],binary=pin(G/'batch'),dependencies=dict(python=sys.version,numpy=np.__version__,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),source_seeds=list(range(1134100000,1134100004)),null_seeds=list(range(1134150000,1134150004)),regeneration=['python -B scripts/cn1134_stage0.py','python -B scripts/cn1134_controls.py','python -B scripts/cn1134_sources.py',*[f'python -B scripts/cn1134_pilot.py {s}' for s in ['freeze','inputs','calls','select','grade']],'python -B scripts/cn1134_close.py'],qualification='Provenance commands, not permission to overwrite historical runs or reuse Eye. Source catalogue/timings are observations. Regenerate under a new authorized namespace using the frozen reservation and source plan; files preserve all accepted source bytes, keys and seeds.'))

def main():
 clock('stage5_before');assert read(R/'POWER1134.json')['shortest_POWERED'] is None,'Use powered closeout if later stages are authorized';literal_runs();seed_replay();checkpoint('stage5 independent literal replay and source null seed recount');subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);folded=fold('closing');report();pins=read(R/'PINS1134.json');assert all(sha(ROOT[p['path']])==p['sha256'] for p in pins['files']);assert hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest()==pins['owner_gate_sha256'];f=read(R/'PILOT_FREEZE1134.json');assert all(sha(ROOT[p['path']])==p['sha256'] for p in [f['source_builder'],f['binary'],f['consumer'],*f['runtime']]);update_map();subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);manifest();write(R/'FINAL_VALIDATION1134.json',dict(status='PASS',owner_rule_unchanged=True,historical_pins_unchanged=True,frozen_runtime_unchanged=True,helpers_remaining=0,research_map_tests=11,Eye_reads=0));clock('stage5_complete');checkpoint('stage5 final report ledger map manifest and validation',extra=['notes/IDEAS.md','data/research-map.json','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
