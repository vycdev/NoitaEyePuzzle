"""Lane1 byte-exact ledger folding, research map and compact final report."""
from sp1198_common import *
def load(n,default=None):return read(R/(n+'.json')) if (R/(n+'.json')).exists() else (default or {})
def frontier_summary(x):
 lines=[]
 for mode,name in enumerate(('Letters','Classes','Words')):
  rr=[z for z in x['rows'] if z['mode']==mode and z['kind']=='plant'];cuts=[sum(l['visit_prune_reasons'].get(k,0) for z in rr for l in z['levels']) for k in ('fixed_point','nogood','bounded_search')];front='/'.join(str(z['conservative_frontier_total']) for z in rr);reuse=sum(z['ng_hits'] for z in rr)
  lines.append(f"|{name}|{front}|{cuts[0]}/{cuts[1]}/{cuts[2]}|{reuse}|")
 return "Both true planted prefixes remain in the conservative frontier in all three modes; none reached certified depth12. The frontier below partitions unexamined or open subtrees from sealed visits, with one prefix for each unexpanded subtree. It is not a count of legal plaintexts. Cuts and reuse are totals over the two plants; class-proof shortcuts can add a cut without a separate store lookup.\n\n|Mode|Frontier plant0/plant1|Fixed-point/nogood/search cuts|Store reuse hits|\n|---|---|---|---|\n"+'\n'.join(lines)

