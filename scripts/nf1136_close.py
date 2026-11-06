"""Compact stage dispositions, research handoff and generated-data manifest."""
from nf1136_common import *

def readable_spacing(s):
    pairs={
        'the12600second':'the 12,600-second','is27readers,83cards':'is 27 readers, 83 cards','all4mechanical':'all 4 mechanical',
        'The933/959packet hash92163ee3':'The 933/959 packet hash `92163ee3`','Tier2':'Tier 2','14reduced':'14 reduced','6720':'6,720',
        'including8fresh':'including 8 fresh','the6historical1130packets':'the 6 historical 1130 packets','all480tuples':'all 480 tuples',
        'negative1130settings':'negative 1130 settings',']seconds':'] seconds','checked38/35/39/36observation':'checked 38/35/39/36-observation',
        'and28distinct':'and 28 distinct','occupy27readers':'occupy 27 readers','reduced5card/2reader':'reduced 5-card/2-reader',
        'supplemental83card/27reader':'supplemental 83-card/27-reader','The1130lazy':'The 1130 lazy','depths11–13':'depths 11–13',
        'consumer,600second':'consumer, 600-second','strict1084null law,1076selector':'strict 1084 null law, 1076 selector',
        'Sources36000and36003':'Sources 36000 and 36003',';36001is':' ; 36001 is','and36002fails':'and 36002 fails',
        'fiction:36003is':'fiction: 36003 is','synthetic1130first49witnesses':'synthetic 1130 first-49 witnesses',
        'seeds1136100000–1':'seeds 1136100000–1','seeds1136150000–1':'seeds 1136150000–1',']legal':'] legal',
        'constraints,60seconds':'constraints, 60 seconds','has918trie':'has 918 trie','setting0':'setting 0','through16clocks':'through 16 clocks',
        'is24clocks':'is 24 clocks','log10size':'log10 size ','within40hours':'within 40 hours','JOBQUEUE1105jobs':'JOBQUEUE1105 jobs',
        'Stage3gate':'Stage 3 gate','Stage4explicitly':'Stage 4 explicitly','onPOWERED':'on POWERED','A27Eye':'A27 Eye',
        'replays2plants and2strict':'replays 2 plants and 2 strict','plus14reduced':'plus 14 reduced','checks40returned':'checks 40 returned',
        'across1224characters':'across 1,224 characters','the2full':'the 2 full','across2054characters':'across 2,054 characters',
        'all44operator':'all 44 operator','pinned1126implementation':'pinned 1126 implementation','for1004and1006–1136':'for 1004 and 1006–1136',
        'running1134/1135':'running 1134/1135','are36000and36003':'are 36000 and 36003','all160candidate':'all 160 candidate',
        'Step1136':'Step 1136','all6,720small-case':'all 6,720 small-case','/6,720tuples':'/6,720 tuples',';4historical':'; 4 historical',
        ';2proved':'; 2 proved',';2fresh':'; 2 fresh','+2strict':'+ 2 strict','at600seconds':'at 600 seconds',"statuses['":"statuses ['",
        'keys0/2':'keys 0/2','and11operator':'and 11-operator','40hour':'40-hour',
    }
    for a,b in pairs.items():s=s.replace(a,b)
    return s

