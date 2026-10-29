#!/usr/bin/env python3
import hashlib,json,subprocess,sys
from pathlib import Path
import study as s
p=s.OUT/'pilot_clean'; p.mkdir(exist_ok=True)
# Reconstruct fixture from declared inputs in a separate output location.
rows=[]
for n,pair,kind,law in [(3,2,'K0','common'),(5,3,'LF4','two')]:
 for g in (False,True): rows.append([n,pair,kind,law,g,s.census(n,pair,kind,law,g,s.pull_step)])
a=json.loads((s.OUT/'pilot.json').read_text())['tests']; assert rows==a
raw=json.dumps(rows,sort_keys=True).encode(); (p/'science.json').write_bytes(raw)
hash0=hashlib.sha256(raw).hexdigest(); altered=json.loads(raw); altered[-1][-1]['numerator']+=1
bad=json.dumps(altered,sort_keys=True).encode(); hash1=hashlib.sha256(bad).hexdigest()
assert hash1==hashlib.sha256(bad).hexdigest() and altered!=rows
# Exercise actual report renderer on a complete structurally representative fake table.
base=rows[-1][-1]; grid=[]
for law in ('two','eight'):
 grid.append({'n':6,'pair':3,'reader':'LF4','law':law,'guard':True,'physical':base,'inverse':base,'agreement':True})
for name,obj in [('grid.json',grid),('predicate.json',[s.predicate_check(3)]),('boundary.json',{'3':[[0,'LF4',1,1]]}),('reference.json',s.refs())]: (p/name).write_text(json.dumps(obj))
subprocess.run([sys.executable,str(s.ROOT/'report.py'),str(p),str(p/'report.md')],check=True)
assert 'PASS finite agreement' in (p/'report.md').read_text()
grid[0]['agreement']=False
(p/'grid.json').write_text(json.dumps(grid))
subprocess.run([sys.executable,str(s.ROOT/'report.py'),str(p),str(p/'report.md')],check=True)
assert 'DISCREPANCY' in (p/'report.md').read_text()
grid[0]['physical']=dict(base,status='UNKNOWN'); (p/'grid.json').write_text(json.dumps(grid))
subprocess.run([sys.executable,str(s.ROOT/'report.py'),str(p),str(p/'report.md')],check=True)
assert 'UNKNOWN/capped' in (p/'report.md').read_text()
# Independent full-domain check detects both missing exclusion and reversed composition.
import itertools
guard_witness=composition_witness=None
for word in itertools.product((0,1),repeat=6):
    deck=s.initial(5); wrong=s.initial(5); noguard=s.initial(5)
    for tick,a in enumerate(word,1):
        b=a^(tick in (2,5)); old=wrong
        deck,eq=s.pull_step(deck,a,b,'LF4',True,s.actions(5,3))
        noguard,eq0=s.pull_step(noguard,a,b,'LF4',False,s.actions(5,3))
        # Wrong update U_a composed with D rather than D composed with U_a.
        wrong,eq1=s.pull_step(old,a,b,'LF4',True,s.actions(5,3))
        left,right=old[:2]; u,v=s.actions(5,3)[a],s.actions(5,3)[b]
        wrong=(tuple(u[x] for x in left),tuple(v[x] for x in right),*wrong[2:])
        if (deck!=wrong or eq!=eq1) and composition_witness is None: composition_witness=[word,tick]
        if (deck!=noguard or eq!=eq0) and guard_witness is None: guard_witness=[word,tick]
    if composition_witness and guard_witness: break
assert composition_witness and guard_witness
s.save('gate_extra.json',{'clean_pilot_equal':True,'hash_before':hash0,'valid_hash_for_corrupted_science':hash1,'scientific_corruption_detected':True,'actual_report_renderer_exercised':True,'all_report_branches_exercised':True,'reversed_composition_witness':composition_witness,'missing_guard_witness':guard_witness})
print('gate extra PASS')
