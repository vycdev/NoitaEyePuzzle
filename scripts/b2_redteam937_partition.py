from b2_redteam937_common import *
from b2_redteam937_model import physical
from b2_redteam937_compare import load_set,packet
import ctypes as C,random,collections
t=time.monotonic();stage('4_START');e=provision()
exe=G/'partition937.dylib';subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/b2_redteam937_partition.cpp'),'-o',str(exe)],check=True)
lib=C.CDLL(str(exe));lib.routecounts937.argtypes=[C.c_int,C.c_int,C.c_void_p]
nominal=27**6*82*83;per=27**4*82*83;assert 729*per==nominal==2636783848134
fixes=[(a,b) for a in range(27) for b in range(27)];rng=random.Random(937030000);samples=[]
for i in range(10000):
 w=[rng.randrange(27) for _ in range(6)];m=rng.randrange(1,83);o=rng.randrange(83);matches=[j for j,xy in enumerate(fixes) if xy==tuple(w[:2])]
 assert matches==[27*w[0]+w[1]];samples.append((w,m,o,matches[0]))
name='GATE_01_NONE';inp=read(G/'packets'/f'{name}.json');a,b=inp['supplied'];fixed=[a,b]+[-1]*4;counts=e.np.zeros(720,e.np.uint64);lib.routecounts937(a,b,counts.ctypes.data)
assert int(counts.sum())==27**4
production_counts=[e.routecount(27,r,tuple(fixed)) for r in range(720)];assert counts.tolist()==production_counts
indstats=next(x for x in read(R/'LEGAL_COMPARE.json')['rows'] if x['case']==name)['independent_stats']
source=JOB/'results/small_key_gate/generated';chunk_index=27*a+b;cp=source/'chunks/01_NONE'/f'{chunk_index:04d}.json';receipt=read(cp)
labels=read(source/'inputs/01_NONE.json')['labels'];weighted=sum(int(counts[r]) for r,m,o in labels)
assert weighted==receipt['tested_words']==indstats[3]
keys,texts=load_set(G/'legal'/f'{name}.json');decisions=read(G/'final_oracle'/f'{name}.json');base=e.read(e.D917/'generated/pins/904/CALIBRATION.json')['rules']['27']
base_count=sum(decisions['features'][h]['score']>=base['ngram_floor'] and decisions['features'][h]['unigram_cost']+2*decisions['features'][h]['oov_chars']<=base['word_ceiling'] for h in keys.values())
accepted=sum(decisions['decisions'][h] for h in keys.values())
assert base_count==receipt['base_survivors'] and accepted==receipt['accepted_count']
controls=[]
for case in ['00_PLANT','02_PLANT','04_PLANT']:
 g=read(source/'grades'/f'{case}.json');op=source/'outputs'/f'{case}.json';assert g['complete'] and sha(op)==g['output_sha256'];best=read(op)['best'];cipher=read(source/'inputs'/f'{case}.json')['ciphertext']
 assert physical(best['plaintext'],best['key'])==cipher
 assert physical(cipher,best['key'],True)==best['plaintext']
 controls.append(dict(case=case,characters=1027,exact_reencryption=True,exact_independent_decode=True,input_sha256=sha(source/'inputs'/f'{case}.json'),output_sha256=sha(op)))
m=e.models(27);assert float(m['lp'].max())<=0 and m['unknown_cost']>=0
word_min=min(e.math.log((m['total']+.1*(m['V']+1))/(v+.1)) for v in m['counts'].values());assert word_min>=0
elapsed=time.monotonic()-t;assert elapsed<=600
out=dict(label='ENGINE_AGREES',nominal_keys=nominal,chunk_count=729,nominal_keys_per_chunk=per,partition_rule='chunk=27*w[0]+w[1]; inverse=(chunk//27,chunk%27)',sample_count=10000,sample_seed=937030000,sample_exactly_once=10000,sample_sha256=digest(samples),chunk_nominal_counts=[per]*729,independent_route_counts=counts.tolist(),production_route_counts_identical=True,graded_null_chunk=dict(case='01_NONE',chunk=chunk_index,fixed=fixed,receipt_sha256=sha(cp),tested_words=weighted,independent_legal_keys=len(keys),independent_base_survivors=base_count,independent_accepted=accepted,production_receipt_agrees=True,reused_stage2_full_chunk_enumeration=True),graded_plant_controls=controls,monotone_model=dict(max_fourgram_log_probability=float(m['lp'].max()),min_known_word_cost=word_min,unknown_word_cost=m['unknown_cost'],oov_gamma=2.,all_prefix_increments_have_required_sign=True),seconds=elapsed)
write(R/'PARTITION.json',out);charge('4_partition_and_independent_spot_checks',elapsed);stage('4_CHECKPOINT',label='ENGINE_AGREES')
