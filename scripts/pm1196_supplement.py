"""Closeout presentation and manifests; no decoder calls or Eye fitting."""
from pm1196_common import *
def main():
 clock('supplement_before')
 f=read(R/'FREEZE1196.json')
 for p in f['code']+f['binaries']:assert pin(ROOT/p['path'])==p,('FROZEN_SCIENCE_DRIFT',p['path'])
 rr=read(R/'REFLECTION_REPLAY1196.json');assert rr['status']=='PASS'
 for row in rr['rows']:
  for name in('input','output','source_output'):assert pin(ROOT/row[name]['path'])==row[name]
 children=[json.loads(line)for line in(R/'CHILDREN1196.jsonl').read_text().splitlines()];assert all(c['reaped']for c in children)
 resource=read(R/'RESOURCES1196.json');oldcount=resource['monitored_children'];resource.update(monitored_children=len(children),peak_rss_bytes=max(c['peak_rss_bytes']for c in children),reasons=dict(collections.Counter(c['reason']for c in children)));write(R/'RESOURCES1196.json',resource)
 request=read(R/'REQUEST_DRAFT_1196.json');request['recommended_refinement_before_new_freeze']='Validate a frozen language-based choice between the identity and legal e=1 alphabet reflection before the fresh bilingual R gate. This is a proposal; current decoder, budgets and all grades remain unchanged.';request['reflection_evidence']=pin(R/'R_NAMING_AMBIGUITY1196.json');request['reflection_replay']=pin(R/'REFLECTION_REPLAY1196.json');write(R/'REQUEST_DRAFT_1196.json',request)
 next_task='Freeze a power-1 reflection-aware M1-3 R selector and run the drafted 1,800-second bilingual owner gate.'
 p=ROOT/'notes/PHASEM1_20261108.md';s=p.read_text()
 s=s.replace(f'All **{oldcount}own children are reaped**',f'All **{len(children)} own children are reaped**')
 # Spacing changes apply to prose only, with identifiers/paths preserved.
 s=re.sub(r'(\d)(?=[a-z])',r'\1 ',s)
 for a,b in [('atboth','at both'),('inevery','in every'),('perr=3/r=6','per host at r=3/r=6'),('at1800','at 1800'),('of12600','of 12600'),('the27','the 27'),('all8','all 8'),('all4','all 4'),('All4','All 4'),('All24','All 24'),('the25','the 25'),('the49','the 49'),('all9','all 9'),('R300','R 300'),('M1-3 retains489','M1-3 retains 489'),('M1-6 retains516','M1-6 retains 516'),('matched300','matched 300'),('exact1189English','exact 1189 English'),('Historical1189English','Historical 1189 English'),('recorded0.322','recorded 0.322'),('and0 naming','and 0 naming'),('45,824/43,008 branches','45,824/43,008 branches')]:s=s.replace(a,b)
 for a,b in [('each,6GiB','each, 6 GiB'),('Stages0','Stages 0'),('at49','at cell 49'),('unchanged1186','the unchanged 1186 engine'),('is1027/1027','is 1027/1027'),('time185','time 185'),('Exposed300','Exposed 300'),('at180','at 180'),('all27','all 27'),('each20','each 20'),('everybody','every body'),('first49E1/W1 cells','first 49 E1/W1 cells'),('BANK1193,1189LEGACYmenu','BANK1193, 1189 LEGACY menu'),('165.98MiB','165.98 MiB'),('per own child','per own child'),('supplies12','supplies 12'),('the two120','the two 120'),('All **96own','All **96 own')]:s=s.replace(a,b)
 s=s.replace('12 per host at r=3/r=6;12 cross49','12 each at r=3 and r=6; 12 cross cell 49')
 s=s.replace('independent literal enumerator','independent literal enumerator')
 s=s.replace('Exact rank **None**','Exact rank **unresolved**')
 s=re.sub(r'\[(\d+), None\]',r'[\1, ∞)',s)
 s=s.replace('The two120 s','The two 120 s').replace('The two M1-6 English R 300 s','The two M1-6 English R 300 s')
 s=s.replace('If the49-cell power probe failed, the census and Eye access were skipped under new2034.','Both 49-cell probes passed, so the frozen branch admitted this census.')
 s=s.replace('If the 49-cell power probe failed, the census and Eye access were skipped under new2034.','Both 49-cell probes passed, so the frozen branch admitted this census.')
 s=s.replace('No new independent cipher SIGNAL or Tier2 promotion.','No new independent cipher SIGNAL or Tier 2 promotion.')
 supplement='''The R tail returned 10 legal texts, with nine exact recoveries and one 73/1,027-character recovery. It has no matched fresh R gate and earns no gate credit.

Two poor R recoveries expose an exact model naming ambiguity. For source power 1, replacing each token a by 26−a, setting u′=−u mod83, c′=c+28u mod83, and reflecting tau's letter indices preserves every emitted site and clock. The exposed English result had only 46/1,027 correct characters but was the complete alphabet reflection. The tail Finnish result had 73/1,027 correct and agreed with that reflection in 1,026 positions. Independent literal replay of the two derived reflected keys passes all 2,054 cells; their character counts are 1,027 and 1,026. These posthoc diagnostics change no solver result, owner-gate grade or Eye result. [Naming ambiguity](../results/phasem1_1196_20261108/R_NAMING_AMBIGUITY1196.json) and [derived-key replay](../results/phasem1_1196_20261108/REFLECTION_REPLAY1196.json) preserve the witnesses.

The prior AF result already certified an Eye prefix of 270 cells, as recorded in the pinned COLDECAY report. Setting every tau to zero embeds that family in both M1 hosts, so the inherited bound remains valid. The frozen census table reports its own 192-cell certificate and conservative solver-only ranks; it does not revise the inherited bound.

Another full 1,800-second pair could not finish before the 11:39:17 UTC research cutoff after the last admitted pair. The unused time includes the mandatory 25-minute closeout reserve and the remaining interval too short for another full call.
'''
 base=s[:s.rfind('\nNEXT:')]
 if '\nThe R tail returned 10 legal texts' in base:base=base[:base.index('\nThe R tail returned 10 legal texts')]
 s=base+'\n'+supplement+'\nNEXT: '+next_task+'\n'
 lines=[]
 for line in s.splitlines():
  if line.startswith('|')and lines and lines[-1]and not lines[-1].startswith('|'):lines.append('')
  lines.append(line)
 p.write_text('\n'.join(lines)+'\n')
 pending=ROOT/'notes/pending/step1196_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True);body=pending.read_text();table=body[body.index('|ID|'):body.rfind('\nNEXT:')]
 table=table.replace('probe CERTIFIED49; rank [1, 9]','probe certified 49; Eye certified 192; rank [1, 9]')
 if '|1196-RNAME|'not in table:table=table.rstrip()+'\n'+'|1196-RNAME|1|Power-1 global letter reflection|PROVED SYNTHETIC AMBIGUITY|R grades 46/1027 and 73/1027 remain failures; derived legal reflections recover1027/1026 and independently re-encrypt2054cells; no gate credit|\n'
 for a,b in [('24caught','24 caught'),('2proved','2 proved'),('atboth','at both'),('supplied1027','supplied 1027'),('282.669s','282.669 s'),('280.656s','280.656 s'),('recover1027','recover 1027'),('encrypt2054cells','encrypt 2054 cells')]:table=table.replace(a,b)
 pending.write_text('PHASEM1 passed 24 exhaustive M1 control comparisons, and the original engine narrowly won the matched speed pilot. The fresh M1-3 G12 gate passed 4/4, the Eye census certified 192 cells with rank 1–9 unresolved, and the R tail returned 10 legal texts with 9 exact recoveries; no readable Eye text appeared.\n\n'+table+'\nNEXT: '+next_task+'\n')
 manifest=read(R/'GENERATED_MANIFEST1196.json');manifest['files']=[pin(q)for q in sorted(G.rglob('*'))if q.is_file()];manifest['regeneration']+=['PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/pm1196_reflection_replay.py','PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/pm1196_supplement.py'];manifest['regeneration']=list(dict.fromkeys(manifest['regeneration']));write(R/'GENERATED_MANIFEST1196.json',manifest)
 now=dt.datetime.now(dt.timezone.utc);finish=read(R/'FINISH1196.json');finish.update(supplement_utc=now.isoformat(),final_charged_awake_seconds=(now-START).total_seconds(),final_unused_seconds=(DEADLINE-now).total_seconds(),report=pin(p),pending=pin(pending),resources=resource,additional_derived_keys_replayed=2,additional_derived_cells_replayed=2054,original_science_pins_unchanged=True);write(R/'FINISH1196.json',finish)
 write(R/'RUN_STATE1196.json',dict(stage='COMPLETE',utc=now.isoformat(),Eye_bytes_read=True,charged_awake_seconds=(now-START).total_seconds(),unused_seconds=(DEADLINE-now).total_seconds(),report=pin(p)))
 clock('supplement_complete');checkpoint('document reflection ambiguity replay and preserved AF bound; final handoff')
if __name__=='__main__':main()
