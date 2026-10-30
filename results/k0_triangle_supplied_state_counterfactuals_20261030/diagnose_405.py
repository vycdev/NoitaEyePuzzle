#!/usr/bin/env python3
"""Reproduce the frozen lowercase-stratum correctness failure on artificial inputs."""
import importlib.util, json, pathlib, sys
p=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frozen405',p/'pipeline_405.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
q=m.fixture();q['language']='en';q2=m.copy.deepcopy(q);q2['id']='fi_fixture';q2['language']='fi'
x=m.build([q,q2]);m.finalize([q,q2],x)
missing=sum(any(v is None for v in row.values()) for row in x['bootstrap']);assert missing==2000
receipt={'status':'FAILED_CONTROL','reason':'frozen bootstrap only recognizes uppercase EN/FI while pilot records use lowercase en/fi; finalizer accepts empty samples','synthetic_groups':2,'bootstrap_draws':len(x['bootstrap']),'draws_with_missing_effects':missing,'incorrect_finalizer_accepts':True,'pilot_physical_subchecks':'pass but full pilot reconstruction invalid; stop before main'}
target=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else p/'generated'/'lowercase_diagnostic.json'
target.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