def main():
    from nf1136_models import actions,MODELS
    clock('stage5_close_before');pilot=read(R/'PILOT1136.json');assert not pilot['POWERED']
    control=read(R/'CONTROLS1136.json');ladder=read(R/'LADDER1136.json');replay=read(R/'REENCRYPTION1136.json');forecast=read(R/'FORECAST1136.json');wall=read(R/'WALL1136.json')
    order=sorted((m for m in MODELS if m!='PREFIX_FOLD'),key=lambda m:(len({u for k in range(4)for u in actions(m,k)}),m))
    order=['STABLE_EXTRACT']+[m for m in order if m!='STABLE_EXTRACT']
    write(R/'STAGE_DISPOSITION1136.json',dict(POWERED=False,stage0='COMPLETE',stage1='PASS',stage2='COMPLETE_PILOT_UNPOWERED_AND_DIAGNOSTIC_LADDER',stage3='NOT_TRIGGERED_POWER_FALSE',stage4='NOT_TRIGGERED_POWER_FALSE',stage5='COMPLETE',gate_pass=False,gate_run=False,Eye_packet_imports=0,Eye_read_or_hash=False,operators=[dict(model=m,distinct_action_tables=len({u for k in range(4)for u in actions(m,k)}),Eye='NOT_RUN',reason='Stage4explicitly requiresPOWERED; pilot is false. No free-naming exclusion or new CAPPED Eye call claimed.')for m in order],request_draft_ready=False,external_blockers=[],task_limit='All work within12600seconds; false conditional stages are not external blockers or unfinished implementation.',readable_Eye_text=False,ALERT=False))
    # Manifest covers only this task's ignored generated root.
    files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
    write(R/'GENERATED_MANIFEST1136.json',dict(files=files,total_bytes=sum(x['bytes']for x in files),files_count=len(files),dependencies=dict(python=sys.version,ortools=__import__('ortools').__version__,numpy=__import__('numpy').__version__),regenerate=['/Users/vycdev/eyeloop/venv/bin/python scripts/nf1136_replay.py','/Users/vycdev/eyeloop/venv/bin/python scripts/nf1136_circuit.py STABLE_EXTRACT generated/nf1136/inputs/pilot_0.json independent_replay_pilot_0 600'],rules='Replay writes only owned generated/nf1136 paths. Fresh full campaign regeneration requires the frozen source bytes, seeds, inputs and pinned code; never overwrite historical compact receipts. All bulk is ignored.'))
    pr=pilot['plants'];nr=pilot['nulls'];neg=control['historical_negative_settings'];seconds=[round(r['call']['seconds'],3)for r in pr+nr]
    rows=[]
    for r in ladder['rows']:
        conflicts=sum(s.get('conflicts',0)for s in r['settings']);branches=sum(s.get('branches',0)for s in r['settings'])
        rows.append(f"| {r['bodies']} | {r['clocks']} | {r['status']} | {r['key_families']} | {r['seconds']:.3f} | {conflicts} | {branches} |")
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    report=f'''# NAMEFREE — step1136

No readable Eye plaintext appeared. The direct naming-quotient circuit passes exact soundness controls, but the fresh unknown-naming pilot is **unpowered**. The owner gate and Eye census were not triggered; there is no free-naming family exclusion, cipher SIGNAL, ALERT or Tier2 promotion.

Start **{START.isoformat()}**. Closeout snapshot **{now.isoformat()}**, **{elapsed:.3f} measured awake seconds**, against the12600second hard limit. Wall time is charged on the never-sleeping Mac. One numerical worker and one solver/library thread were used. Each stage was committed and pushed, with ordinary rebases for concurrent pushes. [Clock](../results/namefree_1136_20261106/CLOCK1136.jsonl).

The pinned domain is27readers,83cards, one common reset, emit before the per-letter PULL action, all4mechanical settings and every bijective glyph naming. The933/959packet hash92163ee3 is metadata only in this run. No Eye packet was read, hashed, reconstructed or fitted. [Pins](../results/namefree_1136_20261106/PINS1136.json).

The circuit starts with origin numbers in the deck, selects each plaintext reader with an Element constraint, and applies one of the deduplicated action permutations with Element constraints. A glyph shares one emitted-origin variable at every occurrence; variables for distinct observed glyphs are AllDifferent. Necessity follows from injectivity of a naming. For sufficiency, assign each emitted origin its observed glyph and complete the unused-origin/unused-glyph bijection arbitrarily. Independent PUSH-position replay checks the constructed naming. Complete outputs represent unused completions by an explicit permutation family with factorial multiplicity. Equal ciphertext prefixes share a state because a fixed bijection and deterministic deck give a unique inverse letter at each clock. No source-word, copied-span or language premise prunes a key.

All **14reduced packets / {control['complete_tuple_comparisons']} exhaustive naming/settings comparisons** agree, including8fresh packets and the6historical1130packets with all480tuples apiece. The historical legal-set sizes are {[r['legal_tuples']for r in control['reduced']if r['old1130']]}. Four independently certified negative1130settings remain UNSAT in {[round(r['seconds'],3)for r in neg]}seconds; the checked38/35/39/36observation prefix unions retain original clocks and imply UNSAT of their complete parents. Two independent faults are rejected: adjacent equal glyphs contradict disjoint reader/reserve transport, and28distinct reset-first glyphs cannot occupy27readers. The equality-disabled mutant accepts the repeated-glyph fault. The pre-pilot mutant used the reduced5card/2reader deck; the same fault also passes a supplemental83card/27reader mutant check after the pilot, with no recovery credit. No soundness disagreement or repair occurred. [Controls](../results/namefree_1136_20261106/CONTROLS1136.json).

The1130lazy arm reached shortest-body depths11–13 on its plants, learning tens of thousands of prefix clauses while repeatedly proposing complete namings. Its four completed negative settings did not establish a full packet result. This run did not rerun the old lazy arm. [Diagnosis](../results/namefree_1136_20261106/DIAGNOSIS1130.json).

The pilot consumer,600second packet budget, absolute quarter-budget settings, seeds, strict1084null law,1076selector and owner rule were frozen and pushed **before new books**. Sources36000and36003 pass the inherited English nonverse continuous-prose filter;36001is not English and36002fails the title filter. Source eligibility is not restricted to narrative fiction:36003is historical nonfiction. Plants use natural-prose windows plus disclosed synthetic1130first49witnesses and opening repairs; they are not unedited prose. Both plant and both null outputs were sealed before any answer grading. Ciphertext-only subprocess arguments and separate answer paths are used; no ACL/worktree isolation is claimed. [Freeze](../results/namefree_1136_20261106/PILOT_FREEZE1136.json), [sources](../results/namefree_1136_20261106/PILOT_SOURCES1136.json), [seals](../results/namefree_1136_20261106/PILOT_SEALS1136.json).

Pilot seeds1136100000–1: statuses {[r['status']for r in pr]}, true key membership {[r['true_key_member']for r in pr]}, credited recovery characters {[r['correct_characters']for r in pr]}/1027. Strict-null seeds1136150000–1: statuses {[r['status']for r in nr]}. Calls take {seconds}seconds, plants then nulls. Plants return {[r['key_count']for r in pr]}legal named keys and nulls {[r['key_count']for r in nr]}; capped zero counts are lower bounds. **POWERED=False** requires neither an owner-gate run nor an Eye import. Capped sets are not language-ranked. [Pilot](../results/namefree_1136_20261106/PILOT1136.json).

The truncated synthetic ladder changes body count and clock horizon under the same frozen transition constraints,60seconds per packet. The explicit diagnostic stop_after_first_solution parameter returns at most one witness per setting and avoids enumerating enormous prefix families. WITNESS means a physically checked partial-packet key, never a complete positive key set; all positive family counts are lower bounds. No pilot outcome is regraded.

| Bodies | Clocks | Status | Families | Seconds | Conflicts | Branches |
|---:|---:|---|---:|---:|---:|---:|
{chr(10).join(rows)}

The full packet has{forecast['full_packet_trie_nodes']}trie nodes. A loose key-count upper bound is4×83!, log10={forecast['four_settings_naming_tuples_log10']:.3f}; this supplies no useful completion-time bound. For the planted mechanical setting0, witnesses are found through{wall['largest_witness_horizon']}clocks and the first capped horizon is{wall['first_capped_horizon']}clocks. The exact unpruned partial-bijection assignment tree has log10size{wall['unpruned_tree_log10']:.3f}; this is a deliberately loose tree-size bound, not the pruned CP-SAT tree. Measured conflict/branch growth does not bound the remaining exact search. No supported estimate within40hours exists, so **REQUEST_DRAFT_1136_READY is not issued**. new1796 is not eligible to outrank previously eligible JOBQUEUE1105jobs; the queue metadata alone was read, without its running job or outputs. [Ladder](../results/namefree_1136_20261106/LADDER1136.json), [forecast](../results/namefree_1136_20261106/FORECAST1136.json), [wall analysis](../results/namefree_1136_20261106/WALL1136.json).

Stage3gate: **NOT_TRIGGERED**. Every free-naming Eye verdict is **NOT_RUN**: {', '.join(order)}. Stage4explicitly depends onPOWERED, so these are false conditional stages, not DEAD, OPEN or newly CAPPED verdicts. No new Eye-parent null was generated and no A27Eye language selection ran. [Dispositions](../results/namefree_1136_20261106/STAGE_DISPOSITION1136.json).

Closeout replays2plants and2strict nulls byte for byte, plus14reduced seeds. Independent physical replay checks{replay['returned_families']}returned key families across{replay['physical_characters']}characters, and the2full planted keys across2054characters; all44operator/mechanical action-table banks match the pinned1126implementation. Closeout corrected a tuple/list metadata comparison while preserving serialized bytes, and replaced a transient diagnostic hash link with an immutable snapshot; no scientific data or grading changed. Every historical input pin, frozen consumer pin and owner-rule hash is preserved. [Seed replay](../results/namefree_1136_20261106/SEED_REPLAY1136.json), [re-encryption](../results/namefree_1136_20261106/REENCRYPTION1136.json), [preservation](../results/namefree_1136_20261106/PRESERVATION1136.json), [generated manifest](../results/namefree_1136_20261106/GENERATED_MANIFEST1136.json).

The exact-path freshness audit covers accessible administrative records for1004and1006–1136. Protected/missing steps, including running1134/1135, supply no freshness assurance and were excluded before content access. Explicit used_ids are36000and36003; all fetched rejections remain recorded and all160candidate IDs remain reserved. Temporary/cache/bulk writes stay under ignored generated/nf1136. Shared ledgers/maps/README/AGENTS and other pending files are untouched. No private fixture, historical answer, forbidden running output, other-clone write, game/Steam/login/save access, external post/contact, other-process intervention, global installation or system/power change occurred.

NEXT: Factor the globally shared reset prefix into an exact finite backward compatibility table, then test quotient recovery on fresh synthetic STABLE_EXTRACT packets.
'''
    (ROOT/'notes/NAMEFREE_20261106.md').write_text(readable_spacing(report))
    (ROOT/'notes/pending/step1136_IDEAS_ROWS.md').write_text(readable_spacing(f'''# Step1136 lane3 handoff

A direct circuit now tests whether the puzzle deck can reproduce a message's glyph-equality pattern under any naming, and all6720small-case naming/settings comparisons agree with exhaustive enumeration. The fresh full-size pilot remained unpowered, so no owner gate or Eye run followed and no readable text or new exclusion was obtained.

| ID | Tier | Hypothesis | Expected observation | Test | Result |
|---|---|---|---|---|---|
| new1796 |1| Quotienting unknown glyph naming into exact emitted-card equality makes the seven-action STABLE_EXTRACT puzzle tractable. | Complete full-size legal key sets retain fresh planted keys and reject readable nulls. |14reduced packets/6720tuples;4historical negative settings;2proved faults and mutant;2fresh prose plants+2strict nulls at600seconds; crossed truncated ladder. | UNCLEAR: soundness PASS; plant statuses{[r['status']for r in pr]}, true keys{sum(r['true_key_member']for r in pr)}/2; null statuses{[r['status']for r in nr]}; POWERED=False. Gate and11operator Eye census NOT_TRIGGERED. No supported40hour request; no SIGNAL/ALERT. |

Report: [NAMEFREE](../NAMEFREE_20261106.md). Single next task: an exact finite backward compatibility table that absorbs the globally shared reset prefix, validated on synthetic truncations before another fresh pilot. All owner rules and historical results remain unchanged.
'''))
    clock('stage5_complete',generated_files=len(files),generated_bytes=sum(x['bytes']for x in files));checkpoint('stage5 replay, manifest, dispositions and final report')
if __name__=='__main__':main()
