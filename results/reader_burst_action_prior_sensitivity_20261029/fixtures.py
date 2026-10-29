#!/usr/bin/env python3
import json, subprocess, sys, pathlib, importlib.util
base=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('fin',base/'finalize.py');fin=importlib.util.module_from_spec(spec);spec.loader.exec_module(fin)
def m(post):return '1'*24+post
cases={
 'equal':'1'*49,
 'first_divergence':m('0'+'1'*24),
 'exact':m('0000'+'1111'+'0000'+'1'*13),
 'broken':m('0000'+'1111'+'0000'+'1'*4+'0'+'1'*8),
 '13':m('0'+'1'*13+'0'*11),
 '17':m('0'+'1'*17+'0'*7),
 'mixed':m('00'+'1'+'0'*13+'1'+'0'*8),
 'complete17':m('0'*17+'1'*8),
 'complete13_and_2':m('00'+'1'+'0'*13+'1'*9),
 'censored':m('0'*25),
}
js='const p=require(process.argv[1]);const b=JSON.parse(process.argv[2]);console.log(JSON.stringify(Object.fromEntries(Object.entries(b).map(([k,v])=>[k,p.counts(v)]))))'
out=json.loads(subprocess.check_output(['node','-e',js,str(base/'physical.cjs'),json.dumps(cases)]))
for name,bits in cases.items():
 v=fin.count([0]*49,[0 if c=='1' else 1 for c in bits],0);j=out[name]
 assert bool(v[0])==j['exact_mask'] and bool(v[1])==j['any13'] and bool(v[2])==j['return13']
 hist=[0]*25
 for length in j['complete']:hist[min(length,25)-1]+=1
 assert list(v[3:28])==hist and v[-4]==len(j['censored'])
assert out['equal']['any13'] and not out['equal']['return13'] and not out['equal']['complete']
assert out['exact']['exact_mask'] and out['exact']['complete']==[4,4]
assert not out['broken']['exact_mask'] and not out['broken']['any13']
assert out['censored']['censored']==[25]
(base/'generated'/'FIXTURES.json').write_text(json.dumps({'masks':cases,'counts':out},indent=2)+'\n')
print('dual counter fixtures pass')
