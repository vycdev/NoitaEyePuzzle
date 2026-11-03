from m69_986_common import *
def main():
 clock('stage1_before')
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m69_986_rng.cpp','-o',str(G/'rng.dylib')],check=True)
 lib=C.CDLL(str(G/'rng.dylib'));lib.rng986.argtypes=[C.c_int,C.c_uint32,C.c_int,C.c_void_p];lib.shuffle986.argtypes=[C.c_int,C.c_uint32,C.c_int,C.c_void_p]
 def vector(k,s,n):
  out=(C.c_uint32*n)();lib.rng986(k,s,n,out);return list(out)
 rows=[]
 for k,s,want in [(0,1,1043618065),(1,1,399268537),(2,5489,4123659995)]:
  got=vector(k,s,10000)[-1];assert got==want;rows.append(dict(generator=k,vector='C++ standard 10000th output',expected=want,actual=got,source='https://eel.is/c++draft/rand.predef'))
 want=[1553932502,-2090749135,-287790814,-355989640,-716867186];got=vector(4,12345,5);got=[x if x<2**31 else x-2**32 for x in got];assert got==want
 rows.append(dict(generator=4,seed=12345,expected=want,actual=got,source='https://blogs.oracle.com/javamagazine/java-pseudo-random-number-generator-enhancements/'))
 want=[41,18467,6334,26500,19169];got=vector(5,1,5);assert got==want;rows.append(dict(generator=5,seed=1,expected=want,actual=got,source='https://learn.microsoft.com/en-us/cpp/standard-library/algorithm-functions?view=msvc-170'))
 for s in [0,1,986000001,2**32-1]:
  r=random.Random(s);want=[r.getrandbits(32)for _ in range(1000)];got=vector(3,s,1000);assert got==want
  v=list(range(83));random.Random(s).shuffle(v);out=(C.c_int*83)();lib.shuffle986(3,s,83,out);assert v==list(out)
  rows.append(dict(generator=3,seed=s,outputs=1000,all_match_local_python=True,shuffle83_matches=True,sha256=digest(got)))
 write(R/'GENERATOR_VECTORS.json',dict(label='PASS',rows=rows,python=sys.version,source='https://github.com/python/cpython/blob/v3.12.0/Modules/_randommodule.c',code_sha256=sha(ROOT/'scripts/m69_986_rng.cpp')))
 names=['minstd_rand0','minstd_rand','mt19937','Python3.12.Random','java.util.Random','MSVC rand'];personas=['C++ standard-library maintainer','Python numerical-workshop tutor','JVM simulation engineer','embedded firmware test engineer']
 paths=['notes/MARATHON28_GAME_DEV_CIPHERS_20261030.md','notes/MARATHON59_DECODE_20261102.md','notes/MARATHON60_20261102.md','notes/MARATHON61_20261102.md','notes/MARATHON62_20261102.md','notes/MARATHON63_20261103.md','notes/MARATHON64_20261103.md','notes/H3A27_MARATHON65_20261103.md','notes/MARATHON66_20261103.md','notes/MARATHON67_20261103.md']
 # Git-index discovery only, excluding prohibited task namespaces; no file contents.
 indexed=subprocess.check_output(['git','ls-files','notes/*MARATHON68*'],text=True).splitlines();paths+=indexed
 alltext='\n'.join((ROOT/p).read_text()for p in paths)
 for role in personas:assert role.lower()not in alltext.lower()
 texts={p:(ROOT/p).read_text().splitlines()for p in ['notes/IDEAS.md','data/research-map.json']};audit={}
 for p,lines in texts.items():
  audit[p]=dict(sha256=sha(ROOT/p),matches=[dict(line=i+1,quote=s[:1800])for i,s in enumerate(lines)if any(t in s for t in ['IM28-LCG82','IM28-GRAY','IM27-COW','game-style RNG shuffled83','932-H2','932-B2','932-T1','932-H3','932-B3','932-L1'])])
 nearest=[s for s in texts['notes/IDEAS.md']if '|IM28-LCG82|'in s][0]
 proposals=[]
 for j in range(12):
  k=j%6;lead=j<6;lo=1 if k<2 else 0;hi=2147483647 if k<2 else 2147483648 if k==5 else 4294967296
  rule=['B2','H3','T1','H2','B3','L1'][k]
  q=dict(id=f'M69-{j+1:02d}',generator=names[k],generator_id=k,persona=personas[j//3],alphabet='A27',letter_order=ABC,seed_begin=lo,seed_end=hi,seed_count=hi-lo,seed_bits=math.log2(hi-lo),naming='Identity labels 0..82 after seeded deck shuffle; one convention, multiplier 1. No unpaid affine or glyph menu.',naming_menu_size=1,shuffle='Descending Fisher-Yates i=n-1..1, swap i with below(i+1). '+('CPython getrandbits rejection as local 3.12 shuffle.'if k==3 else 'Java nextInt bound (31-bit rejection / power-of-two multiply).'if k==4 else 'next()%bound, modulo bias retained.'),mechanism='LEAD'if lead else rule,novelty='NEW'if lead else'EXTENSION',nearest_row_quoted=nearest if lead else next(s for s in texts['notes/IDEAS.md']if '932-'+rule+'|'in s),novelty_scope='Exact seeded expansion plus exhaustive crib-free legality decoder absent from focused ledger/map; familiar primitive credited. Not a worldwide invention claim.',seeding='One unsigned integer; generator-specific initialization as vectors. MSVC representative lower31bits: adding2^31 leaves every15bit output identical. minstd seeds1..2147483646. Java unsigned32 seed passed as nonnegative long; Python integer32. No platform default RNG assumed.',string_seeds='FNV-1a/djb2/CRC32 words reduce to integer seeds for32bit initialization and are included in full32bit domains; minstd/MSVC effective reduction covered. Java48bit long/string hashes outside unsigned32 are NOT included; Python native string/SHA512 seeding is NOT included.',acceptance='Exactly all1027symbols decode legally with a single seed and9resets; no crib, language score, dictionary, book/source identity, passage constraints or plaintext repair. Extra survivor => LOOSE; no fitted acceptance threshold.',mapping_measure='Before data: all36exact opening forks, all18shifted34symbol equality-kernel copies, and zero adjacent doubles on each of4hard plants. Any double/inversion fail=>MECH_INCOMPATIBLE; any mapping fail=>MAP_POOR.',expansion=('Shuffle deck0..82; draw27uint32 child seeds from same parent stream. Each letter a reinitializes same generator at childseed[a] and independently Fisher-Yates shuffles BANK and its complement. With T mapping each original member to corresponding shuffled member, emit D[R[a]], then Dnew[i]=D[T[(i+1)%83]]. R[a]=floor83a/27. Reset D per body.'if lead else 'Shuffle deck0..82; draw6 keyword values using below(27) from continuing same stream. Existing949 '+rule+' supports14read/13nonread and swaps, delayed3 additive reader, rotate then swaps as SPEC949. R[a]=floor83a/27, initialdeck random; sixword values drawn before any message, all remaining parameters fixed. Reset every body.'))
  proposals.append(q)
 write(R/'NOVELTY_AUDIT.json',dict(roles=personas,prior_persona_notes={p:sha(ROOT/p)for p in paths},audit=audit,personas_are_one_executors_reasoning_roles=True))
 write(R/'PROPOSALS986.json',dict(before_any_plant=True,proposals=proposals,generator_vectors_sha256=sha(R/'GENERATOR_VECTORS.json'),rng_code_sha256=sha(ROOT/'scripts/m69_986_rng.cpp'),framing='933 original c1 onward,9reset bodies; c0 metadata dropped; full1027chars',pilot_rule='Each proposal two sealed plants with random seed offset in2^24circular window of its full domain, plus one structural null over first window. Every other full seed surviving is LOOSE. No answer supplied to sweep.',budgets=dict(workers=1,stage2_minutes=40,gate_window_max_seconds=900,full_domain_once=True)))
 clock('stage1_proposals_ready',proposals=12,new=6,verified_generators=6)
if __name__=='__main__':stage('stage1',main)
