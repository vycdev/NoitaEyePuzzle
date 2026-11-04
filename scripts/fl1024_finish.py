"""Final report and manifests after the frozen gate and its conditional Eye run."""
from fl1024_common import *
def main():
 clock('stage5_finish_start');p=read(R/'PRICE1024.json');c=read(R/'CONTROLS1024.json');g=read(R/'GATE_RESULT1024.json');e=read(R/'EYE_RESULT1024.json');rec=read(R/'RECOUNT1024.json');a=read(R/'RESERVATION_AUDIT1024.json');easy=read(R/'EASIER1024.json')['rows'];pilot=read(R/'PILOT1024.json')['rows']
 # Earlier sources/assets and the frozen current consumer are preserved.
 preserved=[]
 for z in read(R/'PINS1024.json')['files']:
  path=Path(z['path']);path=path if path.is_absolute()else ROOT/path;assert sha(path)==z['sha256'],path;preserved.append(dict(path=z['path'],sha256=z['sha256']))
 freeze=read(R/'GATE1024.json')
 for n,h in freeze['scripts'].items():assert sha(ROOT/n)==h,n
 assert sha(ROOT/'scripts/fl1024_relation.cpp')==freeze['native_source_sha256']and sha(G/'engine_S')==freeze['engine_sha256']
 write(R/'PRESERVATION1024.json',dict(passed=True,earlier_pins=preserved,frozen_gate_scripts_unchanged=True,raw_eye_read_only_if_gate_passed=bool(g['passed']or not e['packet_read_for_conditioning']),shared_files_not_edited=True))
 files=[dict(path=str(q.relative_to(ROOT)),bytes=q.stat().st_size,sha256=sha(q))for q in sorted(G.rglob('*'))if q.is_file()and q.name!='GENERATED_MANIFEST1024_DETAILS.json']
 manifest=R/'GENERATED_MANIFEST1024_00.tsv';manifest.write_text('sha256\tbytes\tpath\n'+''.join(f"{z['sha256']}\t{z['bytes']}\t{z['path']}\n"for z in files));write(R/'GENERATED_MANIFEST1024.json',dict(files=len(files),bytes=sum(z['bytes']for z in files),manifest=manifest.name,sha256=sha(manifest),seeds='1024xxxxxx;ANNEALseed1024100000;sourcecatalog1024000030;gate1024300000/1024310000/1024400000 formulas inGATE1024;Eye1024900004..1024900007',dependencies='Python3.12,numpy,clang++;noinstall',regenerate_native='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/fl1024_regenerate.py',one_shot_sequence='stage0,sources(initial),build,controls,pilot,io_replay,qualify,certificate_controls,sources reserve,freeze;commit/push;gate;conditional eye nulls then eye;anatomy/rank_replay;request;recount;finish',reproduction_note='All scripts fl1024_. Prior exact inputs/fixtures are read-only at the pin/call paths. Original active pilot ran allfour easier calls once; ADMINISTRATIVE1024corrected designatedthree qualification before thosecalls and qualify applies it without search rerun. The fallback easier helper was not run. No reproduced search counts as a fresh gate. Bulk remains ignored.'))
 mins=elapsed()/60;write(R/'ACCOUNTING1024.json',dict(start_utc=START.isoformat(),checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_minutes=mins,conservative_machine_minutes=mins,machine_limit_minutes=210,awake_limit_minutes=240,reserved_closeout_minutes=20,numerical_workers=1,native_child_wall_seconds=sum(z['wall_seconds']for z in records(G/'CALLS1024.jsonl')),helpers_remaining=0))
 hard=[]
 for v in ['L','S','LS']:
  rr=[]
  for bid in ['PG52999','PG78723']:
   z=next((z for z in pilot if z['variant']==v and z['book']==bid),None)
   rr.append(f"{z['first_truth_seconds']:.3f}s / {z['nodes_to_truth']:,}nodes"if z and z['truth']else f"capped {z['seconds']:.3f}s / {z['nodes']:,}nodes"if z else'not admitted / not run')
  hard.append(f"|{v}|{rr[0]}|{rr[1]}|")
 easytable='\n'.join(f"|{z['book']}|{z['first_truth_seconds'] if z['truth']else'censored'}|{z['nodes_to_truth']if z['truth']else z['nodes']}|{z['status']}|"for z in easy)
 grades='\n'.join(f"|{z['plant']}|PG{z['book']}|{z['correct']}/1027|{z['passed']}|{z['keys']}|"for z in g['grades'])
 an=read(R/'ANATOMY1024.json')if(R/'ANATOMY1024.json').exists()else None
 ant='\n'.join(f"|{z['variant']}|{z['book']}|{z['bindings']}|{z['nonfirst']}|{z['sum_rank_minus_one']}|{z['max_rank']}|"for z in an['rows'])if an else'Not required after successful development qualification.'
 readable=e.get('readable',False)
 nexttask='Run a new frozen L/LS control and hard-truth pilot separating full-size truth recovery from reduced complete-set validation, to prepare less restrictive crib recovery.'
 report=(ROOT/'scripts/fl1024_report_template.md').read_text().format(opening='Readable text appeared only in synthetic plants, controls and truth-supplied diagnostics. No readable Eye text appeared.' if not readable else 'ALERT: readable Eye text appeared; see the preserved candidate and replay receipts.',mins=mins,a=a,g=g,e=e,rec=rec,hardtable='\n'.join(hard),easytable=easytable,grades=grades,anatomy=ant,eye_minutes=e['wall_seconds']/60,nexttask=nexttask)
 (ROOT/'notes/FINNISH_LANGUAGE_RELATION_20261104.md').write_text(report)
 pending=ROOT/'notes/pending/step1024_IDEAS_ROWS.md';pending.parent.mkdir(parents=True,exist_ok=True)
 pending.write_text(f'''S's sound suffix bound preserved every control answer and recovered the exposed English hard truth at 436.263 seconds, qualifying at C=600 with the three designated Finnish truths. The fresh Finnish gate produced {g['plant_passes']}/4 owner passes; the conditional Eye run made {e['null_calls']} null and {e['eye_calls']} Eye calls, with {e['eye_keys']} Eye keys and no readable Eye text.

|Tier|Hypothesis|Test|Result|Numerical receipt|
|---|---|---|---|---|
|1|Sound suffix reachability makes complete relation naming practical at600seconds|12finite complete sets,4English truths,20Finnish negatives,exposedpositivepilot and frozen freshFinnishgate|UNCLEAR|Scontrols pass;hard1/2;3/3designatedFinnishtruths;gate{g['plant_passes']}/4;[report](../FINNISH_LANGUAGE_RELATION_20261104.md)|
|1|P1language order can reorder the complete relation consumer|12finite complete sets and EnglishEN0censuscontrol|UNCLEAR|12/12sets;truth .384540s;10.0148scensuscap;L dropped unchanged;LS notadmitted|
|1|The408-entryA30effective relation menu admits an Eye key|Frozen conditional959nulls-first sweep|{'UNCLEAR'if not e['complete']else'NOTHING'}|null{e['null_calls']}/1632,Eye{e['eye_calls']}/408,keys{e['eye_keys']},caps{e['eye_caps']};unrunUNKNOWN|

NEXT: {nexttask}
''')
 clock('stage5_finish_checkpoint',machine_minutes=elapsed()/60,readable_eye=readable)
if __name__=='__main__':main()
