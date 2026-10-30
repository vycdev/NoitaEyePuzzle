#!/usr/bin/env python3
import itertools,json,math,pathlib,importlib.util,sys
sys.dont_write_bytecode=True
P=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('exact580',P/'run.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
r.clock('additional_controls_start')
hist=json.loads((P.parent/'isomorph_bit_budget_20261030/STAGE1.json').read_text());fs=[]
for f in hist['families']:
 fs.append(r.fixture(f['reader']+'_specified_correct',int(f['reader']=='LF4'),f['plant_cipher'],[[0,2,1,2,5]],'full_arrow',f['sigma']))
assert all(f['assertion_holds'] for f in fs)
a=r.run(5,0,fs,'scatter');b=r.run(5,0,fs,'forward');assert a['counts']==b['counts']==[[480,480],[160,120]]
rows=r.canonical(fs,a);assert rows==r.canonical(fs,b)
(P/'ARROWS.json').write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n');(P/'generated'/'empty_rebuild'/'ARROWS.json').write_text(json.dumps(r.canonical(fs,b),indent=2,sort_keys=True)+'\n')
seeds={};checks=[]
for n in (6,7):
 k=r.key(n);perms=list(itertools.permutations(range(n)));seeds[str(n)]=[r.trans(k,g) for g in perms[:12]]
 for lf in (0,1):
  start=k['r'];sp=next(i for i in range(n) if i not in start);tests=0
  for g in perms[::max(1,len(perms)//100)]:
   mid=[g[i] for i in start];midsp=next(i for i in range(n) if i not in mid)
   if lf and g[sp]!=midsp:continue
   for h in perms[::max(1,len(perms)//100)]:
    end=[h[i] for i in mid];endsp=next(i for i in range(n) if i not in end)
    if lf and h[midsp]!=endsp:continue
    hg=tuple(h[g[i]] for i in range(n));assert not lf or hg[sp]==endsp
    assert r.trans(r.trans(k,g),h)==r.trans(k,hg);tests+=1
  checks.append({'N':n,'reader':'LF4' if lf else 'TC1','composition_checks':tests})
(P/'SEEDS_AND_CLOSURE.json').write_text(json.dumps({'seed_rule':'first twelve lexicographic site permutations applied to the single explicitly defined base mechanics; initial deck shown is identity transformed, support includes all decks','seeds':seeds,'sampled_compositions':checks},indent=2,sort_keys=True)+'\n')
r.clock('additional_controls_pass')
print('PASS correct arrows, seeds, compositions',checks)
