from common884 import *
def ledger():
 clock('ledger_before');final=read(D/'FINAL.json');a=read(D/'TABLES.json');b=read(D/'B_CURVE.json');wrong=read(D/'B_WRONG_TABLES.json');path=ROOT/'notes/IDEAS.md';old=path.read_text();folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  body=p.read_text();old+='\n\n<!-- step884 administrative pending fold: '+p.name+' -->\n'+body.rstrip()+'\n';folded.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)));p.unlink()
 rows=[]
 for arm in ('REF','CL9','CL3','CL1','CONJ','WALK','KEYW','SEED'):
  cells=[]
  for text in ('SB3L','FSL'):
   z=a['summary'][arm+'_'+text+'/all'];cells.append(f"{text} LATE5/CMm5={z['events']['LATE5']}/{z['events']['CMm5']}; medianS2/R={z['median']['S2']:g}/{z['median']['R']:g}")
  rows.append(f"|2026-11-02 / Tier1 /884-{arm}|Frozen {arm} lawful action-row schedule on rotating-naming I_ARC, paired SB3L/FSL, 128plants/text; own nulls64when nonREF.|UNPOWERED, pilot descriptive: {'; '.join(cells)}. [Report](KEY_SCHEDULE_LABELS_20261102.md).|No primary1024main, Eye fit, weight change or recovered bits; SEED never enters recipe labels.|")
 rows += [
  '|2026-11-02 / Tier1 /884-controls|Exact independent decoding and physical re-encryption; real-final-label faults; independent observer and serialized recount.|1024full-size keys/1051648characters,0doubles;11A+6Bfaults caught;519independent blocks and2944all-nine-cycle audits agree;16balanced historical sources replay.|Synthetic capability only; harmless launch/JSON/clock/cache fixes and filename-only discovery disclosed. [Receipts](../results/key_schedule_labels_20261102/REPAIRS.json).|',
  '|2026-11-02 / Tier1 /884-power|2000whole-rule plug-in replicates, literal halfREF alternative, shared randomREF and two-sample CP ratio test.|Power ONE_ROW/RECIPE/CLASSES/ROWS=.5515/.982/0/0, below.80required. Main gate remains closed.|Boundary/precedence limitation; no favorable posthoc alternative or relaxed threshold. [Power](../results/key_schedule_labels_20261102/A_POWER.json).|',
  '|2026-11-02 / Tier1 /884-LU-tiny|Known actions, bank and origin; unknown initial label permutation, exact matching and backward paths.|Independent complete catalogues retain exactly1/0/1/0/372/322/42/6witnesses;4/4full-size L4pilot exact.|No language, source equalities or action search. [Tiny receipts](../results/key_schedule_labels_20261102/B_TINY.json).|',
  f"|2026-11-02 / Tier1 /884-labels|Four EN/FI plants each of GIBBS and literal PLAIN; nestedL,300s/case,98%plus exact re-encryption.|{b['label']}; UNLOCK GIBBS={b['unlocks']['GIBBS']}, PLAIN={b['unlocks']['PLAIN']}; first failureL48each2/4. [Curve](../results/key_schedule_labels_20261102/B_CURVE.csv).|Cap is UNKNOWN; known actions/bank/origin supplied; no Eye recovery-gate credit.|",
  f"|2026-11-02 / Tier1 /884-wrong|Four further plants,64wrong legal CONJ/SEEDcandidate tables; all83labels unknown,30s/case.|Refuted{wrong['refuted']}/64; caps{wrong['censored']}; SAT{wrong['sat']}; median{wrong['median_seconds']:.6g}s. [Rows](../results/key_schedule_labels_20261102/B_WRONG_TABLES.csv).|Loop extrapolations are capped costs, not exhaustive feasibility claims; no seed/WALKloop run.|",
  '|884-U1 / unstarted|Freeze off-boundary power alternatives and reachable-label definitions before a fresh recipe pilot/main.|UNBUILT; not started.|Single best next agent-only task.|',
  '|884-U2 / unstarted|Incremental initial-label occurrence paths in LU with complete catalogue retention.|UNBUILT; not started.|No language or independent-action search.|',
  '|884-U3 / unstarted|Finite recipe-parameter inference with supplied labels/bank after a powered recipe study.|UNBUILT; not started.|Does not reopen independent per-letter actions.|',
  '|884-U4 / unstarted|Source replication without Eye-derived site constraints.|UNBUILT; not started.|No Eye key fitting or881/882dependency in this step.|'
 ]
 daily='''## Daily summary — November 2, 2026 (UTC), step884

We tested eight ways to generate the shuffle rules, including recipes that reuse only one short key.
The trial used128artificial message sets per option and text type, but the required statistical power check failed, so the main comparison did not run.
When all shuffle rules were supplied, all four test cases of each source type recovered the text with up to32unknown deck labels.
At48unknown labels each source succeeded in only two of four cases, and the separate wrong-table check refuted'''+str(wrong['refuted'])+'''of64candidates within its limits.
No Eye message was read or fitted, and no readable text appeared outside planted messages.

<!-- step884 key-schedule-labels -->
## Step884 — Short shuffle recipes and deck-label recovery

|Date / Tier / ID|Question / method|Result / evidence|Scope|
|---|---|---|---|
'''+ '\n'.join(rows)+'\n\nPosthoc:half-rate rule exposed875/877;recipes used known pool sizes;Lladder after883. The nearest structured-key prior is406, followed by419, both K0/fixed naming; the map’s common-action fixed-hold exclusion does not transfer. No family weights or owner gate changed.\n\n'
 import re
 daily=re.sub(r'(?<=\d)(?=(?!e[+-]?\d)[a-z])',' ',daily);daily=re.sub(r'\b(of|up to|At|step|Step|used|within)(?=\d)',r'\1 ',daily)
 assert '<!-- step884 key-schedule-labels -->'not in old and '<!-- step 884 key-schedule-labels -->'not in old,'avoid duplicate ledger insertion'
 daily=daily.replace('<!-- step 884 key-schedule-labels -->','<!-- step884 key-schedule-labels -->').replace('refuted0','refuted 0')
 path.write_text(daily+old);write(D/'PENDING_FOLD.json',dict(folded=folded,administrative_only=True));checkpoint('ledger_complete',folded=len(folded))
