from m64_pin_common import *
from m64_models import *
from m64_source import fetch,packet
from m64_search import solve,compare,tables,lib,array,independent_encrypt
from m64_pin_baseverify import provenance
import numpy as np

def sources():
 clock('stage2_before');t=time.monotonic();old=read(ROOT/'results/cyclewalk_geometry_956_20261103/SOURCES.json');excluded=set(old['inherited_excluded'])|{b['book']for b in old['books']}
 stages=dict(hard=[92,93,95,96],pilot=[97,99],gate=[113,1155,2020,2097]);assert not excluded.intersection(sum(stages.values(),[]));records=[fetch(b)for b in sum(stages.values(),[])];assert len({r['normalized_sha256']for r in records})==10
 write(R/'SOURCES.json',dict(books=records,stages=stages,excluded=sorted(excluded),inventory_sha256=sha(ROOT/'results/cyclewalk_geometry_956_20261103/SOURCES.json'),scope='Fresh IDs against allowed945-956 inherited inventories. Named in-progress954/957 sources are prohibited and were not inspected; no claim about undisclosed source selections. Normalized public prose concatenated at artificial seams.'))
 for r in records:print(canon(r),flush=True)
 write(R/'SOURCE_PREFLIGHT_CORRECTION.json',dict(before_any_new_synthetic_test=True,old_gate_books=[1206,1407,1695,1718],active_gate_books=stages['gate'],reason='1206 appears in inherited exclusion inventory; replace complete proposed gate cohort before generation. Hard/pilot and all models unchanged.',active_model_sha256=sha(ROOT/'scripts/m64_models.py'),source_sha256=sha(ROOT/'scripts/m64_source.py')))
 charge('source_fetch_preflight',time.monotonic()-t);clock('sources_checkpoint')
def build():
 clock('build_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m64_native.cpp','scripts/m64_recount.cpp','-o',str(G/'census958.dylib')],check=True);checks=0
 for m in SURV:
  P,A=tables(m);inv=np.empty((3,27,83),np.int32);lib().audit_actions958(SURV.index(m),inv.ctypes.data)
  for d in range(3):
   for r in range(27):
    aa=A[d,r].tolist();assert sorted(aa)==list(range(83));assert all(inv[d,r,aa[s]]==s for s in range(83));assert not set(aa[s]for s in BANK).intersection(BANK);checks+=83
 write(R/'ACTION_CONTROLS.json',dict(label='PASS',checked_positions=checks,all_810_generators=True,production_python_vs_independent_cpp=True,no_double_bank_disjoint=True));charge('build_and_finite_action_controls',time.monotonic()-t);clock('build_checkpoint')
def facts(ct,pairs):return dict(no_adjacent_doubles=all(x!=y for b in ct for x,y in zip(b,b[1:])),symbol_range=all(type(x)is int and 0<=x<83 for b in ct for x in b),exact_lengths=list(map(len,ct))==L,opening_forks=list(map(len,ct))==L and all(ct[i][:f]==ct[j][:f]and ct[i][f]!=ct[j][f]for i,j,f in TREE),shifted_copied_pairs=len(pairs)==18 and all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in pairs))
def hard():
 clock('hard_before');t=time.monotonic();spent=used();rows=read(R/'HARD_FACTS.json')['rows']if(R/'HARD_FACTS.json').exists()else[];costs=read(R/'COST.json')['rows']if(R/'COST.json').exists()else[]
 for mi,m in enumerate(IDS):
  if any(r['model']==m for r in rows):continue
  cases=[]
  for i,bid in enumerate(read(R/'SOURCES.json')['stages']['hard']):
   key=drawkey(m,958110000+100*mi+i);src=packet(m,bid,958100000+100*mi+i,key);ct=encode(m,key,src['plaintext']);name=f'HARD_{m}_{i}';f=facts(ct,src['pairs']);pchars=provenance(src)
   if m in SURV+['WD']:assert decode(m,key,ct)==src['plaintext']and independent_encrypt(m,key,src['plaintext'])==ct
   write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=ct));write(G/'answers'/f'{name}.json',dict(key=key,source=src));cases.append(dict(case=i,book=bid,key=key,facts=f,provenance_characters=pchars,ciphertext_sha256=digest(ct)))
  failed=sorted({k for c in cases for k,v in c['facts'].items()if not v});row=dict(model=m,label='MECH_INCOMPATIBLE'if failed else'HARD_FACTS_PASS',failed=failed,cases=cases);rows.append(row)
  if not failed:
   inp=read(G/'inputs'/f'HARD_{m}_0.json');out=solve(inp);write(G/'outputs'/f'COST_{m}.json',out);audit=compare(inp,out);assert any(c['key']==cases[0]['key']for c in out['candidates']);cost=out['seconds']+audit['seconds'];costs.append(dict(model=m,label='TOO_BIG'if cost>900 else'COST_READY',seconds=cost,domain=domain(m),audit=audit))
  write(R/'HARD_FACTS.json',dict(rows=rows));write(R/'COST.json',dict(rows=costs));clock('hard_model_checkpoint',model=m,label=row['label'])
 charge('hard_generation_and_validation',max(0,time.monotonic()-t-(used()-spent)));clock('stage2_hard_checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
