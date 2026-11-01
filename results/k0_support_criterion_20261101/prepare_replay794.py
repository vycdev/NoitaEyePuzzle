"""Prepare a fresh, explicitly clock/namespace-adapted computational reproduction.

Does not run any scientific stage and never overwrites prior output storage.
"""
print('794_PREPARE_REPLAY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
import shutil
target=ROOT/'results'/sys.argv[1]
assert target.parent==ROOT/'results' and target.name.startswith('k0_support_criterion_20261101_replay_')
assert not target.exists(),'never overwrite prior computational output'
target.mkdir()
for p in list(D.glob('*.py'))+list(D.glob('*.cjs'))+list(D.glob('*.cpp')):
    shutil.copyfile(p,target/p.name)
for name in ('PROTOCOL.json','THEORY.md','START.json'):
    shutil.copyfile(D/name,target/name)
start=time.time()
common=target/'common794.py';old=common.read_text()
oldline='START = datetime.datetime(2026,11,1,4,20,6,tzinfo=datetime.timezone.utc).timestamp()'
assert oldline in old
common.write_text(old.replace(oldline,f'START = {start!r}'))
launcher=target/'launch794.cpp';s=launcher.read_text()
s=s.replace('results/k0_support_criterion_20261101/',str(target.relative_to(ROOT))+'/')
launcher.write_text(s)
state=read(target/'START.json');state['historical_start_utc']=state['start_utc']
state['start_utc']=datetime.datetime.fromtimestamp(start,datetime.timezone.utc).isoformat()
state['computational_reproduction_only']=True;write(target/'START.json',state)
(target/'OBSERVER_BEFORE_CONSTRUCTOR.sha256').write_text(sha(target/'observer794.py')+'  '+str(target/'observer794.py')+'\n')
write(target/'REPLAY_ADAPTER.json',dict(original=str(D.relative_to(ROOT)),
    destination=str(target.relative_to(ROOT)),only_execution_clock_and_namespace_changed=True,
    changed_files=['common794.py','launch794.cpp','START.json'],
    scientific_settings_seeds_and_historical_inputs_unchanged=True,
    no_stage_started=True,not_a_fresh_population_sample=True))
print(str(target),flush=True)
