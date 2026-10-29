"""Deterministic scientific report, independent of later historical exposure."""
import pathlib,csv,json,collections,sys
from pipeline import dump,canonical,verdict
HERE=pathlib.Path(__file__).resolve().parent

def generate(dest):
 finite=[{k:(int(v) if k!='mode' else v) for k,v in x.items()} for x in csv.DictReader((dest/'finite/finite.csv').open())]
 hist=list(csv.DictReader((dest/'finite/finite_hist.csv').open()));trans=json.loads((dest/'transport/SUMMARY.json').read_text());templ=json.loads((dest/'templates/TEMPLATES.json').read_text())
 for r in finite:assert r['paths']==r['A']**(4+r['depth'])
 longest=[]
 for r in finite:
  H={6:10,7:7,8:6,9:6}[r['N']]
  if r['depth']==H:longest.append(r)
 for r in longest:
  hs=[h for h in hist if int(h['N'])==r['N'] and h['mode']==r['mode'] and int(h['guard'])==r['guard'] and int(h['burn'])==r['burn']]
  for metric in ['visited','raw','effective','all_letter']:assert sum(int(h['count']) for h in hs if h['metric']==metric)==r['paths']
 for r in finite:
  if r['mode']=='K0' or (r['guard']==0 and r['burn']==3):assert r['visited_conflicts']==r['raw_bank_failures']==r['all_letter_conflicts']==0
 pooled={}
 for r in trans['tables']:
  b=(r['mode'],r['guard'],r['control'],r['burn']);g=pooled.setdefault(b,{'paths':0,'visited_conflicts':0,'raw_bank_failures':0,'effective_bank_failures':0,'all_letter_conflicts':0,'censored':0,'guard_activations':0,'selected_changes':0,'doubles':0,'survival24':0,'survival48':0,'survival96':0,'first_conflict_hist':collections.Counter(),'raw_first_hist':collections.Counter(),'effective_first_hist':collections.Counter(),'all_letter_first_hist':collections.Counter()})
  for f in g:
   if isinstance(g[f],dict):g[f].update(r[f])
   else:g[f]+=r[f]
  if r['control']=='global_complete_state' or r['mode']=='K0' or (r['guard']==0 and r['burn']==3):assert r['visited_conflicts']==r['raw_bank_failures']==r['all_letter_conflicts']==0
  if r['pair']==0 and r['control']=='ordinary':assert r['visited_conflicts']==0
 pooled=[dict(mode=k[0],guard=k[1],control=k[2],burn=k[3],**v) for k,v in sorted(pooled.items())]
 ce=any(r['mode']=='LF4' and r['guard']==1 and r['burn']==3 and r['visited_conflicts']>0 for r in longest)
 combined={'verdict':verdict(True,True,ce),'finite_longest':longest,'finite_all_depths':finite,'finite_first_histograms':hist,'template':templ,'transport_pooled':pooled,'transport_key_events':trans['key_events'],'transport_paths':trans['paths'],'transport_characters':trans['physical_characters'],'readable_unknown_text':False,'recovery_credit':0}
 dump(dest/'SCIENTIFIC_TABLES.json',combined)
 physical=json.loads((HERE/'generated/barrier_v3/BARRIER.json').read_text())['reachable_witness'];dump(dest/'SMALLEST_WITNESS.json',physical)
 text=['# LF4 guard covariance red team — new measurements sealed before historical comparison','',f"Verdict: **{combined['verdict']}**. No readable unknown text appeared or was sought. Synthetic supplied natural text is used only to probe physical covariance.",'Complete-state global face equivariance is proved when the persistent deck AND previous face transform together and reader histories agree. Common right actions alone keep E D^-1 constant. With temporary previous-face exclusion, three shared inputs synchronize histories but do not guarantee previous-face compatibility; selecting a new transient-bank map does not generally survive restoration before the persistent update.','The smallest reference-toy witness uses N6/A2, prefixes00 and01, common000101, outputs020130 and323212. After burn3,130 versus212 requires1→2 and0→2. The conflicting common ticks are3 and5 (zero based). Full states and independent inverse replay are preserved in SMALLEST_WITNESS.json. This refutes an unconditional settling statement, not the stated complete-state theorem, empirical floors, or every deck family.','## Finite reachable census','Every ordered pair of length-two prefixes from identity reset and every common word through the prescribed length were enumerated. Counts below are longest-word paths; every shorter depth and exact first-failure distribution is in SCIENTIFIC_TABLES.json. There is no face-symmetry weighting in this census.','|N/A|mode|guard|burn|paths|visited conflicts|raw bank failures|fixed effective bank failures|all-letter conflicts|','|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for r in longest:text.append(f"|{r['N']}/{r['A']}|{r['mode']}|{r['guard']}|{r['burn']}|{r['paths']}|{r['visited_conflicts']}|{r['raw_bank_failures']}|{r['effective_bank_failures']}|{r['all_letter_conflicts']}|")
 text+=['','## Fixed32-tick template','Relative-face counts weight each uniquely simulated prefix-pair representative by N!, justified by complete-state face equivariance and physically tested with nonidentity relabellings. Those weighted counts are not independent simulated paths.','|N/A|LF4 guard|burn|unique paths|visited conflicts|relative weight|weighted conflicts / paths|','|---|---:|---:|---:|---:|---:|---:|']
 for r in templ['tables']:
  if r['mode']=='LF4':text.append(f"|{r['N']}/{r['A']}|{r['guard']}|{r['burn']}|{r['unique_paths']}|{r['visited_conflicts']}|{r['relative_face_weight']}|{r['weighted_visited_conflicts']}/{r['weighted_paths']}|")
 text+=['',f"Local complete-state symmetry: {templ['local_symmetry_mismatches']} mismatches / {templ['all_letter_local_symmetry_cells']} explicitly checked all-letter cells; {templ['physical_nonidentity_relative_relabel_checks']} nonidentity complete-right relabelling paths. This is a different premise from unrelated reachable prefix starts.",'## N83 transport','32 fresh keys16EN/16FI; four fixed prefix-length pairs, independent natural prefixes and common96-token suffix. Actual key arrays and text are shared across LF4/K0 and guard comparisons. There are128 ordinary copied-word paths per arm and128 complete-left globally relabelled controls per arm,1024 serialized paths overall. Horizon columns count survival to common ticks24/48/96; burn3 reinitializes only the counter and contains21/45/93 emissions at those horizons.','|mode|guard|control|burn|paths|visited conflicts|raw bank fail|effective fail|all-letter conflict|survive24/48/96|guards / selected changes|doubles|','|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|---:|']
 for r in pooled:text.append(f"|{r['mode']}|{r['guard']}|{r['control']}|{r['burn']}|{r['paths']}|{r['visited_conflicts']}|{r['raw_bank_failures']}|{r['effective_bank_failures']}|{r['all_letter_conflicts']}|{r['survival24']}/{r['survival48']}/{r['survival96']}|{r['guard_activations']}/{r['selected_changes']}|{r['doubles']}|")
 text+=['','Full distributions, key-level event counts, language splits, censoring and length-pair breakdowns are retained in the tables and transport SUMMARY.json. Guard-off adjacent equalities are allowed and counted. Bank failures on unvisited letters can coexist with a surviving realized map; a local symmetry identity can coexist with conflicts between unrelated reachable states.','These are descriptive dependent paths, not a powered reader/family test, natural-source fit, floor screen, mechanism selection, Eye likelihood, readable-text inference or recovery-gate result. Only two public books and one inherited key prior are represented. Definition-only factories are shared, limiting implementation independence. Physical engines, counters, finite census and finalizer are new.','The complete serialized barrier and pilot precede main; all finalizer verdict branches and isolated rehashed semantic faults were exercised. The full new scientific tables, witnesses and this report are sealed before opening328 covariance/checker details. Historical comparison cannot retroactively repair old claims.']
 (dest/'SCIENTIFIC_REPORT.md').write_text('\n\n'.join(text)+'\n')
 return combined
if __name__=='__main__':generate(pathlib.Path(sys.argv[1]))
