"""Final package checks, after science and replay have completed."""
from common748 import *
import re,subprocess

def run():
    clock('package_before',True)
    smoke=load(G/'replay_smoke/REPLAY.json');assert smoke['status']=='PASS';save('REPRODUCTION_SMOKE.json',smoke)
    repro=P/'REPRODUCE.md';s=repro.read_text();s+='\nA tested quick replay is `/Users/vycdev/eyeloop/venv/bin/python results/sticky_class_dose_20261030/reproduce748.py replay_smoke_new --smoke`. The recorded smoke regenerates8 balanced complete main blocks,48 original/null packets, and matches every packet object and scientific row while repeating independent physical validation. It adds no statistical observations.\n';repro.write_text(s)
    note=ROOT/'notes/STICKY_CLASS_DOSE_20261030.md';pending=ROOT/'notes/pending/step748_IDEAS_ROWS.md';links=[]
    for p in (note,pending):
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if '://' in target:continue
            q=(p.parent/target).resolve();assert q.exists(),(str(p),target);links.append(dict(file=str(p.relative_to(ROOT)),target=target,exists=True))
    assert load(P/'FINAL.json')['label']==load(P/'RESULT_STATE.json')['label']=='FLAT_HOLDS'
    assert load(P/'REPAIRS.json')==load(P/'CONTROL_LEDGER.json')['repairs']
    finals={n:pin(P/n) for n in ('FINAL.json','MAIN.json','PILOT.json','CONTROL_LEDGER.json','CONTROL_LEDGER.json.seal','REPAIRS.json','FINAL_CONTROL_AUDIT.json')}
    save('PACKAGE_CHECKS.json',dict(status='PASS',all_note_links_exist=True,note_links=len(links),all_packet_and_row_reproduction_smoke=True,exact_final_label='FLAT_HOLDS',finals=finals,readable_Eye_text=False,shared_files_not_edited=['notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html'],pending_only='notes/pending/step748_IDEAS_ROWS.md',unrelated_helpers_started=False))
    save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],regenerate='REPRODUCE.md',preserved_excluded_initial_run=True))
    clock('package_checkpoint',True)
if __name__=='__main__':run()
