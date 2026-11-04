"""Independent finite-menu expansion and complete call-coverage audit."""
from tol1001_common import *
from tol1001_recount import parse_input

def independent_variants(entry,A):
 alpha='abcdefghijklmnopqrstuvwxyz 'if A==27 else'abcdefghijklmnopqrstuvwxyzäöå '
 lengths=[30,30,30,6,11,6,25,25,25];prefixes=[(s or '')[:n]for s,n in zip(entry['prefixes'],lengths)];maps=[{},dict(v='w',w='v'),dict(c='k',k='c')]
 if A==30:maps.append({'ä':'a','å':'a','ö':'o'})
 unique=[]
 for mapping in maps:
  transformed=tuple(''.join(mapping.get(c,c)for c in s)for s in prefixes)
  if transformed not in unique:unique.append(transformed)
 return [[[alpha.index(c)for c in s]for s in p]for p in unique]

def main():
 clock('stage5_coverage_before');index=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');calls=[json.loads(s)for s in(G/'calls1001.jsonl').read_text().splitlines()];byname={r['name']:r for r in calls};result=[]
 for j,A in enumerate([27,30]):
  if A not in read(R/'GATE1001_RESULT.json')['authorized']:continue
  menus={}
  for kind in ['real','decoy']:
   spec=index[f'A{A}_{kind}'];p=ROOT/spec['path'];assert sha(p)==spec['sha256'];menus[kind]=[json.loads(s)for s in p.read_text().splitlines()]
  assert len(menus['real'])==2000 and len(menus['decoy'])==200
  certs=read(R/f'EYE_NULL_CERTIFICATES1001_{A}.json');parents=read(R/f'EYE1001_RESULT.json')if(R/f'EYE1001_RESULT.json').exists()else read(R/'EYE1001_RESULT.json');actual=next(r for r in parents['rows']if r['A']==A)
  counters=collections.Counter();expected=set()
  def consume(name,entry,cthash,kind):
   for v,c in enumerate(independent_variants(entry,A)):
    callname=f'{name}_v{v}';assert callname not in expected;expected.add(callname);assert callname in byname,('MISSING MENU CALL',callname)
    s=byname[callname];d=parse_input(G/'inputs'/(callname+'.in'),False);assert d['crib']==c and d['A']==A and d['e']==0 and d['orth']==0 and s['model']=='M61_A4' and d['cap']==60
    assert d['dom']==[list(range(A)),list(range(A)),[0],[0]]and d['fixed']==[-1]*83 and d['B']==9 and list(map(len,d['ct']))==L and d['mode']==0 and d['fault']==0 and d['limit']==1000
    assert digest(d['ct'])==cthash;assert s['hits']==0 and s['exhaustive'],('NONEMPTY OR CAPPED',callname)
    counters[kind]+=1
  for kind in ['real','decoy']:
   for i,e in enumerate(menus[kind]):consume(f'EYE_{A}_{kind}_m{i:04d}',e,certs[0]['parent_sha256'],kind)
  for i in range(4):
   assert certs[i]['seed']==1001900000+4*j+i and certs[i]['label']=='NULL_CERTIFIED'
   indices=sorted(random.Random(1001910000+100*j+i).sample(range(2000),500))
   for idx in indices:consume(f'EYE_NULL_{A}_n{i}_m{idx:04d}',menus['real'][idx],certs[i]['null_sha256'],'null')
  observed={n for n in byname if n.startswith((f'EYE_{A}_',f'EYE_NULL_{A}_'))};assert observed==expected,('COVERAGE SET MISMATCH',A)
  for kind in ['real','decoy','null']:assert actual[f'{kind}_calls']==counters[kind]
  lengths={kind:sorted({sum(len((s or '')[:n])for s,n in zip(e['prefixes'],[30,30,30,6,11,6,25,25,25]))for e in menus[kind]})for kind in ['real','decoy']}
  result.append(dict(A=A,actual_literal_crib_lengths=lengths,parent_real=2000,parent_decoy=200,parent_null=2000,expected_and_observed_native_calls=dict(counters),calls=len(expected),complete_exact_name_set_equal=True,all_variant_cribs_and_parent_null_ciphertexts_equal=True,all_empty_no_caps=True));print('coverage',A,len(expected),flush=True)
 write(R/'COVERAGE_RECOUNT1001.json',dict(status='PASS',rows=result,total_eye_calls=sum(r['calls']for r in result)));clock('stage5_coverage_checkpoint')
if __name__=='__main__':main()