def manifest():
 clock('manifest_before');rows=[]
 for p in sorted(G.rglob('*')):
  relative=p.relative_to(G)
  if p.is_file()and p.suffix!='.log'and not({'tmp','cache'}&set(relative.parts)):rows.append(dict(**pin(p),symlink=p.is_symlink(),target=str(p.resolve())if p.is_symlink()else None))
 write(D/'GENERATED_MANIFEST.json',dict(files=rows,bytes=sum(x['bytes']for x in rows),count=len(rows),excluded='transient tmp/, cache/, and debug .log files; no numerical outputs excluded',reproduction='See REPRODUCE.md',public_inputs_read_only=True))
 # Commit pins of the actual source versions rather than rewriting old receipts.
 paths=['results/arc_solver_ladder_20261102/physical867.py','results/reader_split_20261102/MAIN_COMPACT.json','results/naming_window_20261102/source879.py','results/solver_learning_20261102/PI.cpp','results/solver_learning_20261102/source880.py','results/language_beam_20261102/pilot883.py','results/marathon51_20261102/observer876.py','results/marathon51_20261102/recount876.py','results/marathon51_20261102/EYE_COMPARATOR.json','results/map_corner_redteam_20261031/source759.py']
 write(D/'INPUT_PINS.json',dict(repository_base='15ebdbcff0d2de2a30cb142d22f103f8a95efde6',historical=[pin(ROOT/p)for p in paths],protocol=pin(D/'PROTOCOL.md'),bulk_source_models=read(D/'SOURCE_MODELS.json'),no_raw_eye_input=True))
 write(D/'CODE_PINS.json',{p.name:pin(p)for p in D.iterdir()if p.suffix in('.py','.cpp','.md')})
 checkpoint('manifest_complete',files=len(rows),bytes=sum(x['bytes']for x in rows))
if __name__=='__main__':
 if sys.argv[1]=='ledger':ledger()
 elif sys.argv[1]=='manifest':manifest()
