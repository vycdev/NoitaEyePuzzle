#!/usr/bin/env python3
"""Reauthenticate and rebuild the sealed pilot in a new empty owned directory."""
import importlib.util, json, pathlib, time
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frozen_run376',P/'run.py')
x=importlib.util.module_from_spec(spec); spec.loader.exec_module(x)
t=time.monotonic(); x.clock('before empty destination reconstruction')
dest=P/'generated'/'rebuild'
assert not dest.exists(); dest.mkdir()
x.auth(); rows=x.load(); records=json.loads((P/'generated'/'pilot.json').read_text())
x.finalize(records,rows,0)
inference=x.inference(*records,None,1000,376030000)
out={'inference':inference,'summary':x.summaries(records),'per_message':x.describe(records)}
x.dump(dest/'PILOT.json',out)
assert out==json.loads((P/'PILOT.json').read_text())
x.dump(P/'REBUILD.json',{'status':'PASS','destination':'generated/rebuild/PILOT.json','exact_reconstruction':True,'reauthentication':True,'all_endpoint_mask_and_score_recount':True,'seconds':time.monotonic()-t,'pilot_procedural_stop_unchanged':True})
x.clock('empty destination reconstruction complete')
