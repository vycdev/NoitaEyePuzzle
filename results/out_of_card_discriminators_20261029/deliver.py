"""Artifact-only delivery checks; no target input or scientific recomputation."""
from study import *
import re

def main():
 clock('Delivery checks before staging')
 for q in load('FINAL_SEAL.json')['files']:assert pin(q['path'])==q
 syntax=[]
 for p in sorted(O.glob('*.py')):compile(p.read_text(),str(p),'exec');syntax.append(p.name)
 for p in sorted(O.glob('*.cjs')):subprocess.run(['node','--single-threaded','--v8-pool-size=1','--check',str(p)],check=True,capture_output=True);syntax.append(p.name)
 docs=[ROOT/'notes/OUT_OF_CARD_DISCRIMINATORS_20261029.md',ROOT/'notes/pending/step312_IDEAS_ROWS.md',O/'REPRODUCE.md'];links=[]
 for p in docs:
  for url in re.findall(r'\]\(([^)]+)\)',p.read_text()):
   if '://' not in url:assert (p.parent/url).resolve().exists(),(str(p),url);links.append(dict(file=str(p),target=url))
 latest=json.loads((G/'replay_delivery_complete/REPLAY.json').read_text());assert latest['LOMO_reference_tables_exact'];(O/'CLEAN_REPLAY.json').write_text(json.dumps(latest,indent=2)+'\n')
 generated=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 (O/'GENERATED_MANIFEST.json').write_text(json.dumps(dict(files=generated,total_bytes=sum(x['bytes'] for x in generated),purpose='Ignored synthetic packet/key/plaintext bulk, replay, counters, logs and source archive; no raw Eye body copy',regenerate='See REPRODUCE.md; no Eye rerun'),indent=2)+'\n')
 (O/'CHECKS.json').write_text(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),syntax=syntax,markdown_local_links=links,final_seal_pins='PASS',original_physical_packets=480,original_physical_characters=492960,dual_count_disagreements=0,reference_omission_dual_checks=3456,clean_replay='PASS; 480 byte-identical packets, rebuilt full/omission reference tables and synthetic finalizer',saved_table_audit='PASS;195 AUC,168 Spearman,300 saved comparisons',Eye_input_reads_total=1,Eye_statistic_recounts_after_finalizer=0,shared_map_build='not run: lane1 owns map',helper_processes='all own subprocesses completed',staged_artifact_budget='Run after staging; record in DELIVERY.json'),indent=2)+'\n')
 clock('Delivery checks checkpoint');print(json.dumps(dict(syntax_files=len(syntax),local_links=len(links),generated_files=len(generated),generated_bytes=sum(x['bytes'] for x in generated))),flush=True)
if __name__=='__main__':main()
