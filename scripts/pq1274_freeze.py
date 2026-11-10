"""Source alias check and protocol commitment before any new reference packet."""
from pq1274_common import *
import html,urllib.request,urllib.parse

def run():
 clock('stage1_freeze_before');assert read(R/'STAGE0.json')['passed']
 subprocess.run(['git','fetch','origin','main'],timeout=90,check=True)
 ns=dict(globals());defs(G/'frozen/rw1264_sources.py',{'norm','audit','available'},ns)
 a=ns['audit']();assert any('tcsync_1273' in f['path'] for f in a['files'])
 checks=[]
 for b in read(R/'SOURCES.json')['books']:
  assert ns['available'](b['title'],a)
  ids=([int(b['id'][3:])] if b['id'].startswith('PG:') else [])+b.get('PG_aliases',[])
  assert not set(ids)&set(a['numeric'])
  assert all(ns['norm'](u) not in a['strings'] for u in b.get('provider_links',[]))
  checks.append(dict(id=b['id'],title=b['title'],passed=True))
 dump('ALIAS_CHECK',dict(passed=True,through_step=1273,revision=a['revision'],metadata_files=len(a['files']),audit=pin(G/'source_audit.json'),books=checks,scope='Exact provider IDs, normalized titles, linked PG/Runeberg aliases in all prior committed reservation/source/novelty metadata. Includes1273. Does not prove author/translation independence.'))
 c=corpora()
 for lang in ('en','fi'):(G/f'corpus_{lang}.txt').write_text(' '.join(map(str,c[lang][0]))+' -1 '+' '.join(map(str,c[lang][1]))+'\n')
 clock('native_compile_before');subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/pq1274_native.cpp'),'-o',str(G/'native')],check=True,timeout=60)
 native_check=subprocess.check_output([str(G/'native'),'check',str(G/'native_check.txt')],timeout=30,text=True);assert json.loads(native_check)['passed']
 # Exact finite sampler check: ascending-maximum factorization is a bijection
 # between tapes of length2 and defect2 endpoints; identity is the sole length0.
 ns=dict(globals());defs(G/'frozen/tc2_1165_models.py',{'defect','endpoint','canonical_tape'},ns)
 finite=[]
 for n in (3,4,5,6):
  endpoints=set()
  for j in range(1,n):
   for k in range(j+1,n):
    for u in range(j):
     for v in range(k):endpoints.add(tuple(ns['endpoint']([(u,j),(v,k)],n)))
  exhaustive={p for p in itertools.permutations(range(n)) if ns['defect'](p)==2}
  assert endpoints==exhaustive
  finite.append(dict(n=n,defect2_endpoints=len(endpoints),all_permutations_checked=math.factorial(n)))
 dump('NATIVE_PRECHECK',dict(passed=True,python_supplied_key_encode_plants=10,finite_sampler_checks=finite,native=pin(G/'native'),sampler='Exact1262 endpoint laws ported to C++; unbiased bounded SplitMix64 draws replace Python RNG. Source branching, rejection predicates and endpoint priors preserved; no Eye data passed to native.'))
 p=dict(version='pq1274-v1.1',pre_reference_correction='v1 driver passed False to native stoi rather than0; native aborted during argument parsing before any plant. Corrected boolean serialization; no model/statistic/budget change. Original protocol retained as PROTOCOL_V1.json.',start_utc=START.isoformat(),limit_seconds=9000,workers=1,max_processes_or_threads=2,framing='Exact1272 nine lengths and opening tree. Position0 original c1 after marker removal, conventional header retained.',message_order=NAMES,lengths=L,pairs=PAIRS,dedup=DEDUP,statistics=['dedup H16 (primary),80 cells','raw all36 H16,576 cells','dedup H16 without E1/W1,64 cells'],eye_values=[12,29,4],prior_exposure='These statistics and all9 messages were already exposed in1272. This is frozen fresh-reference calibration, not a held-out Eye prediction.',source_pin=pin(R/'SOURCES.json'),alias_pin=pin(R/'ALIAS_CHECK.json'),stage0_pin=pin(R/'STAGE0.json'),source_model=dict(P='1272 independent contiguous prose suffix redrawn for EACH child at EVERY split',T='1272 first child retains parent; every later child independently replaces each suffix character by uniformly chosen different A27 character with probability q. Distinct fork characters forced. Same exact opening tree; no Eye copy masks.',q='T1..T6 => q=1/8,1/4,3/8,1/2,5/8,3/4. Effective pair mismatch differs from q at nested splits.',books='Two fresh public works/language, alternate packet index%2. A27 accent fold, SPACE.'),key_prior='Exact1262 C0nd/L1249/W4/W8, shared random reset deck, readers3a, all729 no-double conditions. Native exact endpoint sampler uses portable unbiased SplitMix64.',A=dict(laws=['C0nd'],second_free_null='Not included:1272 builder supports one shared reset deck. Independent group resets do not preserve the required shared openings without an additional conditioning law.',models=['P','T1','T2','T4'],languages=['en','fi'],N=4096,tests=24,tails=1,factor=24,family='All3 statistics x4 source models x2 languages, one free null. Upper inclusive plus-one tail. Rejection requires corrected p<.01 in every source/language cell for the primary.',resolution=24/4097,pilot='10 heldout L1249 q=1/2/language: at least8 reject every C0nd source model in each language. Pilot gates only A.'),B=dict(laws=['L1249','W4','W8'],models=MODELS,languages=['en','fi'],N=16384,tests_per_law=42,tails=2,factor_per_law=84,family='For EACH conditional key law:3 statistics x7 source values x2 languages x2 tails. Separate99% confidence sets per law; no simultaneous99% claim across laws. q retained for a statistic when either language is not rejected; this union avoids excluding an unspecified EN-or-FI source unless both reject.',resolution=84/16385,pvalue='Two-sided raw=min(1,2*min(inclusive plus-one lower,upper)); corrected=min(1,84*min(lower,upper)). Factor84 already includes two tails.',pilot='10 heldout L1249 q=1/4 and10 q=3/4/language:8/10 in EACH arm/language must reject the opposite reference q after the same correction. Pilot gates only B.'),pilot_reference='Independent phase1 references, phase2 heldout standins. Main uses fresh phase3 references; pilot not reused.',seeds='source=1274000000000+phase*10^10+I(FI)*10^9+model_index*10^8+index; key=source+(law_index+1)*10^12. phase pilot1/standin2/main3; laws C0nd,L1249,W4,W8; models P,T1..T6. Per-packet book alternates. No native multithreading.',tie_rule='Every aligned shorter-end post-divergence Eye equality, all36 pairs. Estimate P(same hidden letter | equal glyph, pair,position) from main L1249 plants separately at each accepted primary q and language. Give range, pooled numerator/denominator and Monte Carlo interval; pool equally across accepted q x language cells as a labelled descriptive mixture, not a posterior over q. If B unpowered use no bracketed estimates; retain full-grid sensitivity only if generated independently by authorized main. Same glyph itself adds no conditioning because shared random reset labels are symmetric.',decay='Descriptive only: per law/language q with smallest abs(reference mean primary−12), all-grid then compatible-grid if nonempty. Plot/tabulate main mean counts at every distance; no inferential curve test.',stateless='Descriptive text-only calibration: same-position injective substitution makes ciphertext equality iff letters match. q=0..1 step.025,4096 source packets/point/language, same projected tree. Interpolate q at mean H16=12; no p-values or key fit.',no_eye_key_fit=True,no_eye_decoder=True,control_rule='Every native batch first plant is independently physically re-encrypted and checked for exact opening tree, key law and all no-double constraints. All scalar count/p-value summaries replayed independently.',bulk='Only generated/pq1274. Every native child timed and reaped. Record UTC/time/free disk before every batch; launch nothing below6GiB.')
 assert p['A']['resolution']<.01 and p['B']['resolution']<.01
 p['code_pins']=[pin(ROOT/f'scripts/{name}') for name in ('pq1274_common.py','pq1274_native.cpp','pq1274_run.py','pq1274_sources.py','pq1274_freeze.py')]
 dump('PROTOCOL',p);clock('stage1_frozen',A_floor=p['A']['resolution'],B_floor=p['B']['resolution'])
if __name__=='__main__':run()
