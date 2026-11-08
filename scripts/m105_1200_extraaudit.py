"""Audit EVERY complete reduced key set, including free observed glyph naming.

This adds verification only. The frozen R engine and its settings never change.
"""
from m105_1200_models import *
from m105_1200_supervisor import run
def pattern(seq):
 seen={};return tuple(seen.setdefault(x,len(seen))for x in seq)
@lru_cache(None)
def context_patterns(groups,steps,reset,edge):
 active=[0,1,26];ids=sorted(set(groups[a]for a in active));out=set()
 for values in itertools.product(range(len(steps)),repeat=len(ids)):
  tau=dict(zip(ids,values))
  for perm in itertools.permutations(active):
   seq=[]
   for t in list(range(26))+[49,50]:
    base=t if t<49 else t-54
    for prev in perm:
     delta=0 if t==0 or(reset and t%reset==0)or(edge and t==49)else steps[tau[groups[prev]]]
     tab=rankperm((base+delta)%13)
     seq.extend(tab[a+1]for a in perm)
   out.add(pattern(seq))
 return frozenset(out)
def quotient():
 comparators={name:context_patterns(tuple(range(27)),steps,0,False)for name,steps in [('M1-3',(0,1,2)),('M1-6',tuple(range(6)))]};rows=[]
 for d in designs():
  s=context_patterns(tuple(d['groups']),tuple(d['steps']),d['reset_interval'],d['reset49']);others=comparators['M1-3']|comparators['M1-6'];witness=s-others
  assert witness,('No separating quotient key table',d['name'])
  rows.append(dict(name=d['name'],candidate_patterns=len(s),M13_patterns=len(comparators['M1-3']),M16_patterns=len(comparators['M1-6']),candidate_only_patterns=len(witness),witness_sha256=hashlib.sha256(bytes(next(iter(witness)))).hexdigest()))
 dump('QUOTIENT_NONRENAMING1200',dict(status='PASS',rows=rows,arbitrary_glyph_renaming_quotiented=True,all6_active_alphabet_permutations_included=True,active_letters=[0,1,26],clock_cells=list(range(26))+[49,50],fixed_host=dict(period=13,rank=0,multiplier=1,power=1,shift=0,body=0,offset=0),scope='Complete reduced encoder-context key tables, all active tau assignments. Canonical output equality patterns quotient arbitraryS83 glyph naming, and all6input-alphabet renamings are included. Every candidate has a table pattern outside both comparator sets. No claim over every possible full AF mechanical-coordinate gauge.',Eye_bytes_opened=False))
def fullsets():
 src=(ROOT/'scripts/m105_1200_selftest.cpp').read_text().replace('#include <set>','#include <set>\n#include <iomanip>')
 src=src.replace('ofstream receipt(argv[2]);','ofstream keysfile(argv[3]);ofstream receipt(argv[2]);')
 marker="  if(z)receipt<<',';receipt<<"
 emit=r'''  keysfile<<"{\"case\":"<<z<<",\"A\":"<<en.A<<",\"planted\":[";
  bool comma=false;for(auto&rr:pt)for(int x:rr){if(comma)keysfile<<',';keysfile<<x;comma=true;}keysfile<<"],\"keys\":[";comma=false;
  for(const auto&ss:got){if(comma)keysfile<<',';keysfile<<quoted(ss);comma=true;}keysfile<<"]}\n";
'''
 assert marker in src;src=src.replace(marker,emit+marker)
 sp=G/'tmp/m105_1200_fullsets.cpp';sp.write_text(src);binary=G/'m105_1200_fullsets'
 with(G/'logs/fullsets_build.log').open('w')as f:m=run(['/usr/bin/clang++','-O2','-std=c++17','-I',str(ROOT/'scripts'),str(sp),'-o',str(binary)],120,G/'logs/fullsets_build.resource.json',stdout=f)
 assert m['reason']=='EXIT',m
 ds={d['name']:d for d in designs()};rows=[]
 for name in read(R/'CONTROLS1200.json')['passing']:
  cfg=ds[name];ip=G/f'inputs/fullsets_{name}.txt';ip.write_text(' '.join(map(str,[cfg['r'],*cfg['groups'],*cfg['steps'],cfg['reset_interval'],int(cfg['reset49'])]))+'\n');op=G/f'outputs/fullsets_{name}.jsonl';rp=G/f'outputs/fullsets_{name}_oracle.json'
  with(G/f'logs/fullsets_{name}.log').open('w')as f:m=run([str(binary),str(ip),str(rp),str(op)],60,G/f'logs/fullsets_{name}.resource.json',stdout=f)
  assert m['reason']=='EXIT',m;ref=read(rp);cases=[]
  for record,oracle in zip([json.loads(s)for s in op.read_text().splitlines()],ref['cases']):
   A=record['A'];planted=tuple(record['planted']);buckets=collections.Counter();texts=collections.Counter()
   for key in record['keys']:
    fields=key.split('|');pt=tuple(map(int,fields[2]));assert len(pt)==4
    if pt==planted:kind='identity_plaintext'
    else:
     renamings=[perm for perm in itertools.permutations(range(A))if tuple(perm[a]for a in planted)==pt]
     if renamings:
      perm=renamings[0];kind='active_alphabet_reflection'if perm==tuple(reversed(range(A)))else'active_alphabet_permutation'
     else:kind='other_finite_trace_collision'
    buckets[kind]+=1;texts[pt]+=1
   assert len(record['keys'])==oracle['complete_solutions']and sum(buckets.values())==len(record['keys'])
   cases.append(dict(case=record['case'],active_alphabet=A,complete_observed_keys=len(record['keys']),distinct_plaintexts=len(texts),classified=dict(buckets),all_covered=True,independent_complete_keysets_equal=oracle['equal']))
  assert len(cases)==12;rows.append(dict(name=name,keys=sum(c['complete_observed_keys']for c in cases),classes=dict(sum((collections.Counter(c['classified'])for c in cases),collections.Counter())),cases=cases,full_keysets=pin(op),independent_oracle=pin(rp)))
 dump('FULL_KEYSET_SYMMETRY1200',dict(status='PASS',designs=rows,puzzles=48,complete_observed_keys=sum(r['keys']for r in rows),every_key_classified=True,unused_full_sigma_completions_quotiented=True,scope='The SAME full keysets used by the independent12-case native oracle, with unknown observed glyph naming, are exhaustively classified. Identity means planted plaintext; active-alphabet permutations/reflections and all remaining finite trace collisions are separate buckets. These tiny underdetermined collisions are not claimed as universal1027-cell symmetry transforms; the separate fixed-naming audit retains the exact fullA27 power1 reflection proof. Every enumerated key is independently legal by the exhaustive literal-rank oracle.',source=pin(sp),binary=pin(binary),Eye_bytes_opened=False))
if __name__=='__main__':
 clock('complete_reduced_keyset_audit');quotient();fullsets();print('Full reduced symmetry coverage and glyph-quotient nonrenaming PASS',flush=True)
