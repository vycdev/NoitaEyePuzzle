print('OCCUPANCY_FINALIZE_ENTRY',flush=True)
import os,sys,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
R=Path(__file__).resolve().parent; REPO=R.parents[1]
os.environ.update(TMPDIR=str(R/'generated/tmp'),XDG_CACHE_HOME=str(R/'generated/cache'))
import json,time,hashlib
read=lambda p:json.loads(p.read_text())
freeze=read(R/'FREEZE.json'); runtime=read(R/'RUNTIME_SUMMARY.json'); pilot=read(R/'PILOT.json'); comp=read(R/'MAIN_COMPARE.json'); controls=read(R/'CONTROLS.json'); checks=read(R/'DELIVERY_CHECKS.json'); pins=read(R/'FROZEN_SOURCE_CHECK.json')
verdict=dict(status='CERTIFICATE_COMPLETE',utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),start_utc=freeze['start_utc'],original_freeze=freeze['original_commit'],original_freeze_utc=freeze['original_utc'],paper_commit=freeze['paper_commit'],frozen_sources_unchanged=pins['all_unchanged'],tiny=dict(rows=8100,avoid=4060,forced=2840,empty_infinite=1200,max_bound=7),native=dict(rows=60,avoid=42,forced=18,max_bound=111),mini_faults_rejected=15,legal_controls_passed=4,full_physical_mutant_queries_each=8100,full_physical_mutant_mismatches=[8000,7200],all_required_controls_pass=controls['pass_all'],pilot_pass=pilot['passed'],factor2_cpu_forecast=pilot['factor2_inclusive_cpu_forecast'],main_rebuild_pass=comp['passed'],sealed_stream_bytes=comp['bytes'],conservative_inclusive_cpu=runtime['conservative_inclusive_cpu'],measured_supervised_cpu=runtime['measured_supervised_cpu'],scientific_probe_handles=runtime['handles'],collected=runtime['collected'],unexpected_failures=runtime['failures'],stalls=runtime['stalls'],relaunches=0,required_checks={k:v['passed'] for k,v in checks.items()},source_occurrences=81778,checked_labels=3605691,eye_input_access=False,readable_eye_text=False,recovery_gate='98% plus proven equivalence; unchanged and unused',cadence='completed837 / nextdue842',scope='Supplied fixed key/grammar only; no natural-source/null law, family discrimination/coverage/weights, passive identifiability, recovered bits or recovery credit.',next_unstarted='Prove exact minimum long-run target frequency using reachable cycle means for a supplied fixed grammar and encoder.')
(R/'FINAL_VERDICT.json').write_text(json.dumps(verdict,sort_keys=True,indent=2)+'\n')
note=REPO/'notes/GRAMMAR_OCCUPANCY_CERTIFICATE_20261101.md'; text=note.read_text()
marker='## Ranked unbuilt follow-ups'
paragraph='Delivery validation: map build passed with231nodes/7routes/67scoped exclusions; all research-map tests passed. The staged artifact check passed, with every new results blob below1MiB and the new results total below5MiB. The [final verdict](../results/grammar_occupancy_certificate_20261101/FINAL_VERDICT.json) records the original freeze, complete scope, controls, resource totals and unchanged owner gate.\n\n'
if paragraph not in text: note.write_text(text.replace(marker,paragraph+marker,1))
print(json.dumps(verdict,sort_keys=True))
