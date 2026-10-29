#!/usr/bin/env python3
"""Additional fixture coverage after sealing, with no claim of pre-main rehearsal."""
import importlib.util,pathlib,json,subprocess
R=pathlib.Path(__file__).resolve().parent;G=R/'generated'
spec=importlib.util.spec_from_file_location('policy',R/'policy_audit.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
a=[i%8 for i in range(24)];b=[(i%8)+20 for i in range(24)];h={'i':0,'j':1,'start':0,'end':24,'other_start':0,'other_end':24}
fixture={'namespace':302000000,'bodies':[a,b],'witness':h,'protected':[0,24]};f=G/'posthoc_policy_fixture_302.json';f.write_text(json.dumps(fixture));x=json.loads(f.read_text());assert p.valid(x['bodies'],x['witness']);assert p.choose(x['bodies'],x['witness'],x['protected'])==[]
print('protected no-single/no-two fixture passes actual chooser')
