from common import *
from report import bundle,render
import csv

def run():
 checkpins();clock('before compact receipts and final report')
 b=bundle();report=render(b);target=ROOT/'notes/MARATHON23_LATE_RETURNS_NO_READER_20261030.md';target.write_text(report)
 rebuilt=render(json.loads(json.dumps(bundle())));assert rebuilt==target.read_text()
 cat=b['catalog'];v=b['verdict'];selected=b.get('selection',{}).get('selected',[])
 pilot=b.get('pilot');main=b.get('main');source=main or pilot
 fields=['stage','id','trial','language','control','S2','E8',*FLOORS,'triangle_failures','max_triangle_overlap','joint','doubles']
 with (OUT/'CASES.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
  for name in ['pilot','main']:
   path=GEN/(name+'_scores.jsonl')
   if path.exists():w.writerows(rows(path))
 pending=[f"Marathon23 tested four fixed-reader action mechanisms from twelve proposals ({cat['new']} scoped new and {cat['extensions']} extensions), with the verdict {v['verdict']}. No readable unknown text appeared, and every completed original/null stream was physically replayed with unchanged public source and key pins.",'','|Date / Tier / ID|Hypothesis / closest prior|Test|Outcome and limits|','|---|---|---|---|']
 for q in cat['entries']:
  a=q['id']
  if q['selected']:
   s=(main if main and a in main['cells'] else pilot)['cells'][a];n=s['n']
   outcome=f"{v['verdict']} / {'main' if main and a in main['cells'] else 'pilot'} n{n}: S2 {s['S2']}, E8 {s['E8']:.6f}, joint {s['joint']}/{n}, triangle hits {s['six_floors']['triangle_agreements']}/{n}, median support {s['triangle_support']}, doubles {s['doubles']}."
  else:outcome='UNCLEAR / NOT RUN;0 packets and0 negative coverage.'
  pending.append(f"|2026-10-30 / Tier1 / IM23-{a}|{q['name']}; {q['novelty']}; closest {q['closest_prior']}|{'Frozen toy +8-group pilot, at most3 arms in32-group main' if q['selected'] else 'Catalogue only'}|{outcome} [Report](../MARATHON23_LATE_RETURNS_NO_READER_20261030.md). Synthetic only; no Eye fit, cipher identity, family exclusion or recovery credit.|")
 pending+=['','NEXT: '+v['next'],'']
 (ROOT/'notes/pending/step386_IDEAS_ROWS.md').write_text('\n'.join(pending))
 save('REPORT_VALIDATION.json',dict(status='PASS',report=pin(target),full_report_rebuilt_identically=True,production_finalizer_rehearsed_before_pilot=True,report_verdict=v['verdict']))
 files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
 for z in files:z['path']=str(Path(z['path']).relative_to(ROOT))
 save('GENERATED_MANIFEST.json',dict(files=files,ignored_bulk=True,regeneration='Use REPRODUCE.md; replay.py generates fresh physical packets and matches every closed original/null/score/table.'))
 save('SUMMARY.json',dict(verdict=v['verdict'],personas=cat['personas'],new=cat['new'],extensions=cat['extensions'],selected=selected,pilot=pilot['cells'] if pilot else None,main=main['cells'] if main else None,readable=False))
 save('PRESERVATION.json',dict(shared_files_not_edited=['AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json','research-map.html'],only_new_task_paths=True,external_research_post=False,Eye_read_hash_fit=False,private_fixture=False,other_clone_writes=False,helpers='serial subprocess.run calls exit before controller continues',historical_inputs='STUDY_SEAL pins rechecked',git_push='Owner-authorized origin main publication of task files only'))
 clock('delivery scientific and report checkpoint')
if __name__=='__main__':run()
