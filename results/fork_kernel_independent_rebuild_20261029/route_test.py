#!/usr/bin/env python3
import copy,json,tempfile
from pathlib import Path
import numpy as np
from rebuild import START
from pipeline import writer,reader,evaluate,finalize,digest,predict
rng=np.random.default_rng(276022)
groups=[]
for i in range(16):
 pt=[];ct=[]
 for j in range(9):
  pt.append([0,0]+rng.integers(0,3,35).tolist());ct.append([0,0]+rng.integers(0,6,35).tolist())
 groups.append(dict(id=str(i),split='heldout',pt=pt,ct=ct,cell='A',beta=START))
expected={g['id']:g for g in groups};ids=[g['id'] for g in groups]
p=Path(__file__).parent/'generated'/'route.jsonl';seal=writer(p,groups,START);rows=reader(p,expected,seal);out=evaluate(rows,groups);v=finalize(out,{'A':ids});assert len(out)==16
checks={}
def rejected(name,fn):
 try:fn()
 except (ValueError,TypeError,KeyError,AssertionError,json.JSONDecodeError):checks[name]=True;return
 raise AssertionError(name+' accepted')
orig=p.read_text();lines=orig.splitlines()
p.write_text('\n'.join(lines[:-1])+'\n');rejected('missing',lambda:reader(p,expected,seal))
p.write_text(orig+lines[0]+'\n');rejected('duplicate',lambda:reader(p,expected,seal))
p.write_text(orig[:-10]);rejected('truncated',lambda:reader(p,expected,seal))
p.write_text(orig);bad=copy.deepcopy(expected);bad['0']['split']='train';rejected('switched_split',lambda:reader(p,bad,seal))
rejected('forbidden_predictor_input',lambda:predict({'pt':groups[0]['pt'],'ciphertext':groups[0]['ct']},START))
corrupt=copy.deepcopy(rows);corrupt[0]['prediction']['S2']+=1;p.write_text(''.join(json.dumps(r)+'\n' for r in corrupt));rejected('valid_hash_scientific_corruption',lambda:reader(p,expected,digest(corrupt)))
rejected('missing_finalizer_row',lambda:finalize(out[:-1],{'A':ids}))
zero=copy.deepcopy(out);zero[0]['E8']=None;assert finalize(zero,{'A':ids})['A']['status']=='missing_or_zero_total';checks['zero_total']=True
fake=[]
for i in range(16):fake.append({'id':str(i),'cell':'A','pred':{'S2':100.,'E8':.2},'S2':100,'E8':.2})
assert finalize(fake,{'A':ids})['A']['both'];fake[0]['pred']['S2']=1000
for row in fake:row['pred']['S2']=1000
assert not finalize(fake,{'A':ids})['A']['both'];checks['changed_verdict']=True
p.write_text(orig);print(json.dumps({'seed':276022,'groups':len(groups),'checks':checks,'pass':all(checks.values())},indent=2))
from compare import compare
assert compare(v,v)==[]
other=copy.deepcopy(v);other['A']['both']=not other['A']['both'];assert not all(d['pass'] for d in compare(other,v))
