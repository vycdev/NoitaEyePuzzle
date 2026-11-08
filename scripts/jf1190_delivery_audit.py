"""Finalize stable manifests, dependency versions and delivery documentation."""
from jf1190_common import *
from jf1190_harness import child
import platform
import numpy as np

def summary_alert():return (R/'ALERT1190.json').exists()

def main():
 clock('delivery_audit_start');f=read(R/'FREEZE1190.json')
 for p in f['code']+[f['binary'],f['gate']]+f['readability_pins']:
  assert pin(ROOT/p['path'])==p,('Frozen file changed',p['path'])
 assert read(R/'REPLAY1190.json')['status']=='PASS'
 m=child(['clang++','--version'],10,'delivery_clang_version',native=True);assert m['reason']=='EXIT'
 clang=(G/'logs/delivery_clang_version.log').read_text().split('OWN_CHILD_LIMIT',1)[0].strip()
 records=[json.loads(s)for s in(R/'CHILDREN1190.jsonl').read_text().splitlines()];oldrs=read(R/'RESOURCES1190.json');rs=oldrs|dict(children=len(records),all_reaped=all(x['reaped']for x in records),max_peak_rss_bytes=max(x['peak_rss_bytes']for x in records),monitor_faults=sum(x['reason']=='MONITOR_FAULT'for x in records),reasons=dict(collections.Counter(x['reason']for x in records)))
 assert rs['all_reaped']and rs['monitor_faults']==0;write(R/'RESOURCES1190.json',rs)
 # The foreground controller must have exited before this final hash pass.
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1190.json',dict(files=files,total_bytes=sum(p['bytes']for p in files),stable_after_controller_exit=True,regeneration='Versioned baseline source and compile command in DELIVERY_AUDIT1190.json; stage commands/seeds in report and frozen receipts. Use a new bounded replay directory; exposed reruns earn no fresh gate credit.'))
 baseline=subprocess.check_output(['git','show','077033d3a:scripts/jf1190_solver.cpp'])
 compile_argv=[PY,'scripts/jf1190_limit.py','--mode','libproc','--cap','120','--memory',str(6*1024**3),'--receipt','generated/jf1190/reproduction/compile.monitor.json','--native','--','clang++','-std=c++17','-O3','-DNDEBUG','-I','scripts','generated/jf1190/reproduction/jf1190_solver_v1.cpp','-o','generated/jf1190/reproduction/jf1190_solver_v1']
 audit=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),experimental_frozen_files_unchanged=True,frozen_commit=read(R/'EYE_ACCESS1190.json')['freeze_commit'],one_original_Eye_import=True,independent_replay=pin(R/'REPLAY1190.json'),stable_bulk_manifest=pin(R/'GENERATED_MANIFEST1190.json'),resources=rs,dependencies=dict(python=sys.version,python_executable=PY,numpy=np.__version__,system=platform.system(),machine=platform.machine(),clang=clang,library_threads=1),baseline=dict(commit='077033d3a',path='scripts/jf1190_solver.cpp',sha256=hashlib.sha256(baseline).hexdigest(),regeneration_commands=['mkdir -p generated/jf1190/reproduction','git show 077033d3a:scripts/jf1190_solver.cpp > generated/jf1190/reproduction/jf1190_solver_v1.cpp'],compile_argv=compile_argv,environment=dict(TMPDIR=str(G/'tmp'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang')),scope='Original V1 development needs its historical source revision; current source is the final cached/254-probe engine. Replay in a new bounded output directory. Historical timings are hardware/load dependent; no rerun is fresh gate evidence.'),administrative_script=pin(Path(__file__)))
 write(R/'DELIVERY_AUDIT1190.json',audit)
 pending=ROOT/'notes/pending/step1190_IDEAS_ROWS.md';rows=[];gate=read(R/'OWNER_GATE1190.json')
 for line in pending.read_text().splitlines():
  if line.startswith('|1190 exact decoder/gate|'):
   p=line.split('|');p[4]=f"UNCLEAR (synthetic {gate['Lstar']} gate {gate['status']})";line='|'.join(p)
  elif line.startswith('|1190 ')and' Eye legality|'in line:
   p=line.split('|');p[4]='UNCLEAR ('+p[4]+')'if'UNKNOWN'in p[4]else'NOTHING ('+p[4]+')';line='|'.join(p)
  rows.append(line)
 third=read(R/'THIRD1190.json');brief='; '.join(r['rung']+':'+','.join('capped'if g['correct']is None else str(g['correct'])for g in r['grades'])for r in third['rows'])
 rows.append('|1190 RESET2 scaling|Third-ranked clock supports naming-hidden recovery|Supplied-key/memory controls, exposed NH24/R and8iid60s|UNCLEAR; synthetic diagnostics|'+brief+'; flex'+str(third['flexibility']['median_interval'])+'; [receipt](../../results/jointfit_1190_20261108/THIRD1190.json)|')
 pending.write_text('\n'.join(rows)+'\n')
 report=ROOT/'notes/JOINTFIT_20261108.md';lines=report.read_text().splitlines()
 for i,line in enumerate(lines):
  if line.startswith('Resources: '):
   marker='. All owned children';j=line.index(marker);lines[i]='Resources: '+json.dumps(rs)+line[j:]
 next_lines=[x for x in lines if x.startswith('NEXT:')];lines=[x for x in lines if not x.startswith('NEXT:')]
 lines+=['', 'Delivery audit: every frozen implementation/binary/scorer pin matches FREEZE1190. The ignored-bulk manifest was refreshed after the foreground controller log closed. Dependency versions and the historical V1 source/compile command are retained in [DELIVERY_AUDIT1190](../results/jointfit_1190_20261108/DELIVERY_AUDIT1190.json); current source regenerates the final cached engine. Use a new bounded replay folder and start/deadline when replaying old experiments; exposed replay earns no fresh gate credit.']
 if not summary_alert():
  lines+=['', 'Proposed next test, not run here: freeze a slow keyed prefix state after plaintext cell23 and combine it with fast finite memory. E1/W1 share those24initial cells; this could let later short differences resynchronise while earlier opening-root differences persist. A fresh synthetic joint-fit pilot must pay mechanical bits, resolve aliases and measure flexibility before decoding.']
  next_lines=['NEXT: Screen prefix-frozen two-speed clocks on fresh EN/FI packets for joint mask/profile fit and honest key costs.']
 lines+=['',next_lines[-1]]
 report.write_text('\n'.join(lines)+'\n');summary=read(R/'SUMMARY1190.json');summary.update(resources=rs,report=pin(report),pending=pin(pending),delivery_audit=pin(R/'DELIVERY_AUDIT1190.json'),charged_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds());write(R/'SUMMARY1190.json',summary)
 clock('delivery_audit_complete');checkpoint('final stable manifest, dependency receipt and pending row audit')
if __name__=='__main__':main()
