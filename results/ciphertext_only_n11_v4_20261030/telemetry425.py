"""Freeze and control a stderr-copying I/O hook before any development draw."""
import json
import os
import subprocess
import sys
import common425 as c

def install():
    path=c.ROOT/'telemetry/sitecustomize.py'
    os.environ['PYTHONPATH']=str(path.parent)
    command=[str(c.ROOT/'generated/search349'),str(c.ROOT/'generated/solver/regression349200003_r0.native'),str(c.ROOT/'generated/solver/telemetry_control.tsv'),'0.02','425000001','0']
    code='import subprocess,json,sys; r=subprocess.run(json.loads(sys.argv[1]),capture_output=True,text=True,check=True); print(r.stderr,end="")'
    child=subprocess.run([sys.executable,'-B','-c',code,json.dumps(command)],capture_output=True,text=True,check=True,timeout=30)
    saved=json.loads((c.ROOT/'generated/solver/telemetry_control.native_stats.json').read_text())
    assert saved['captured_stderr']==child.stdout and saved['stats']==json.loads(child.stdout)
    c.save('TELEMETRY_CONTROL.json',dict(status='PASS',native_result_unchanged=True,stats=saved['stats'],checkpoint=c.clock('telemetry_control_before_development')))
    c.save('TELEMETRY_FREEZE.json',dict(pins={str(p.relative_to(c.ROOT)):c.digest(p) for p in [path,c.ROOT/'telemetry425.py']},
        scientific_solver_unchanged=True,reason='Copy returned native stderr before possible postprocessing timeout; original subprocess result returned unchanged',
        prior_protocol_sha256=c.digest(c.ROOT/'PROTOCOL.json'),checkpoint=c.clock('telemetry_frozen_before_development_inputs')))
