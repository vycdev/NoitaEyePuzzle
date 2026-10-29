#!/usr/bin/env python3
import pathlib,json,hashlib,importlib.util
R=pathlib.Path(__file__).resolve().parent;G=R/'generated'
spec=importlib.util.spec_from_file_location('production',R/'produce.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
# Small signatures expose overlap and restoration without graph fitting.
a=[0,0,1,1];b=[2,2,3,3];sig=m.sig
states=[b[:]];b[0]=3;states.append(b[:]);b[0]=2;states.append(b[:]);restoration=[sig(a)==sig(x) for x in states]
# Protected single/two-site mutation space can be genuinely empty.
allowed=[i for i in range(4) if i>=4];fail_single=not allowed;fail_two=len(allowed)<2
fixture={'namespace':302000000,'source':a,'states':states,'signature_equal':restoration,'protected_length':4,'allowed_sites':allowed,'single_failure':fail_single,'two_failure':fail_two,'empty_catalogue':True}
p=G/'tiny_fixture_302.json';p.write_text(json.dumps(fixture));q=json.loads(p.read_text());assert q['signature_equal']==[True,False,True] and q['single_failure'] and q['two_failure']
print('tiny fixture reload PASS',hashlib.sha256(p.read_bytes()).hexdigest())
