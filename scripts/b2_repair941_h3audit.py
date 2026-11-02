from b2_repair941_native import *
import random,collections
def run():
 t=time.monotonic();stage('5_START');e=provision();source=ROOT/'scripts/h3_fullkey926_search.cpp';text=source.read_text()
 pins=read(ROOT/'results/h3_fullkey_20261102/GATE_FREEZE.json');assert sha(source)==pins['files'][str(source.relative_to(ROOT))]
 floorprune='if(score<bound)return false;' in text;wordprune='if(wordcost>ceiling904+1e-9)' in text
 if not floorprune and not wordprune:
  write(R/'H3_AUDIT.json',dict(label='H3_NO_PRUNE',source_sha256=sha(source)));return
 path=G/'H3_ORIGINAL.dylib';subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(source),'-o',str(path)],check=True)
 # Execute physical functions without importing926 common (which writes its
 # historical generated tree). The independently written functions are unchanged.
 namespace=dict(math=math,collections=collections,L=L,OFF=[sum(L[:i]) for i in range(9)])
 ps=(ROOT/'scripts/h3_fullkey926_physical.py').read_text();ps=ps.replace('from h3_fullkey926_common import *','')
 exec(compile(ps,'step941_owned_h3_physical','exec'),namespace)
 x=read(OG/'boundary_witness.json');pt=x['plaintext'];rng=random.Random(941400000);k=dict(A=27,w=[rng.randrange(27) for _ in range(6)],mul=rng.randrange(1,83),off=rng.randrange(83));cipher=namespace['physical'](pt,k,'H3')
 assert namespace['decode'](cipher,k,'H3')==pt
 ff=e.features_v3(pt,27);assert e.accepts_v3(ff,e.RULE,27)
 repair=Repair(e,'H3_ORIGINAL');key=k['w']+[k['mul'],k['off']]
 # Legal full text with prunes disabled; same frozen native evaluation code.
 c=arr(e,sum(cipher,[]));w=arr(e,k['w']);out=e.np.full(1027,-1,e.np.int32);score=C.c_double();matched=C.c_int();repair.ceiling(1e300)
 ok=repair.n.lib.eval898(ptr(c),None,ptr(w),k['mul'],k['off'],None,-1e300,ptr(out),C.byref(score),C.byref(matched));assert ok and packet(out.tolist())==pt
 native,_,nr=repair.evaluate(cipher,key,ff['score'],1e300)
 labels,_=repair.n.labels(cipher,27)
 accepted,_,rc=repair.search(cipher,k['w'][:2]+[-1]*4,labels=labels,floor=ff['score'],ceiling=1e300,strict=False)
 target=tuple(key);missing=target not in accepted;assert not native and missing,'Expected shared boundary fault did not reproduce'
 write(R/'H3_AUDIT.json',dict(label='H3_UNSOUND',source_sha256=sha(source),engine_sha256=sha(ROOT/'scripts/h3_fullkey926_engine.py'),native_wrapper_sha256=sha(ROOT/'scripts/h3_fullkey926_native.py'),prefix_floor=floorprune,word_cost_prune=wordprune,diagnostic_seed=941400000,key=k,oracle_score=ff['score'],native_evaluation=nr,oracle_complete_accepts=True,legal_physical_reencrypt=True,target_missing=True,two_symbols_supplied=True,reduced_width_search=rc,accepted_keys=len(accepted),stress_early_stop='First exact-floor failure is conclusive; no H3_SOUND claim or300-case success claim',gate_draft_do_not_submit=True,seconds=time.monotonic()-t))
 (R/'H3_A27_DO_NOT_SUBMIT.md').write_text('# H3 A27 draft held\n\nDo not submit926 REQUEST_DRAFT.json or h3_key_gate. Its identical native score-floor test discards a fully legal, v3-accepted exact-floor H3 plaintext in the four-unknown-symbol search.926 files remain untouched. Build a new H3 copy removing BOTH native language prunes (or use the proved margins), keep the unchanged zero-tolerance complete callback, run the full independent/boundary suite, re-price and freeze a fresh H3 A27 gate. The old gate draft cannot certify the repaired engine. This does not affect936 H3 A30, which has integer-only legality decisions.\n')
 elapsed=time.monotonic()-t;assert elapsed<=600;charge('5_h3_prefix_boundary_audit',elapsed);stage('5_CHECKPOINT',h3='H3_UNSOUND')
if __name__=='__main__':run()
