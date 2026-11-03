from m65_common import *
from m65_models import *
from m65_source import fetch,packet
from m65_search import solve,compare,tables,independent_encrypt
from m65_verify import provenance
import numpy as np,shutil

def sources():
 t=time.monotonic();old=read(ROOT/'results/marathon64_20261103/SOURCES.json');excluded=set(old['excluded'])|{x['book']for x in old['books']}|{11,84,434,903,917,1024};stages=read(R/'PROPOSALS.json')['sources'];assert not excluded.intersection(sum(stages.values(),[]));records=[fetch(b)for b in sum(stages.values(),[])];assert len({r['normalized_sha256']for r in records})==10
 write(R/'SOURCES.json',dict(books=records,stages=stages,excluded=sorted(excluded),inventory_sha256=sha(ROOT/'results/marathon64_20261103/SOURCES.json'),scope='Disjoint IDs from inherited M59-M64 inventory plus Stage1 H3 books. Model/scorer training11/84 remains inherited; gate books are unseen by scorer training. Verbatim normalized public-prose windows with artificial seams.'))
 for bid in [11,84]:shutil.copyfile(ROOT/f'results/a27_eye_run_957_20261103/generated/books/text{bid}.txt',G/'books'/f'text{bid}.txt')
 shutil.copyfile(ROOT/'results/a27_eye_run_957_20261103/generated/books/lm27.npy',G/'lm27.npy');charge('source_preflight',time.monotonic()-t);clock('sources_checkpoint')
def build():
 t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m65_native.cpp','-o',str(G/'census963.dylib')],check=True);subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m64_pin_basenull_kernel.cpp','scripts/m64_pin_basenull_detect.cpp','-o',str(G/'null956.dylib')],check=True);rows=[]
 for m in IDS:
  B,_=chart(m);assert len(B)==len(set(B))==27;count=0
  for d in range(3):
   for h in range(voices(m)):
    for r in range(27):
     p=action(m,d,h,r);assert sorted(p)==list(range(83));assert not set(p[x]for x in B).intersection(B),(m,d,h,r);count+=83
  rows.append(dict(model=m,positions_checked=count,bank=list(B),voice_count=voices(m),all_generators_bijective_and_no_double_safe=True))
 orders={}
 for m,wanted in [('SG6',6),('SG24',24),('SG12',12)]:
  gens=groupdata(m)[1];closed={tuple(range(83))};todo=list(closed)
  while todo:
   p=todo.pop()
   for g in gens:
    z=tuple(p[g[i]]for i in range(83))
    if z not in closed:closed.add(z);todo.append(z)
  assert len(closed)==wanted,(m,len(closed));orders[m]=len(closed)
 write(R/'ACTION_CONTROLS.json',dict(label='PASS',rows=rows,generated_group_orders=orders,shared_definition_disclosed=True));charge('build_and_action_controls',time.monotonic()-t);clock('build_checkpoint')
def facts(ct,pairs):
 return dict(no_adjacent_doubles=all(x!=y for b in ct for x,y in zip(b,b[1:])),symbol_range=all(type(x)is int and 0<=x<83 for b in ct for x in b),exact_lengths=list(map(len,ct))==L,opening_forks=list(map(len,ct))==L and all(ct[i][:f]==ct[j][:f]and ct[i][f]!=ct[j][f]for i,j,f in TREE),shifted_copied_pairs=len(pairs)==18 and all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in pairs))
def hard():
 clock('hard_before');t=time.monotonic();spent=used();rows=[];costs=[];faults=0
 for mi,m in enumerate(IDS):
  cases=[]
  for i,bid in enumerate(read(R/'SOURCES.json')['stages']['hard']):
   key=drawkey(m,963110000+100*mi+i);src=packet(m,bid,963100000+100*mi+i,key);ct=encode(m,key,src['plaintext']);name=f'HARD_{m}_{i}';f=facts(ct,src['pairs']);pchars=provenance(src);assert decode(m,key,ct)==src['plaintext'];assert independent_encrypt(m,key,src['plaintext'])==ct;co=collections.Counter(flatten(ct));n=1027;entropy=-sum(v/n*math.log2(v/n)for v in co.values())
   write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=ct));write(G/'answers'/f'{name}.json',dict(key=key,source=src));cases.append(dict(case=i,book=bid,key=key,facts=f,provenance_characters=pchars,ciphertext_sha256=digest(ct),labels_seen=len(co),entropy=entropy,pearson_chisq=83*sum(v*v for v in co.values())/n-n))
   for fact in ['no_adjacent_doubles','symbol_range','exact_lengths','opening_forks','shifted_copied_pairs']:
    bad=[b[:]for b in ct]
    if fact=='no_adjacent_doubles':bad[0][1]=bad[0][0]
    elif fact=='symbol_range':bad[0][0]=83
    elif fact=='exact_lengths':bad[0].pop()
    elif fact=='opening_forks':bad[1][0]=(bad[1][0]+1)%83
    else:
     b,s,c,z,n=src['pairs'][0];w=ct[c][z:z+n];idx=next((j for j,a in enumerate(w)if w.count(a)>1),None)
     if idx is None:bad[c][z]=bad[c][z+1]
     else:bad[c][z+idx]=next(a for a in range(83)if a not in w)
    assert not facts(bad,src['pairs'])[fact],(m,i,fact);faults+=1
  failed=sorted({k for c in cases for k,v in c['facts'].items()if not v});row=dict(model=m,label='MECH_INCOMPATIBLE'if failed else'HARD_FACTS_PASS',failed=failed,cases=cases);rows.append(row)
  if not failed:
   inp=read(G/'inputs'/f'HARD_{m}_0.json');out=solve(inp);write(G/'outputs'/f'COST_{m}.json',out);audit=compare(inp,out);assert any(c['key']==cases[0]['key']for c in out['candidates']);cost=out['seconds']+audit['seconds'];costs.append(dict(model=m,label='TOO_BIG'if cost>900 else'COST_READY',seconds=cost,domain=domain(m),audit=audit))
  write(R/'HARD_FACTS.json',dict(rows=rows,faults_caught=faults,flatness_diagnostic_only=True));write(R/'COST.json',dict(rows=costs));clock('hard_model_checkpoint',model=m,label=row['label'])
 charge('hard_generation_validation',max(0,time.monotonic()-t-(used()-spent)));clock('stage2_hard_checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