def main():
 clock('closeout_start');assert child('scripts/sp1198_profile.py',[],120,'final_pilot_profile')['reason']=='EXIT';assert child('scripts/sp1198_audit.py',[],300,'final_independent_audit')['reason']=='EXIT';fold()
 control=load('CONTROLS1198');pilot=load('PILOT1198');gate=load('OWNER_GATE1198');e1=load('CENSUS_E1_1198');e4=load('CENSUS_E4_1198');replay0=load('REPLAY1198');research=load('RESEARCH_COMPLETE1198');tail=[json.loads(l) for l in (R/'TAIL_R1198.jsonl').read_text().splitlines()] if (R/'TAIL_R1198.jsonl').exists() else []
 pp=[]
 for row in pilot.get('rows',[]):
  p=row['profile'];lev='; '.join(f"d{v['depth']}: {v['nodes']}nodes/{v['open']}open/{v['fixed_point']}fixed/{v['nogood']}ng/{v['bounded_search']}search" for v in p['levels']);pp.append(f"|{row['mode']}|{row['tag']}|{lev}|{p['nogoods']}|{p['ng_hits']}|{p['ng_reuse_rate']:.6f}|{row['win']}|")
 cc=[]
 for c in (e1,e4):
  for p in c.get('cases',[]):
   for l in p['levels']:cc.append(f"|{c['group']}|{p['tag']}|{l['depth']}|{l['nodes']}/{l['expanded']}|{l['fixed_point']}|{l['nogood']}|{l['bounded_search']}|{l['open']}|{l['unrun']}|{l['RESOLVED']}|")
 timings=[]
 for p in (G/'outputs').glob('nogood_plant*.json.events.jsonl'):timings += [json.loads(l)['seconds'] for l in p.read_text().splitlines()]
 timings.sort();med=statistics.median(timings) if timings else None;p95=timings[min(len(timings)-1,int(.95*len(timings)))] if timings else None
 old=read(ROOT/'results/cribtree_1195_20261108/PILOT1195.json');baseline=[dict(tag=r['tag'],depth=l['depth'],median_seconds=l['median_seconds']) for r in old['rows'] for l in r['state']['levels'] if l['median_seconds'] is not None];write(R/'SPEED1198.json',dict(S_median=med,S_p95=p95,S_nodes=len(timings),baseline1195=baseline,comparison='Native unit-prefix extension event time includes child fixed-point work and conflict minimisation, excludes parent traversal/restoration and process startup.1195includes the full fresh solver call and bounded search. Different work; no equal-effort speedup claim.'))
 nexttask='Develop incrementally maintained cell supports and indexed nogood lookup for the LP opening census, with exact split-run controls before fresh no-hint power testing.'
 now=dt.datetime.now(dt.timezone.utc);unused=(DEADLINE-now).total_seconds()/60
 text=f'''# SIBPROP — step1198, lane1

**No readable Eye text appeared.** Controls **{control.get('status')}**; no-hint pilot **{pilot.get('status')}**; fresh gate **{gate.get('status')}**. Eye census **{e1.get('label')}**. The owner98%plus proven-equivalence recovery rule is unchanged. No new cipher SIGNAL or Tier2 promotion.

Start **{START.isoformat()}**, hard deadline **{DEADLINE.isoformat()}**. Closeout checkpoint **{now.isoformat()}**, **{unused:.2f}minutes** to hard limit. All elapsed time is charged awake time on the owner-declared nonsleeping Mac. One numerical worker, one library thread and6GiB per child. Every source/build/solver/replay call is foreground-owned under the inherited1192/1195libproc supervisor with the direct-kill/wait4race repair. No ps/top, other-process inspection or intervention.

## Pinned scope and source reservations

PINS1198 pins the1192decoder/gate, A/N source and binaries,1180charts/encrypter, A27alphabet,1195TREE/PILOTreceipts and packetSHA92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f as metadata until committed/pushedFREEZE1198. Historical generated inputs are read-only; all task outputs are scripts/sp1198_*, results/sibprop_1198_20261108 and generated/sp1198. No PM/M1 engine was run.

Fresh English books71400/71402 and Finnish RunebergTietosanakirja volumes4/5 pages31–42 were reserved for plants; separate English71404 and Finnishvolume6 pages31–42 train the pooled letter/bigram/2000word order. Finnish sources are declared public reference-book OCR, not an unseen-fiction claim. All public URLs, normalized/raw hashes and seeds are retained. Gate seeds1198400000–3, matchednulls1198450000–3, parentnulls1198300000–3; development seeds1198100000+. The inherited4–7character window grammar and opening/copy/fork geometry remain a synthetic prior, not a claim about natural Eye prose.

DISCOVERY_CORRECTION1198 records that inherited administrative discovery also opened SOURCES1196/1197metadata outside the requested reservation-only allowance. No solver-result file, generated packet, engine or process was accessed. Required pending ledger handoffs were folded byte-exact. Future discovery was restricted; original metadata pins remain. This limited source-metadata scope error is disclosed rather than erased.

## Persistent engine and controls

S keeps A's shared q/h/occurrence requirements and all-cell phase-domain fixed point on the existing undo trail. Prefix unit assignments use allowed-letter masks; backtracking restores parent domains. Fixed-point conflicts and completely exhausted bounded searches may learn opening fact sets. Deletion minimisation removes a fact only after a clean-root fixed-point re-proof. Every later prefix checks the store before propagation. The B={pilot.get('B')}bounded search alternates MRV naming-domain branches and MRV next action-cell steps; exhausting the step allowance leaves the node open. Class nodes split space/vowels/consonants before letters. Word chunks try2000training words and every single-letter fallback; intermediate letters are ordinary unit facts. No language order proves a rejection. Depth12endpoints go to unchanged pinned A/G12 for full certification.

Twelve fresh reduced reset-spanning puzzles match independent brute-force full-prefix and complete legal-key sets with sharing on/off; the no-undo mutant disagrees. Another12fresh puzzles compare all three modes with sharing on/off and reversed schedules. Four forced split-run continuations preserve exact keysets, including serialized frontiers, cursor and learned facts. Both1188full-size true paths survive all12steps and suppliedG12returns1027/1027 with independent physical replay.

The first breadth-first collection reached only86distinct nogoods, so the required200-sample control was initially incomplete. CONTROL_REPAIR1198 preserves that receipt and the one bounded repair: fresh controls and random synthetic chunk traversal. The repaired collection supplies200sampled nogoods, each independently UNSAT under unchanged A; a cap receives the prescribed300s retry and never counts as proof. Re-proof receipts preserve all outputs.

Breadth-first committed unit-node timing (same fixed-point core, before the insufficient-sample collection repair): median **{med:.6f}s**,95th percentile **{p95:.6f}s** over **{len(timings)}** unit nodes.1195plant medians ranged1.198–5.174s in its initial depth profiles and near5s at most later levels. SPEED1198 has every reference median. S extension events exclude parent traversal/restoration and process startup;1195medians include full fresh calls and search. This is a practical timing comparison with different work, not an equal-effort speedup claim.

## Equal-time synthetic pilot and gate

Each mode/case receives180seconds including depth1cost calibration, tree work and unchanged G12certification. B=8. F_MAX=floor180/measured worst plant mean node cost, required to cover the measured depth1open count. Width cuts, if any, are explicit beams and supply no UNSAT evidence. Word chunks use depth-first scheduling with all single-letter fallbacks. The full profiles, per-depth timings/rates, checks/hits and true-prefix statuses are in PILOT1198. Its word-mode counts are node visits, which can revisit the same intermediate prefix. Report-only PILOT_PROFILE1198 supplies distinct prefix counts and last observed status by depth, and confirms both iid fallback trees die; the0/2plant-win decision is unchanged.

|mode|case|per-depth profile|nogoods|reuse hits|reuse/node|true prefix full SAT|
|---|---|---|---|---|---|---|
'''+ '\n'.join(pp)+f'''

Gate **{gate.get('status')}**, plants **{gate.get('plants',len(gate.get('per_plant_counts',[])))}**, nulls **{gate.get('nulls',0)}**, correct counts **{gate.get('per_plant_counts',[])}**. No supplied-crib success transfers to no-hint recovery. A skipped gate earns no owner-gate credit; failure is computational UNKNOWN for the broad model.

{frontier_summary(load('PILOT_PROFILE1198'))}\n\n## Frozen Eye legality census and absorbing tail

FREEZE1198 was committed and pushed before one import of the pinned public packet. Four seeded body-wise parent controls retain the24-cell E1/W1/E2 opening structure, histograms, copy windows and borders, with seed replay. Census B=0, all27children, no beam, shared minimised nogoods. Later calls resume the exact committed cursor/frontiers/store; completed work is retained. Only proved conflicts reject a prefix. Open counts are conservative at-visit upper bounds; a newly learned nogood is applied to an older frontier entry when it is revisited. A depth is RESOLVED only with no open and no unrun nodes. Work-complete propagation layers with open nodes do not establish exact legal-prefix counts.

|group|packet|depth|nodes/expanded|fixed point|nogood|bounded|open|unrun|RESOLVED|
|---|---|---|---|---|---|---|---|---|---|
'''+ '\n'.join(cc)+f'''

E1 verdict **{e1.get('label')}**; E4/W4/E5 verdict **{e4.get('label')}**. LP_OPENING_EXCLUDED1198 requires every Eye prefix dead at a resolved layer while all four controls keep an open prefix; any surviving/open/unrun Eye prefix prevents it. Scope is only this host/framing. No readable text appeared.

The absorbing tail extended E1 one depth at a time, then the20-cell E4/W4/E5 group, then alternated fresh English/Finnish1800swhole-packet interleaved R calls while full caps fit. Tail R calls **{len(tail)}**, threshold successes **{sum(t['grade'].get('success',False) for t in tail)}**. Remaining short time went into equal-budget exact census continuation rather than a shortened1800s call. RESEARCH_COMPLETE1198 records unused time and the closeout reserve.

Independent replay **{replay0.get('status')}**: {replay0.get('counts')}, {replay0.get('emitted_cells')}emitted cells, {replay0.get('seals')}input/output/event seals. All historical/frozen pins preserved. Generated bulk is ignored with SHA/size manifest and regeneration commands. Lane1 folds every available origin pending IDEA handoff byte-exact, updates IDEAS/README/the existing map node, runs map tests, staged artifact budget and diff checks, and commits/pushes.

No private fixture/scratch search, historical Eye answer, game/Steam/saves/login, external research post/contact, global installation, other-clone write, other-process intervention, system/power setting change or event-log access occurred. AGENTS.md was not expanded.

NEXT: {nexttask}
'''
 (ROOT/'notes/SIBPROP_20261108.md').write_text(text)
 summary=f'''<!-- BEGIN_DAILY_STEP1198 -->
## Daily summary — November 8, 2026, step 1198

We made the puzzle search reuse its work when it tries neighbouring opening guesses.
The small tests passed, and giving the right opening letters let us recover all 1,027 characters of both practice packets.
The search could not recover either practice message without opening letters, so we did not generate a fresh recovery test.
More opening checks on the Eye messages and four carefully shuffled copies left the puzzle rule unresolved.
No readable Eye text appeared, and the next useful task is to update only the calculations affected by each new guess.
<!-- END_DAILY_STEP1198 -->

'''
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes();body=re.sub(rb'<!-- BEGIN_DAILY_STEP1198 -->.*?<!-- END_DAILY_STEP1198 -->\n\n',b'',body,flags=re.S);rows=f'''

<!-- SIBPROP1198_ROWS -->
|Step|Hypothesis|Expected observation|Test|Result|Numerical receipt|
|---|---|---|---|---|---|
|1198 S|Propagation and proved conflicts can be reused between sibling opening guesses.|Exact small-puzzle keysets remain unchanged while node work becomes cheaper.|Independent brute force; sharing off; undo mutant; reversed order; split runs;200A re-proofs.|UNCLEAR for cipher recovery; implementation controls PASS.|12fresh reduced puzzles;36three-mode sharing pairs;4split runs;200/200UNSAT;2true paths/G12exact;median{med:.6f}s,p95{p95:.6f}s.|
|1198 pilot|Three no-hint branching orders can reach the planted opening cheaply.|At least1/2full planted keys with true opening retained, and both iid packets dead.|Letters/classes/words,180seconds per case; frozenB8 and cost-basedF_MAX.|UNCLEAR: {pilot.get('status')}; no fitted-recovery gate credit.|0/2full keys in every mode;F_MAX={[d['F_MAX'] for d in pilot.get('decisions',[])]};gate{gate.get('status')};fresh cases0.|
|1198 census|Shared proof propagation can refute a complete Eye opening layer beyond depth2.|Every Eye prefix dead at a resolved layer while all4parent controls keep open prefixes.|No-beam E1/W1/E2 then E4/W4/E5 census with equal per-case caps and serialized continuation.|UNCLEAR: E1{e1.get('label')};E4{e4.get('label')};no readable text.|{[(c['tag'],[(l['depth'],l['nodes'],l['open'],l['unrun']) for l in c['levels']]) for c in e1.get('cases',[])]}.|
|1198 tail|The same no-crib whole-packet tree can solve fresh bilingual plants under a longer cap.|At least1007/1027correct with legal full re-encryption and certified residual equivalence.|Fresh alternating English/Finnish1800secondR calls; outputs sealed before answers.|UNCLEAR: capped search does not exclude the host.|{len(tail)}calls;{sum(t['grade'].get('success',False) for t in tail)}threshold successes;no readable Eye text.|
Detailed evidence: [SIBPROP](SIBPROP_20261108.md).
''';ledger.write_bytes(summary.encode()+body+rows.encode())
 (ROOT/'README.md').write_text(f"# Noita Eye Messages\n\n**No readable Eye text appeared.** SIBPROP reuses propagation and proved conflicts across opening prefixes. Exact controls passed; no-hint pilot {pilot.get('status')}, fresh gate {gate.get('status')}. Deeper Eye and matched-null prefix censuses remain {e1.get('label')}; open nodes are unresolved.\n\n[Report](notes/SIBPROP_20261108.md) · [Prior CRIBTREE](notes/CRIBTREE_20261108.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: {nexttask}\n")
 mp=ROOT/'data/research-map.json';d=read(mp);node=next(v for v in d['nodes'] if v['id']=='copy-structure-admission-1163');node['observed']+=f" Step1198SIBPROP: controls{control.get('status')};200independentnogoodproofs;2truepaths/G12exact; pilot{pilot.get('status')}; gate{gate.get('status')}; E1{e1.get('label')}; E4{e4.get('label')}; no readable Eye text.";node['limits']+=' Shared-prefix proof propagation does not establish legality for open nodes; deeper finite opening censuses only concern the frozen binary LP host.';node['next']=nexttask
 if 'evidence' in node:node['evidence'].append(dict(label='SIBPROP persistent sibling tree and deeper opening census',path='notes/SIBPROP_20261108.md'))
 write(mp,d);mapchecks()
 allfiles=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='BULK_MANIFEST1198.json' and not p.name.startswith('close')];mf=G/'BULK_MANIFEST1198.json';write(mf,dict(files=allfiles));write(R/'GENERATED_MANIFEST1198.json',dict(manifest=pin(mf),files=len(allfiles),bytes=sum(p['bytes'] for p in allfiles),root=str(G.relative_to(ROOT)),regeneration='Fresh checkout with named historical inputs: sp1198_stage0.py; supervised sp1198_build.py; sp1198_extra_controls.py; sp1198_controls.py; sp1198_resume_controls.py; sp1198_run.py; sp1198_close.py. Historical control collection/repair versions are retained by stage commits. Audit: supervised sp1198_audit.py. Public sources and seeds in SOURCES/RESERVATIONS.',dependencies='Python3.12,numpy,clang++; one library thread; inherited1195libproc supervisor.'))
 monitors=[json.loads(l) for l in (G/'CHILDREN1198.jsonl').read_text().splitlines()];write(R/'SUPERVISOR1198.json',dict(calls=len(monitors),all_reaped=all(m['reaped'] for m in monitors),reasons=dict(collections.Counter(m['reason'] for m in monitors)),peak_rss_MiB=max(m['peak_rss_bytes'] for m in monitors)/2**20));clock('closeout_complete',unused_minutes=unused);checkpoint('final independent replay ledger folds report research map and artifact checks')
if __name__=='__main__':main()
