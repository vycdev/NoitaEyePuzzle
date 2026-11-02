"""Lane1 ledger/README/map integration; no experiment or foreign-result reads."""
from runtime900 import *
from deliver900 import NEXT
import re
def normalize_body(path,body):
 def link(m):
  target=m.group(1)
  if target.startswith('notes/'):return ']('+target[6:]+')'
  if target.startswith('results/'):return '](../'+target+')'
  stem,sep,anchor=target.partition('#');resolved=(path.parent/stem).resolve()
  if resolved.is_file()and resolved.is_relative_to(ROOT/'notes'):
   return ']('+str(resolved.relative_to(ROOT/'notes'))+(sep+anchor if sep else'')+')'
  return m.group(0)
 return re.sub(r'\]\(([^)]+)\)',link,body)
def run():
 checkpoint('housekeeping_before');f=read(D/'FINAL.json');ct=read(D/'CONTROLS.json');p=read(D/'PILOT.json');ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();prior=read(D/'HOUSEKEEPING.json')if(D/'HOUSEKEEPING.json').exists()else dict(folds=[])
 folded=prior['folds'][:]
 for path in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=path.read_bytes();body=raw.decode();h=hashlib.sha256(raw).hexdigest();marker='<!-- step900 pending '+h+' -->'
  if marker not in text:
   normalized=normalize_body(path,body)
   text+='\n\n'+marker+'\n## Ready handoff folded by step900: '+path.name+'\n\nOriginal SHA256 `'+h+'`; integrated administratively without rerunning or promoting its research.\n\n'+normalized.rstrip()+'\n'
  folded.append(dict(path=str(path.relative_to(ROOT)),sha256=h,original_body=body,administrative_only=True));path.unlink()
 for record in folded:
  old=re.sub(r'\]\(notes/','](',record['original_body']);old=re.sub(r'\]\(results/','](../results/',old)
  text=text.replace(old,normalize_body(ROOT/record['path'],record['original_body']))
 summary=['We tested sixteen measurements of repeated symbols that stay the same when every symbol is renamed.',
 'Ten of the measurement recipes were new, and the checks deliberately mixed public book text with fresh artificial card keys.',
 f'The known positive comparison passed, every same-machine comparison stayed within its allowed range, and all four deliberately broken cases were caught.',
 ('None of the new measurements passed the required test on both source variants, so the larger study and the Eye comparison stopped.'if not any(p['passing'].values())else'The frozen pilot and fresh main results are recorded with their separate source and control requirements.'),
 'No readable unknown text appeared, and the next task is to test whether the small-key machine’s weak difference comes from the card positions it reads or its shuffle rules.']
 marker='<!-- step900 marathon54 -->'
 if marker not in text:
  lines=['## Daily summary — November 2, 2026 (UTC), step900','',*summary,'',marker,'## Step900 — Marathon54: new relabel-invariant observables','',
   '|Date / Tier / ID|Hypothesis / expected observation and test|Result and numbers|Scope|','|---|---|---|---|']
  for line in(D/'PROPOSALS.md').read_text().splitlines():
   if not re.match(r'\|O\d\d/',line):continue
   parts=line.split('|');name=parts[1].split('/')[0];definition=parts[2];nearest=parts[3];forecast=parts[4]
   cells=[(c,t,by[name])for c,ts in p['tables'].items()if c!='REPORT'for t,by in ts.items()];c,t,v=max(cells,key=lambda x:x[2]['AUC']);result='UNCLEAR'if ct['final']['label']!='CONTROLS_OK'else'NOTHING'if not v['passes']else'UNCLEAR'
   lines.append(f'|2026-11-02 / Tier1 /900-{name}|{definition} Expected: {forecast}|{result}; best graded held-out AUC {v["AUC"]:.6f} ({c}/{t}); minimum arm two-bit power {100*v["power_min"]:.2f}%.|{nearest} [Proposal](../results/marathon54_20261102/PROPOSALS.md); finite source/key priors only.|')
  lines += [f'|2026-11-02 / Tier1 /900-controls|Known text-independent CL1 differs from I_ARC; same-machine fresh keys do not; four faults fail.|{ct["final"]["label"]}; S2 positive AUC SB3L {ct["positive_best"]["SB3L"]["AUC"]:.6f}, FSL {ct["positive_best"]["FSL"]["AUC"]:.6f};0/34 null failures;4/4 faults;32×32 relabellings.|S2 control-only addendum during generation before comparison numbers; two pre-number construction repairs, fresh final cohort. [Report](MARATHON54_20261102.md).|',
   f'|2026-11-02 / Tier1 /900-pilot|Fresh256 train+256 held-out/arm/text; single-packet>=2-bit evidence correct on>=60% of each arm; AUC>=.75.|KW {f["labels"]["KW"]}; SMALL {f["labels"]["SMALL"]};{p["packets"]:,} pilot packets; passing {p["passing"]}.|KW requires both sources and natural/A22 replication; report-only K0P earns no weight. [Pilot](../results/marathon54_20261102/PILOT.json).|',
   f'|2026-11-02 / Tier1 /900-placement|Only a successful frozen pilot/main allows one committed Eye-statistic computation.|Eye reads {f["raw_eye_reads"]}; no readable unknown text, key fit, recovery-gate credit or automatic family exclusion.|Main/placement protocol stop recorded explicitly when gated; no LR or central/misfit placement invented. [Freeze](../results/marathon54_20261102/FREEZE.json).|',
   f'|2026-11-02 / Tier1 /900-rebuild|Separate literal counters, independent decode/re-encrypt and every label rebuilt from saved rows.|PASS;{f["recount_packets"]} recounted packets;{f["primary_packets"]:,} primary full packet decodes; all labels rebuilt.|One author, separate implementation and shared framing. [Recount](../results/marathon54_20261102/RECOUNT.json); [Rebuild](../results/marathon54_20261102/REBUILD.json).|',
   '|900-U1 / unstarted|'+NEXT+'|UNSTARTED.|Single best next agent-only task; no new run started here.|','']
  block='\n'.join(lines)+'\n'
  for a,b in [('Fresh256','Fresh 256'),(';0/34','; 0/34'),(';4/4','; 4/4'),(';32×32','; 32 × 32'),(';576','; 576'),(';11,264','; 11,264'),(';7,168','; 7,168')]:block=block.replace(a,b)
  text=block+text
 ledger.write_text(text)
 best=f['best_heldout'];ranges={c:max(r['AUC']for r in best if r['contrast']==c)for c in ('KW','KW_DOOR','SMALL')}
 brief=['# Noita Eye Messages','', '**Unsolved; no readable Eye text or key recovered.** Marathon54 tested16 relabel-invariant observables,10 new exact recipes, on fresh synthetic packets.','',
  f'Controls passed: CL1/I_ARC benchmark AUC {ct["positive_best"]["SB3L"]["AUC"]:.4f}/{ct["positive_best"]["FSL"]["AUC"]:.4f}; all34 same-machine null checks passed;4/4 injected faults caught. Pilot best held-out AUCs: natural K/W {ranges["KW"]:.4f}, A22 replica {ranges["KW_DOOR"]:.4f}, B2/I_ARC {ranges["SMALL"]:.4f}.','',
  f'Final labels: **KW {f["labels"]["KW"]}; SMALL {f["labels"]["SMALL"]}**. Eye reads: {f["raw_eye_reads"]}. [Full report and limits](notes/MARATHON54_20261102.md). Historical qualifications remain in the [ledger](notes/IDEAS.md) and [research map](research-map.html).','']
 if folded:brief += [f'Lane1 also folded {len(folded)} ready handoffs covering small-key recovery and record-window reviews. Their recorded stops remain intact, including failed recovery/readability checks and blocked or disagreeing rebuilds; integration adds no replay or credit.','']
 brief += ['NEXT: '+NEXT];brieftext='\n'.join(brief)+'\n'
 for a,b in [('tested16','tested 16'),('observables,10','observables, 10'),('all34','all 34'),(';4/4','; 4/4')]:brieftext=brieftext.replace(a,b)
 (ROOT/'README.md').write_text(brieftext)
 path=ROOT/'data/research-map.json';mp=json.loads(subprocess.check_output(['git','show','HEAD:data/research-map.json'],cwd=ROOT));node=next(n for n in mp['nodes']if n['id']=='family-discrimination-round-two');tag='Step900 Marathon54'
 addition=f'{tag}:16 relabel-invariant observables/10 scopedNEW; controls pass including S2-only positive AUC .994713/.998795 and0/34 null failures,4/4 faults;7168 pilot packets. Best AUC KW {ranges["KW"]:.6f}, A22 {ranges["KW_DOOR"]:.6f}, B2 {ranges["SMALL"]:.6f}; final KW {f["labels"]["KW"]}, SMALL {f["labels"]["SMALL"]}; Eye reads{f["raw_eye_reads"]}. No readable unknown text, key fit, recovery gate or family exclusion.'
 if tag not in node['observed']:node['observed']+=' '+addition
 if tag not in node['limits']:node['limits']+=' '+tag+' tests a finite scalar battery, not an information-theoretic ceiling. S2 benchmark was added prospectively to analysis during packet generation and carries no graded weight. Two pre-number construction repairs, whole fresh control regeneration and discarded prior cohort preserved. A22 EN uses character-preserving FI folding and differs from887 A23. Inherited REAL geometry and public priors are Eye-exposed; no raw Eye access after failed gates.'
 node['next']=NEXT+' Only on new owner/orchestrator direction.'
 ev=dict(path='notes/MARATHON54_20261102.md',label='Step900 Marathon54: frozen observables, controls, pilot and gated Eye placement')
 if not any(x['path']==ev['path']for x in node['evidence']):node['evidence'].append(ev)
 hist=addition+f' Lane1 administratively folded {len(folded)} ready pending summaries verbatim apart from local-link normalization; original source bodies/hashes are in HOUSEKEEPING.json. No replay, independent completion or cadence credit from folding.'
 entry=next((e for e in mp['history']if e['summary'].startswith(tag)),None)
 if entry:entry['summary']=hist
 else:mp['history'].insert(0,dict(date='2026-11-02',summary=hist))
 for record in folded:
  tag='Step900 administrative fold of '+Path(record['path']).name
  if not any(e['summary'].startswith(tag)for e in mp['history']):mp['history'].insert(1,dict(date='2026-11-02',summary=tag+'; original pending SHA256 '+record['sha256']+'. Preserved source summary, no replay or promotion:\n'+record['original_body']))
 mp['updated']='2026-11-02';path.write_text(json.dumps(mp,ensure_ascii=False,indent=2)+'\n')
 write(D/'HOUSEKEEPING.json',dict(folds=folded,own_rows=16,scientific_other_result_reads=0,map_node_updated=node['id'],AGENTS_changed=False,daily_summary_sentences=summary))
 checkpoint('housekeeping_complete',folds=len(folded))
if __name__=='__main__':run()
