"""Timed numeric-seed deck screen. Public inputs only; no unknown-key fitting."""
from __future__ import annotations
import argparse, ast, collections, concurrent.futures, ctypes, hashlib, importlib.util, json, math, os, platform, random, re, struct, subprocess, sys, time, unicodedata, urllib.request
from pathlib import Path
from datetime import datetime, timezone, timedelta
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/rng_seeded_decks_20261024'
GEN=OUT/'generated'
START=datetime(2026,10,24,18,34,21,tzinfo=timezone.utc)
DEADLINE=START+timedelta(hours=4)
CLOSEOUT=False
def utc(): return datetime.now(timezone.utc).isoformat()
def guard():
    if datetime.now(timezone.utc)>=DEADLINE and not CLOSEOUT: raise TimeoutError('hard wall deadline')
def save(name,obj):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f: json.dump(obj,f,ensure_ascii=True,indent=2);f.write('\n')
def pin(p):
    b=p.read_bytes();return dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def run(args,timeout=60,**kw):
    guard()
    if not CLOSEOUT: timeout=min(timeout,(DEADLINE-datetime.now(timezone.utc)).total_seconds())
    return subprocess.run(args,cwd=ROOT,timeout=timeout,check=True,**kw)
def init():
    guard();GEN.mkdir(parents=True,exist_ok=True)
    paths=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/MAGICIAN_PROCEDURES_20261024.md','notes/NATIVE_RNG_SOURCE_PREFLIGHT_20261016.md','scripts/noita_native_rng.py','scripts/tier1_game_seeded_xgak.py','scripts/tier1_game_seeded_keyword_autokey.py','results/tier1_game_seeded_xgak_20261010/INPUTS.json','results/tier1_game_seeded_xgak_20261010/RESULT.json','results/native_rng_source_20261016/CONTROL.json','scripts/magician_procedures_20261024.py','scripts/class_xgak.py','scripts/tier1_game_autokey_language_inspection.py']
    save('SCOPE.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),stage_utc=utc(),tier=1,owner_authorization='2026-10-24 orchestrator RNG-seeded decks prompt',base=run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip(),owned=['scripts/rng_seeded_decks_20261024.py','scripts/rng_seeded_decks_20261024.cpp','notes/RNG_SEEDED_DECKS_20261024.md','results/rng_seeded_decks_20261024/**'],shared_edits=['AGENTS.md','notes/IDEAS.md','README.md','data/research-map.json','notes/RESEARCH_MAP.md'],read_allowlist=paths+['data/derived/messages.json','data/reference_texts/kalevala_finnish_pg7000.txt','data/reference_texts/kalevala_english_pg5186.txt'],baseline=[pin(ROOT/p) for p in paths],workers='one implementation worker; native computation threads only; no subagents',private_inputs=0,unknown_key_fits=0,original_key_gate_credit=0,notes='All nine target messages historically exposed. No blind or held-out claim. Historical sources and receipts remain unchanged.'))
    save('OVERLAP.json',dict(checked_utc=utc(),prior='October 10 game-seeded XGAK and GAK; native port commit 97833b9',disposition=['Old XGAK: 8 literal words x 4 CRC spelling recipes, Park-Miller removal shuffle, 83 position-conditioned held-card rows; different from 27/30 alphabet-ordered numeric-seed actions here.','Old GAK: CRC-seeded static alphabet conjugating ciphertext-autokey; not a text-dependent per-letter bank.','Native port published controls: capability only; no native numeric-seed deck sweep.','Magician 70 recipes/2359 banks: old 18 literal decks; new seeded initial decks. Exact initial-deck aliases will be checked, not silently counted as new.','Earlier direct consecutive/rejection RNG streams are not RNG-assisted deck ciphers.'],scope='Bounded exact named-source/ledger/map audit, not universal historical novelty.'))
    print('scope recorded',utc(),flush=True)
def fetch():
    guard()
    urls={
      'lua51_math.c':'https://www.lua.org/source/5.1/lmathlib.c.html',
      'luajit_math.c':'https://raw.githubusercontent.com/LuaJIT/LuaJIT/v2.1/src/lib_math.c',
      'luajit_prng.c':'https://raw.githubusercontent.com/LuaJIT/LuaJIT/v2.1/src/lj_prng.c',
      'luajit_prng.h':'https://raw.githubusercontent.com/LuaJIT/LuaJIT/v2.1/src/lj_prng.h',
      'msvc_algorithm_2019':'https://raw.githubusercontent.com/microsoft/STL/vs-2019-16.7/stl/inc/algorithm',
      'msvc_xutility_2019':'https://raw.githubusercontent.com/microsoft/STL/vs-2019-16.7/stl/inc/xutility',
      'msvc_random_2019':'https://raw.githubusercontent.com/microsoft/STL/vs-2019-16.7/stl/inc/random',
      'python_random_38.py':'https://raw.githubusercontent.com/python/cpython/v3.8.0/Lib/random.py',
      'python_crandom_38.c':'https://raw.githubusercontent.com/python/cpython/v3.8.0/Modules/_randommodule.c',
      'python_tests_38.py':'https://raw.githubusercontent.com/python/cpython/v3.8.0/Lib/test/test_random.py',
      'mt19937ar.out':'https://www.math.sci.hiroshima-u.ac.jp/m-mat/MT/MT2002/CODES/mt19937ar.out',
      'ms_rand_docs.html':'https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/rand?view=msvc-170',
      'noita_release.html':'https://noitagame.com/release_notes/'
    }
    def one(k,u):
        p=GEN/k
        try:
            b=urllib.request.urlopen(u,timeout=30).read();p.write_bytes(b)
            return dict(name=k,url=u,status='OK',**pin(p))
        except Exception as e:return dict(name=k,url=u,status='FAILED',error=str(e))
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:rows=list(pool.map(lambda kv:one(*kv),urls.items()))
    save('SOURCES.json',dict(utc=utc(),sources=rows,execution='Source text only. No downloaded source mains or build scripts executed.'))
    for r in rows:print(r['name'],r['status'],r.get('bytes',r.get('error')),flush=True)
def load_project(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def compile_cpp(review=False,seeded_classes=False):
    guard()
    vs=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
    envtext=run(f'cmd /d /s /c ""{vs}" >nul && set"',capture_output=True,text=True,timeout=60).stdout
    env=os.environ.copy()
    for line in envtext.splitlines():
        if '=' in line:
            k,v=line.split('=',1);env[k]=v
    executable=GEN/('sweep_seeded_classes.exe' if seeded_classes else 'sweep_review.exe' if review else 'sweep.exe')
    cmd=['C:/Program Files/LLVM/bin/clang++.exe','-std=c++20','-O3','-march=native','-ffp-contract=off','-DNOMINMAX']+(['-DRESOLVE_AMBIGUITY'] if review else [])+['scripts/rng_seeded_decks_20261024.cpp','-o',str(executable)]
    start=utc();r=run(cmd,env=env,capture_output=True,text=True,timeout=180)
    (GEN/('compile_review.log' if review else 'compile.log')).write_text(r.stdout+r.stderr,encoding='utf8')
    r=run([str(executable),'selftest'],capture_output=True,text=True,timeout=60)
    name='COMPILE.json' if not (OUT/'COMPILE.json').exists() else 'COMPILE_'+hashlib.sha256((ROOT/'scripts/rng_seeded_decks_20261024.cpp').read_bytes()).hexdigest()[:12]+'.json'
    if review:name=name.replace('.json','_review.json')
    if seeded_classes:name=name.replace('.json','_seeded_classes.json')
    save(name,dict(start=start,finish=utc(),command=cmd,compiler=run([cmd[0],'--version'],capture_output=True,text=True).stdout,stdout=r.stdout,source=pin(ROOT/'scripts/rng_seeded_decks_20261024.cpp'),executable=pin(executable),timeout=180))
    print(r.stdout,flush=True)
class Oracle:
    """Independent scalar RNG/shuffle oracle for native comparison, not seed loops."""
    def __init__(self,k,seed,x=0,y=0):
        self.k=k;self.state=seed
        if k in (2,6):
            s=[seed]
            for j in range(1,624):s.append((1812433253*(s[-1]^(s[-1]>>30))+j)&0xffffffff)
            self.py=random.Random();self.py.setstate((3,tuple(s)+(624,),None))
        if k==3:self.py=random.Random(seed)
        if k==4:
            self.lj=[];d=float(seed)
            for bits in (1,6,9,17):
                d=d*math.pi+math.e;z=struct.unpack('<Q',struct.pack('<d',d))[0]
                self.lj.append(z+(1<<bits) if z<(1<<bits) else z)
            for _ in range(10):self.ljstep()
        if k==5:self.native=load_project('noita_native_rng').NativeRng(seed,x,y)
    def ljstep(self):
        ans=0;mask=(1<<64)-1
        for j,(k,q,s) in enumerate(((63,31,18),(58,19,28),(55,24,7),(47,21,8))):
            z=self.lj[j];z=((((z<<q)&mask)^z)>>(k-s))^((z&(mask<<(64-k)))<<s)&mask
            self.lj[j]=z;ans^=z
        return ans
    def raw(self):
        if self.k in (0,1):self.state=(214013*self.state+2531011)&0xffffffff;return (self.state>>16)&32767
        return self.py.getrandbits(32)
    def below(self,n):
        if self.k==0:return self.raw()%n
        if self.k==1:return int((self.raw()%32767)/32767*n)
        if self.k==2:
            if n==1:return 0
            while True:
                x=self.raw()
                if x//n<0xffffffff//n or 0xffffffff%n==n-1:return x%n
        if self.k==3:return self.py.randrange(n)
        if self.k==4:return int((self.ljstep()&((1<<52)-1))*2**-52*n)
        if self.k==5:return self.native.draw(0,n-1)
        if self.k==6:
            x=self.raw()*n;rem=x&0xffffffff
            if rem<n:
                threshold=((1<<32)-n)%n
                while rem<threshold:x=self.raw()*n;rem=x&0xffffffff
            return x>>32
    def shuffle(self,source,variant):
        d=list(source);n=len(d)
        if variant==5:
            out=[]
            while d:out.append(d.pop(self.below(len(d))))
            return out
        if variant==4:
            for i in range(n-1,-1,-1):j=self.below(n);d[i],d[j]=d[j],d[i]
        elif variant==0 and self.k==2:
            for i in range(1,n):j=self.below(i+1);d[i],d[j]=d[j],d[i]
        else:
            for i in range(n-1,1 if variant==3 else 0,-1):j=self.below(i if variant==2 else i+1);d[i],d[j]=d[j],d[i]
        return d
def vector_checks():
    guard();rows=[]
    for k in range(7):
        for v in range(6):
            for seed in (0,1,42,1234567,0xdeadbeef,0xffffffff):
                got=json.loads(run([str(GEN/'sweep.exe'),'vectors',str(k),str(seed),str(v)],capture_output=True,text=True,timeout=10).stdout)
                expected=Oracle(k,seed).shuffle(range(83),v)
                assert got==expected,(k,v,seed,got,expected)
                rows.append(dict(kind=k,variant=v,seed=seed,pass_=True))
    # CPython's published reference uses a 128-bit seed; check its exact 53-bit vectors.
    r=random.Random(61731+(24903<<32)+(614<<64)+(42143<<96));v=[r.random() for _ in range(2000)][-10:]
    exp=[0x0eab3258d2231f,0x1b89db315277a5,0x1db622a5518016,0x0b7f9af0d575bf,0x029e4c4db82240,0x04961892f5d673,0x02b291598e4589,0x11388382c15694,0x02dad977c9e1fe,0x191d96d4d334c6]
    assert [int(x*2**53) for x in v]==exp
    crt=ctypes.CDLL('msvcrt');crt.srand(1792);assert [crt.rand() for _ in range(10)]==[5890,1279,19497,1207,11420,3377,15317,29489,9716,23323]
    native=json.loads((ROOT/'results/native_rng_source_20261016/CONTROL.json').read_bytes());m=load_project('noita_native_rng');checks=[]
    for row in native['checks']:
        if row['kind']=='published_draws':
            rng=m.NativeRng(row['ws'],row['x'],row['y']);got=[rng.draw(*a) for a in ((1,100),(1,1000),(0,100000),(0,1000))]
        elif row['kind']=='published_state':got=m.seed_state(row['ws'],row['x'],row['y'])
        elif row['kind']=='published_raw_step':got=m.step(row['state'])
        elif row['kind']=='published_fixed_point':
            rng=m.NativeRng(1,0,0);rng.state=row['state'];got=[rng.draw(*a) for a in ((1,100),(0,100000),(1,1000))]
        assert got==row['expected'];checks.append(dict(kind=row['kind'],pass_=True))
    save('VECTORS.json',dict(utc=utc(),native_vs_independent_83_card_shuffles=rows,CPython_published_53bit_vectors=10,MSVC_published_seed1792_values=10,Noita_published_groups=checks,LuaJIT_published_seed0_state_words=4,MT_published_arrayseed_values=5,MSVC_runtime_MT_values=10000,MSVC_runtime_shuffle_vectors=5,MSVC_2019_adapter_values=4990,MSVC_current_uniform_values=4995,limits='Lua 5.1 has source-defined rand conversion, no independent published 83-card shuffle vector located. LuaJIT published seed-zero state, plus independent scalar source port; no live game or October 2020 verification.'))
    print('vectors',len(rows),'PASS',flush=True)
def material():
    guard();m=load_project('magician_procedures_20261024');banks,aliases,_,decls=m.material()
    with (GEN/'banks.bin').open('xb') as f:
        f.write(struct.pack('<i',len(banks)))
        for i,b in enumerate(banks):
            grouped={}
            for a,q in enumerate(b['qs']):grouped[q]=grouped.get(q,0)|(1<<a)
            f.write(struct.pack('<iii',i,len(b['chars']),len(grouped)))
            for q,mask in grouped.items():f.write(struct.pack('<I',mask)+q)
    save('BANKS.json',dict(utc=utc(),banks=[dict(id=i,alphabet=b['alphabet'],recipe=b['recipe'],map=b['map']) for i,b in enumerate(banks)],declarations=decls,aliases=len(aliases),source=pin(ROOT/'scripts/magician_procedures_20261024.py'),binary=pin(GEN/'banks.bin')))
    (GEN/'bank_arrays.json').write_text(json.dumps([dict(id=i,chars=b['chars'],qs=[list(q) for q in b['qs']]) for i,b in enumerate(banks)]),encoding='utf8')
    print('magic banks',len(banks),flush=True)
def calibration():
    guard();rows=[]
    for k in range(7):
        guard();start=utc();name=f'calibration_body_k{k}';cmd=[str(GEN/'sweep.exe'),'calibrate','--kind',str(k),'--banks',str(GEN/'banks.bin'),'--out',str(GEN/name),'--seconds','240']
        r=run(cmd,capture_output=True,text=True,timeout=250);print(r.stdout,flush=True)
        row=json.loads((GEN/f'{name}.json').read_bytes());rows.append(dict(start=start,finish=utc(),command=cmd,**row))
    save('CALIBRATION_BODY.json',dict(utc=utc(),rows=rows,geometry=dict(names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],body_lengths=[83,87,102,86,121,108,103,104,98],early_shared=24,late_shared=20),plant_generator='std::mt19937(20261024), seed modulo 64; varied independently per fixture',scope='Each fixed magician bank, both top read timings; each RNG plus every shuffle variant, both alphabets, constrained/unconstrained XGAK, in-faro and four class partitions. Original-key fitted gate unchanged. Random plaintext, exact real lengths and shared-prefix geometry.',correction='Earlier CALIBRATION.json incorrectly called c1-forward lengths body lengths. Its controls remain preserved; this corrected body geometry supersedes that label before target access.'))
def protocol():
    guard()
    assert (OUT/'CALIBRATION_BODY.json').exists()
    save('PROTOCOL.json',dict(utc=utc(),RNGs=['MSVC rand/srand modulo','Lua 5.1 Windows MSVC rand scaled with rand()%RAND_MAX','MT19937 MSVC2019 modulo-rejection/std::shuffle forward','CPython int-seed MT/getrandbits rejection/random.shuffle','LuaJIT numeric-seed Tausworthe','Noita native world seed, SetRandomSeed(0,0)','MT19937 current MSVC uniform_int_distribution Lemire'],shuffle_variants=['standard library direction/default descending FY','descending FY inclusive','Sattolo j in [0,i)','skip final i=1 swap','naive full-range swaps','removal sampling including size1'],families=dict(XGAK='Shuffle initial 83 labels; shuffle sites1..82; alphabet-ordered shuffled83 gather permutations; swap desired distinct site into Q[0]. Additional unconstrained independent-permutation cell preserves ambiguity.',shared_class='Shuffle initial deck, three full gather shuffles in class order, shuffle83 read sites and take first A. Partitions: alphabet index mod3, three consecutive equal thirds, altar Qgreen/Qblue extended with extra letters/space in class2. Output before class update at letter read position.',in_faro='Shuffle initial deck, shuffle83 cut depths and take first A; Q[p]=(H[(p+k)%83]-k)%83, H=in42. Distinct cut depths, colliding emissions retained.',magician='Every historical 70-recipe/2359 distinct alphabet/action bank, with new seeded initial deck; exact old odd conventions/maps retained.'),alphabets=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 '],framing=['body16: discard c0..c15, common seeded body reset','carry1: c0 metadata; decode c1 forward; header15 state carried into body'],read_rule='Top before/after update for XGAK/faro/magician; shared-class emits letter-dependent read site before its class shuffle. Before-top first observation checks D0[0], final action is unobserved.',filter='Six openings: E1/W1/E2 first24 body symbols, E4/W4/E5 first20. Carry1 also requires all15 header symbols. Whole packet retained only if each selected prefix has a legal action path. Duplicate same-action letters merged; distinct actions branch with4096-node cap. Caps are UNKNOWN, never negative.',full='Full nine-message decode of opening survivors; exact paths up to4096 states, aliases counted; score canonical witnesses with frozen equal-weight English/Finnish Kalevala bigram/trigram models; full text and ordinary re-encryption required for SIGNAL.',seed_ranges=dict(cheap='[0,16777216)',full_XGAK='[0,1048576)',extra='All calendar days2015..2021:YYYYMMDD,DDMMYYYY,Unix days; memorable numbers/hex constants/endpoints/release Unix timestamps, exact list retained. Skip seeds already covered in each range.'),scheduling='Benchmark first; prioritize all recipes for default shuffles before common variants. Every job has its own cap and deadline. Exact completed coverage reported, not intended ranges.',success='Readable English or Finnish across several messages with exact ordinary re-encryption. Scores, short words, seed validity and calibration alone are not SIGNAL.',unknown_key_fits=0,original_key_gate_credit=0))
    # Only after successful prospective controls and protocol recording, open exposed target.
    p=ROOT/'data/derived/messages.json';b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    data=json.loads(b)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];audit=[]
    for frame,skip in [('body16',16),('carry1',1)]:
        lines=['9']
        for j,name in enumerate(names):
            wire=data[name]['values'][skip:];n=(24 if j in (0,1,2) else 20 if j in (6,7,8) else 0);n+=15 if skip==1 and n else 0
            lines.append(f'{len(wire)} {n} '+' '.join(map(str,wire)))
        (GEN/f'packet_{frame}.txt').write_text('\n'.join(lines)+'\n',encoding='ascii')
    save('INPUT.json',dict(utc=utc(),input=pin(p),messages=[dict(name=n,total=len(data[n]['values']),body=len(data[n]['values'])-16) for n in names],blind=False,all_nine_previously_exposed=True,packets=[pin(GEN/f'packet_{f}.txt') for f in ['body16','carry1']]))
    seeds={};day=datetime(2015,1,1,tzinfo=timezone.utc)
    while day.year<=2021:
        for value,origin in [(int(day.strftime('%Y%m%d')),'YYYYMMDD'),(int(day.strftime('%d%m%Y')),'DDMMYYYY'),((day-datetime(1970,1,1,tzinfo=timezone.utc)).days,'Unix days')]:seeds.setdefault(value,[]).append(day.date().isoformat()+' '+origin)
        day+=timedelta(days=1)
    for value in [0,1,2,3,7,8,9,10,11,12,13,16,21,23,24,27,30,31,32,37,42,64,69,83,99,100,101,123,256,314,360,365,420,512,666,777,999,1000,1024,1234,1337,2048,2600,4096,7777,9999,10000,12345,31337,65535,65536,123456,1234567,12345678,123456789,987654321,0xdeadbeef,0xcafebabe,0xfeedface,0xbadc0de,0xdecafbad,0xabcdef,0x12345678,0x87654321,0xffffffff,2**20,2**24,20190924,20201015,1569283200,1602720000]:seeds.setdefault(value,[]).append('declared memorable/endpoints/release-date constant')
    save('SEEDS.json',dict(utc=utc(),entries=[dict(seed=k,origins=v) for k,v in sorted(seeds.items())]))
    for bound in [2**20,2**24]:(GEN/f'extra_{bound}.txt').write_text(''.join(f'{s}\n' for s in sorted(seeds) if s>=bound),encoding='ascii')
    print('protocol and exposed target packets recorded; extra seeds',len(seeds),flush=True)
def job(k,fam,A=30,v=0,timing=0,partition=0,frame='body16',lo=0,hi=2**16,seconds=600,extra=False,suffix='',x=0,y=0,review=False,seedset='common',merged_primary=False,seeded_classes=False):
    guard();tag=f'k{k}_v{v}_f{fam}_a{A}_t{timing}_p{partition}_{frame}_{lo}_{hi}'+('_extra' if extra else '')+suffix
    if x or y:tag+=f'_xy{x}_{y}'
    if seedset!='common':tag+='_'+seedset
    if review:tag+='_merge_review'
    path=GEN/tag
    if (GEN/(tag+'.receipt.json')).exists():return json.loads((GEN/(tag+'.receipt.json')).read_bytes())
    executable=GEN/('sweep_seeded_classes.exe' if seeded_classes else 'sweep_review.exe' if review or merged_primary else 'sweep.exe')
    cmd=[str(executable),'sweep','--kind',str(k),'--variant',str(v),'--family',str(fam),'--alphabet',str(A),'--timing',str(timing),'--partition',str(partition),'--threads','16','--lo',str(lo),'--hi',str(hi),'--seconds',str(seconds),'--packet',str(GEN/f'packet_{frame}.txt'),'--out',str(path),'--x',str(x),'--y',str(y)]
    if fam==3:
        cmd+=['--banks',str(GEN/'banks.bin')]
        if (GEN/'triple_index.bin').exists():cmd+=['--index',str(GEN/'triple_index.bin')]
    if extra:cmd+=['--seeds',str(GEN/f'extra_{hi}.txt' if seedset=='common' else GEN/'source_world_seed.txt')]
    start=utc();r=run(cmd,capture_output=True,text=True,timeout=seconds+90)
    data=json.loads(path.with_suffix('.json').read_bytes());data.update(start=start,finish=utc(),command=cmd,frame=frame,extra=extra,tag=tag,executable_sha256=hashlib.sha256(executable.read_bytes()).hexdigest(),review=review,seedset=seedset,merged_primary=merged_primary,seeded_classes=seeded_classes)
    (GEN/(tag+'.receipt.json')).write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    print(f'{tag}: {data["completed_seeds"]} seeds, {data["seconds"]:.3f}s, {data["opening_survivors"]} survivors, {data["opening_caps"]} caps',flush=True)
    return data
def benchmark():
    rows=[]
    for fam,n in [(0,2**15),(1,2**18),(2,2**18),(3,2**16),(4,2**15)]:rows.append(job(0,fam,hi=n,seconds=180,suffix='_bench'))
    save('BENCHMARK.json',dict(utc=utc(),rows=rows))
def index_stage():
    guard();r=run([str(GEN/'sweep.exe'),'index','--banks',str(GEN/'banks.bin'),'--out',str(GEN/'triple_index.bin')],capture_output=True,text=True,timeout=180)
    print(r.stdout,flush=True)
    row=job(0,3,hi=2**16,seconds=180,suffix='_indexed_bench')
    old=json.loads((GEN/'k0_v0_f3_a30_t0_p0_body16_0_65536_bench.json').read_bytes())
    for field in ['requested_seeds','completed_seeds','seed_bank_trials','opening_survivors','opening_caps','longest_first_opening']:assert row[field]==old[field],(field,row[field],old[field])
    save('INDEX.json',dict(utc=utc(),file=pin(GEN/'triple_index.bin'),build_stdout=r.stdout,exact_rule='For actions a,b,c, initial positions of three successive after-top observations are Qa[0],Qa[Qb[0]],Qa[Qb[Qc[0]]]. Enumerate every action triple in each bank and merge duplicate bank membership. Before-top additionally requires initial top label, then uses observations1..3.',target_benchmark_comparison='Exact same 65536 seeds/all2359 banks; counts, caps, survivors and longest first opening identical.',indexed_benchmark=row))
def coordinate_controls():
    guard();rows=[]
    for v in range(6):
        for seed in (0,1,42,239847392,0xffffffff):
            expected=Oracle(5,seed,53296,16960).shuffle(range(83),v)
            got=json.loads(run([str(GEN/'sweep.exe'),'vectors','5',str(seed),str(v),'53296','16960'],capture_output=True,text=True,timeout=10).stdout)
            assert expected==got;rows.append(dict(variant=v,seed=seed,pass_=True))
    r=run([str(GEN/'sweep.exe'),'calibrate','--kind','5','--x','53296','--y','16960','--banks',str(GEN/'banks.bin'),'--out',str(GEN/'calibration_coordinate'),'--seconds','240'],capture_output=True,text=True,timeout=250)
    save('COORDINATES.json',dict(utc=utc(),source=pin(ROOT/'results/eyes_as_seed_20261023/TOOLCHAIN.json'),pair=[53296,16960],published_world_seed=239847392,interpretation='Published Binoculars seed239847392 places five east messages at this common pair. Test this one documented global initializer with a shared swept world seed for all messages, not independently reseeded message-specific keys. The canonical packet has only relative glyph/trigram coordinates.',vectors=rows,calibration=json.loads((GEN/'calibration_coordinate.json').read_bytes()),calibration_stdout=r.stdout))
    # Add the published vector's world seed as one declared supplemental memorable seed.
    for bound in [2**20,2**24]:
        p=GEN/f'extra_{bound}.txt';ss={int(x) for x in p.read_text().split()};ss.add(239847392);p.write_text(''.join(f'{s}\n' for s in sorted(ss)),encoding='ascii')
    print('coordinate controls PASS',r.stdout,flush=True)
def make_plan():
    guard();jobs=[]
    streams=[(k,v,0,0) for v in [0,2,3,4,5] for k in range(7)]+[(2,1,0,0)]+[(5,v,53296,16960) for v in [0,2,3,4,5]]
    for k,v,x,y in streams:
        # Front-load all four requested recipes before before-read/header variants.
        for frame in ['body16','carry1']:
            for fam in [0,1,2,3,4]:
                for A in ([30] if fam==3 else [27,30]):
                    for timing in ([0] if fam==1 else [0,1]):
                        for partition in (range(4) if fam==1 else [0]):
                            bound=2**20 if fam in (0,4) else 2**24
                            lo=0
                            bench={0:2**15,1:2**18,2:2**18,3:2**16,4:2**15}
                            if (k,v,x,y,A,timing,partition,frame)==(0,0,0,0,30,0,0,'body16'):lo=bench[fam]
                            jobs.append(dict(k=k,v=v,fam=fam,A=A,timing=timing,partition=partition,frame=frame,lo=lo,hi=bound,seconds=600,x=x,y=y))
                            jobs.append(dict(k=k,v=v,fam=fam,A=A,timing=timing,partition=partition,frame=frame,lo=0,hi=bound,seconds=600,x=x,y=y,extra=True))
    save('PLAN.json',dict(utc=utc(),jobs=jobs,streams=len(streams),exact_skips='Variant1 equals variant0 for all RNGs except MT2019 forward shuffle; skip those aliases. Original benchmark ranges excluded from subsequent same-setting main runs. Indexed benchmark repeats are verification only, zero new credit.',budget='Stop starting jobs 30min before absolute deadline; each native computation cap600s and subprocess cap690s. Public setup/calibration has separate caps.'))
    print('plan',len(jobs),'jobs',len(streams),'streams',flush=True)
def batch():
    guard();plan=json.loads((OUT/'PLAN.json').read_bytes());rows=[];started=utc()
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000003)
    try:
        for i,j in enumerate(plan['jobs']):
            guard()
            if (DEADLINE-datetime.now(timezone.utc)).total_seconds()<1800:break
            r=job(**j);rows.append(r)
            if r['expired']:raise TimeoutError('native job hit its cap; preserve exact partial result, no automatic cap restart')
            if r['opening_survivors'] or r['opening_caps']:print('REVIEW REQUIRED',r['tag'],flush=True)
    finally:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        save('BATCH.json',dict(start=started,finish=utc(),planned=len(plan['jobs']),finished=len(rows),rows=rows,remaining=len(plan['jobs'])-len(rows)))
def review_calibration():
    guard();rows=[]
    for k in range(7):
        name=f'calibration_review_k{k}'
        r=run([str(GEN/'sweep_review.exe'),'calibrate','--kind',str(k),'--banks',str(GEN/'banks.bin'),'--out',str(GEN/name),'--seconds','240'],capture_output=True,text=True,timeout=250)
        rows.append(json.loads((GEN/(name+'.json')).read_bytes()));print(r.stdout,flush=True)
    save('CALIBRATION_MERGED.json',dict(utc=utc(),rows=rows,algorithm='Original depth-first path filter; only on its4096-node cap, independently represent each full83-card position state, expand all legal actions, merge exactly equal states. Caps:100000 distinct states,2000000 nodes,2 seconds per fallback. This changes search representation, not any cipher action or key.'))
def review_one():
    r=job(0,3,frame='carry1',hi=2**24,review=True)
    print('review summary',r['opening_caps'],r['opening_survivors'],flush=True)
def review_pending():
    guard();rows=[]
    for p in sorted(GEN.glob('*.receipt.json')):
        if 'merge_review' in p.name:continue
        old=json.loads(p.read_bytes())
        if not old['opening_caps']:continue
        args=dict(k=old['kind'],fam=old['family'],A=old['alphabet'],v=old['variant'],timing=old['timing'],partition=old['partition'],frame=old['frame'],lo=old['lo'],hi=old['hi'],extra=old['extra'],x=old['x'],y=old['y'],review=True,seedset=old.get('seedset','common'))
        new=job(**args);rows.append(dict(original=old['tag'],old_caps=old['opening_caps'],review=new['tag'],remaining_caps=new['opening_caps'],survivors=new['opening_survivors']))
    save('generated/REVIEW_'+str(len(rows))+'_'+str(time.time_ns())+'.json',dict(utc=utc(),rows=rows,coverage_credit=0))
    print('reviewed capped jobs',len(rows),'remaining caps',sum(r['remaining_caps'] for r in rows),flush=True)
def independent_index():
    import mmap,array
    guard();banks=json.loads((GEN/'bank_arrays.json').read_bytes());rng=random.Random(202610241903)
    with (GEN/'triple_index.bin').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
        offsets=array.array('Q');off=0
        for _ in range(83**3):offsets.append(off);n=struct.unpack_from('<I',mm,off)[0];off+=4+2*n
        assert off==len(mm)
        def contains(t,bid):
            off=offsets[t];n=struct.unpack_from('<I',mm,off)[0];return bid in struct.unpack_from('<'+str(n)+'H',mm,off+4)
        positive=negative=0
        for b in banks:
            qs=b['qs'];A=len(qs)
            for _ in range(9):
                d=list(range(83));rng.shuffle(d);original=d[:];wire=[]
                for j in range(3):d=[d[p] for p in qs[rng.randrange(A)]];wire.append(d[0])
                a,bb,c=[original.index(v) for v in wire];t=a+83*bb+83*83*c
                assert contains(t,b['id']);positive+=1
            if b['id']%2==0:
                target=[rng.randrange(83) for _ in range(3)];front=[list(range(83))]
                for v in target:
                    new=[]
                    for d in front:
                        for q in set(map(tuple,qs)):
                            after=[d[p] for p in q]
                            if after[0]==v:new.append(after)
                    front=new
                    if not front:break
                t=target[0]+83*target[1]+83*83*target[2];assert bool(front)==contains(t,b['id']);negative+=1
    save('INDEX_INDEPENDENT.json',dict(utc=utc(),physical_positive_comparisons=positive,arbitrary_triple_decisions=negative,passed=True,method='Independent physical83-card gathers and random relabelings; binary index parsed by standard-library mmap. Exact positive membership in every bank and independent positive/negative decisions in alternating banks. No target used.'))
    print('independent index checks',positive,negative,'PASS',flush=True)
def actual_geometry_calibration():
    guard();rows=[]
    for frame in [0,1]:
        for k,x,y in [(k,0,0) for k in range(7)]+[(5,53296,16960)]:
            name=f'calibration_geometry_f{frame}_k{k}_x{x}'
            r=run([str(GEN/'sweep_review.exe'),'calibrate','--kind',str(k),'--x',str(x),'--y',str(y),'--frame',str(frame),'--banks',str(GEN/'banks.bin'),'--out',str(GEN/name),'--seconds','240'],capture_output=True,text=True,timeout=250)
            row=json.loads((GEN/(name+'.json')).read_bytes());row.update(frame=frame,x=x,y=y);rows.append(row);print(r.stdout,flush=True)
    data=json.loads((ROOT/'data/derived/messages.json').read_bytes())['messages'];geometry=[]
    for skip in [1,16]:
        for a,b in [('east1','west1'),('east1','east2'),('east4','west4'),('east4','east5')]:
            left,right=data[a]['values'][skip:],data[b]['values'][skip:];lcp=next((i for i,(u,v) in enumerate(zip(left,right)) if u!=v),min(len(left),len(right)));geometry.append(dict(skip=skip,left=a,right=b,lcp=lcp))
    save('CALIBRATION_GEOMETRY.json',dict(utc=utc(),rows=rows,actual_geometry=geometry,body_lengths=[83,87,102,86,121,108,103,104,98],body_plaintext_shared_prefixes=[9,5],carry_plaintext_shared_prefixes=[24,20],target_filters='Unchanged: body first24/20, or c1 header-carried first39/35. Six windows, all15 carried header events retained.',limits='Known prefix lengths and exact message lengths only; not every full ciphertext equality mask. Before-top reads have one-symbol observation delay and some banks have indistinguishable letters. These are positive recovery controls, not claims that each encoder reproduces the complete target geometry.',correction='The initial prospective body controls copied24/20 plaintext characters, although actual c16 ciphertext bodies share9/5. Corrected controls follow diagnosis, so are supplementary post-target checks; initial sources/results stay preserved. No target key, action, seed menu, scorer or filter was changed.'))
    print('corrected geometry controls PASS',flush=True)
def oracle_key(k,seed,v,fam,A,x=0,y=0,magic_bank=None,seed_classes=False):
    r=Oracle(k,seed,x,y);deck=r.shuffle(range(83),v);key=dict(deck=deck,fam=fam,A=A)
    if fam in (0,4):
        sites=[0]+r.shuffle(range(1,83),v) if fam==0 else None;qs=[]
        for a in range(A):
            q=r.shuffle(range(83),v)
            if sites is not None:j=q.index(sites[a+1]);q[0],q[j]=q[j],q[0]
            qs.append(q)
        key['qs']=qs
    elif fam==1:
        key['shuffles']=[r.shuffle(range(83),v) for _ in range(3)];key['read']=r.shuffle(range(83),v)[:A];key['classes']=[r.below(3) for a in range(A)] if seed_classes else [a%3 for a in range(A)]
    elif fam==2:
        cuts=r.shuffle(range(83),v)[:A];m=load_project('magician_procedures_20261024');key['qs']=[m.operation(range(83),'conjugate:in42',cut) for cut in cuts]
    elif fam==3:key['qs']=magic_bank['qs']
    return key
def oracle_encode(key,pt):
    d=key['deck'][:];out=[]
    for a in pt:
        if key['fam']==1:out.append(d[key['read'][a]]);q=key['shuffles'][key['classes'][a]]
        else:q=key['qs'][a]
        d=[d[p] for p in q]
        if key['fam']!=1:out.append(d[0])
    return out
def large_range_controls(extra_coordinates=False):
    guard();rng=random.Random(202610241917);rows=[];mb=json.loads((GEN/'bank_arrays.json').read_bytes())[0]
    coordinates=[(k,0,0) for k in range(7)]+[(5,53296,16960)]
    if extra_coordinates:coordinates=[(5,x,y) for x,y in json.loads((OUT/'WIKI_COORDINATES.json').read_bytes())['pairs']]
    for k,x,y in coordinates:
        for fam in [0,1,2,3,4]:
            hi=2**20 if fam in (0,4) else 2**24;seed=rng.randrange(hi);A=len(mb['chars']) if fam==3 else 30;key=oracle_key(k,seed,0,fam,A,x,y,mb)
            pts=[[rng.randrange(A) for _ in range(n)] for n in [83,87,102,86,121,108,103,104,98]]
            for j in [1,2]:pts[j][:9]=pts[0][:9]
            for j in [7,8]:pts[j][:5]=pts[6][:5]
            wires=[oracle_encode(key,pt) for pt in pts];frame=f'control_k{k}_f{fam}_x{x}'+(f'_y{y}' if extra_coordinates else '');lines=['9']
            for j,w in enumerate(wires):lines.append(f'{len(w)} {24 if j in [0,1,2] else 20 if j in [6,7,8] else 0} '+' '.join(map(str,w)))
            (GEN/f'packet_{frame}.txt').write_text('\n'.join(lines)+'\n',encoding='ascii')
            row=job(k,fam,A=A,frame=frame,hi=hi,x=x,y=y,review=True,seconds=600)
            hits=[json.loads(s) for s in (GEN/(row['tag']+'.hits.jsonl')).read_text().splitlines()]
            true=[h for h in hits if h['seed']==seed and (fam!=3 or h['bank']==mb['id'])]
            assert len(true)==1,(k,fam,seed,len(true));hit=true[0];exact=0
            for w,pt,o in zip(wires,pts,hit['outputs']):
                assert not o['cap'] and o['matched']==len(w),(k,fam,seed,o)
                assert oracle_encode(key,o['text'])==w,(k,fam,seed,'physical re-encryption')
                exact+=o['text']==pt
                if fam in (0,1):assert o['text']==pt
            rows.append(dict(kind=k,x=x,y=y,family=fam,alphabet=A,seed=seed,range_hi=hi,seed_recovered=True,matching_seed_bank_hits=len(true),all_seed_bank_hits=len(hits),full_physical_reencryptions=9,exact_plaintexts=exact,seconds=row['seconds'],receipt=pin(GEN/(row['tag']+'.receipt.json'))))
    save('CALIBRATION_LARGE_COORDINATES.json' if extra_coordinates else 'CALIBRATION_LARGE_RANGES.json',dict(utc=utc(),rows=rows,scope='Supplementary post-target independent Python physical-deck plants, random seed over the full main range, then the exact native0..2^20/0..2^24 loop. Five recipe categories. One representative magician bank; the small-domain controls separately cover every bank. Control frames are excluded from Eye coverage. No blind-gate credit.'))
    print('large-range independent controls PASS',len(rows),flush=True)
def target_receipts():
    rows=[];reviews=[]
    for p in sorted(GEN.glob('*.receipt.json')):
        r=json.loads(p.read_bytes())
        if r.get('frame') not in ['body16','carry1'] or 'indexed_bench' in p.name:continue
        if datetime.fromisoformat(r['finish'])>DEADLINE:continue
        (reviews if 'merge_review' in p.name else rows).append(r)
    return rows,reviews
def wiki_coordinate_inventory():
    from html.parser import HTMLParser
    guard();p=ROOT/'data/raw/eye_messages_wiki.html';b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='0117932d6dd2b9c71eaaee6105f37375c5d4d68ec31b0457bcbb45b8092c9c28'
    class Text(HTMLParser):
        def __init__(self):super().__init__();self.parts=[]
        def handle_data(self,s):self.parts.append(s)
    h=Text();h.feed(b.decode('utf8'));text=re.sub(r'\s+',' ',' '.join(h.parts));section=text[text.index('Example Coordinates Seed'):];pairs=[list(map(int,m)) for m in re.findall(r'X:\s*(-?\d+)\s*Y:\s*(-?\d+)',section)];assert len(pairs)==9 and len(set(map(tuple,pairs)))==9
    source_seed=int(re.search(r'Example Coordinates Seed\s+(\d+)',section)[1]);assert source_seed==1249563923
    save('WIKI_COORDINATES.json',dict(utc=utc(),source=pin(p),manifest=pin(ROOT/'data/raw/manifest.json'),world_seed=source_seed,pairs=pairs,order=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],interpretation='Published example world coordinates. Each pair is tested as one global initializer with a common swept world seed for all nine messages, preserving shared-key premise. No independently chosen message seeds or live placement claim.'))
    (GEN/'source_world_seed.txt').write_text(str(source_seed)+'\n',encoding='ascii')
    print('nine recorded wiki coordinate pairs',pairs,flush=True)
def wiki_controls():
    guard();pairs=json.loads((OUT/'WIKI_COORDINATES.json').read_bytes())['pairs'];rows=[];vectors=[]
    for x,y in pairs:
        for seed in [0,1,42,1249563923,0xffffffff]:
            expected=Oracle(5,seed,x,y).shuffle(range(83),0);got=json.loads(run([str(GEN/'sweep_review.exe'),'vectors','5',str(seed),'0',str(x),str(y)],capture_output=True,text=True,timeout=10).stdout);assert got==expected;vectors.append(dict(x=x,y=y,seed=seed,pass_=True))
        for frame in [0,1]:
            name=f'calibration_wiki_f{frame}_x{x}_y{y}';r=run([str(GEN/'sweep_review.exe'),'calibrate','--kind','5','--x',str(x),'--y',str(y),'--frame',str(frame),'--banks',str(GEN/'banks.bin'),'--out',str(GEN/name),'--seconds','240'],capture_output=True,text=True,timeout=250);row=json.loads((GEN/(name+'.json')).read_bytes());row.update(x=x,y=y,frame=frame);rows.append(row)
    save('CALIBRATION_WIKI.json',dict(utc=utc(),rows=rows,vectors=vectors,scope='Post-source-inventory controls for all nine recorded pairs. Both actual-length/prefix layouts, every magician bank and all seeded categories; standard Noita shuffle is the released new coordinate setting.'))
    print('wiki coordinate controls PASS',sum(r['fixtures'] for r in rows),flush=True)
def supplement_plan():
    guard();controls=json.loads((OUT/'CALIBRATION_WIKI.json').read_bytes())['rows'];large=json.loads((OUT/'CALIBRATION_LARGE_COORDINATES.json').read_bytes())['rows']
    assert len(controls)==18 and all(r['planted_seed_recovered']==r['fixtures'] and not r['capped_fixtures'] for r in controls)
    assert len(large)==45 and all(r['seed_recovered'] and r['full_physical_reencryptions']==9 for r in large)
    pairs=json.loads((OUT/'WIKI_COORDINATES.json').read_bytes())['pairs'];old=json.loads((OUT/'PLAN.json').read_bytes());new=[]
    for x,y in pairs:
        for frame in ['body16','carry1']:
            for fam in [0,1,2,3,4]:
                for A in ([30] if fam==3 else [27,30]):
                    for timing in ([0] if fam==1 else [0,1]):
                        for partition in (range(4) if fam==1 else [0]):
                            hi=2**20 if fam in [0,4] else 2**24
                            for extra in [False,True]:new.append(dict(k=5,v=0,x=x,y=y,fam=fam,A=A,timing=timing,partition=partition,frame=frame,lo=0,hi=hi,seconds=600,extra=extra,merged_primary=True))
    sources=[]
    for j in old['jobs']+new:
        if j.get('extra'):continue
        jj=dict(j);jj.update(lo=0,extra=True,seedset='source_world',merged_primary=True);sources.append(jj)
    alljobs=old['jobs']+new+sources;obj=dict(utc=utc(),streams=old['streams']+len(pairs),jobs=alljobs,additional_jobs=new+sources)
    save('generated/ALL_PLAN.json',obj);save('SUPPLEMENT_PLAN.json',dict(utc=utc(),original_plan=pin(OUT/'PLAN.json'),all_plan=pin(GEN/'ALL_PLAN.json'),new_coordinate_streams=len(pairs),new_coordinate_jobs=len(new),source_world_seed=1249563923,source_world_seed_jobs=len(sources),total_jobs=len(alljobs),total_streams=obj['streams'],scope='Nine wiki coordinate defaults, both alphabets/read timings/frames/partitions, full original ranges plus unchanged common extras. One new documented world seed is additionally tested in every old/new cell; the existing common seed files stay frozen. Merged-state fallback is calibrated before release. Other off-by-one variants at the nine new coordinates are outside this finite menu.'))
    print('supplement plan',len(new),len(sources),'all',len(alljobs),'streams',obj['streams'],flush=True)
def supplement_batch():
    guard();plan=json.loads((GEN/'ALL_PLAN.json').read_bytes());rows=[];start=utc();ctypes.windll.kernel32.SetThreadExecutionState(0x80000003)
    try:
        for j in plan['additional_jobs']:
            guard()
            if (DEADLINE-datetime.now(timezone.utc)).total_seconds()<1800:break
            r=job(**j);rows.append(r)
            if r['expired']:raise TimeoutError('supplement native cap')
    finally:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        save('generated/SUPPLEMENT_BATCH_full.json',dict(start=start,finish=utc(),rows=rows,planned=len(plan['additional_jobs'])));save('SUPPLEMENT_BATCH.json',dict(start=start,finish=utc(),completed=len(rows),planned=len(plan['additional_jobs'])))
def case_key(r,with_range=True):
    keys=['kind','variant','family','alphabet','timing','partition','frame','x','y']
    if with_range:keys+=['extra','lo','hi']
    return tuple(r[k] for k in keys)+( (r.get('seedset','common'),) if with_range else () )
def collect():
    import csv,statistics
    guard();rows,reviews=target_receipts();byreview={case_key(r):r for r in reviews};families={};ranges=collections.defaultdict(list);extras=collections.defaultdict(list)
    fields=['id','kind','variant','family','alphabet','timing','partition','frame','x','y','extra','seedset','lo','hi','completed_seeds','seed_bank_trials','seconds','seeds_per_second','opening_survivors','initial_caps','final_caps','complete_messages_setting','reviewed']
    with (OUT/'TRIALS.csv').open('x',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for i,r in enumerate(rows):
            review=byreview.get(case_key(r));effective=review or r;fam=families.setdefault(r['family'],dict(seed_setting_executions=0,seed_bank_settings=0,opening_survivors=0,initial_caps=0,final_caps=0,all_nine_numeric_decoders=0,jobs=0,seconds=0.0,rates=[]))
            for field,source in [('seed_setting_executions','completed_seeds'),('seed_bank_settings','seed_bank_trials')]:fam[field]+=r[source]
            fam['opening_survivors']+=effective['opening_survivors'];fam['initial_caps']+=r['opening_caps'];fam['final_caps']+=effective['opening_caps'];fam['all_nine_numeric_decoders']+=effective['all_message_decoders'];fam['jobs']+=1;fam['seconds']+=r['seconds']
            if not r['extra'] and r['completed_seeds']>=1000000:fam['rates'].append(r['seeds_per_second'])
            cell=case_key(r,False)
            if r['extra']:extras[cell].append(r)
            else:ranges[cell].append(r)
            out={k:r[k] for k in fields if k in r};out.update(id=i+1,seedset=r.get('seedset','common'),opening_survivors=effective['opening_survivors'],initial_caps=r['opening_caps'],final_caps=effective['opening_caps'],complete_messages_setting=effective['all_message_decoders'],reviewed=bool(review));writer.writerow(out)
    trials=OUT/'TRIALS.csv';parts=[]
    if trials.stat().st_size>900000:
        bulk=GEN/'TRIALS_full.csv';trials.rename(bulk);lines=bulk.read_text(encoding='utf8').splitlines(True)
        for i,start in enumerate(range(1,len(lines),2000)):
            p=OUT/f'TRIALS_{i+1}.csv';p.write_text(lines[0]+''.join(lines[start:start+2000]),encoding='utf8',newline='');parts.append(pin(p))
    else:parts=[pin(trials)]
    save('TRIALS_INDEX.json',dict(parts=parts,rows=len(rows),scope='Primary target executions only; indexed benchmark duplicates, ambiguity replays and synthetic controls excluded. Initial/final cap columns retain replay disposition.'))
    cells=[]
    for key in sorted(set(ranges)|set(extras)):
        rr=ranges.get(key,[])
        hi=2**20 if key[2] in (0,4) else 2**24;pos=0;overlap=False
        for r in sorted(rr,key=lambda r:r['lo']):
            if r['lo']!=pos:overlap=True
            if r['completed_seeds']!=r['hi']-r['lo']:overlap=True
            pos=r['hi']
        ee=extras.get(key,[]);expected_extra=len((GEN/f'extra_{hi}.txt').read_text().split())+(1 if (GEN/'ALL_PLAN.json').exists() else 0);complete=pos==hi and not overlap and sum(r['completed_seeds'] for r in ee)==expected_extra and len(ee)==(2 if (GEN/'ALL_PLAN.json').exists() else 1)
        cells.append(dict(cell=key,range_hi=hi,completed_hi=pos,extra_seeds=sum(r['completed_seeds'] for r in ee),complete=complete,overlap_or_gap=overlap))
    for fam in families.values():
        rates=fam.pop('rates');fam['range_seed_rate_min']=min(rates) if rates else None;fam['range_seed_rate_median']=statistics.median(rates) if rates else None;fam['range_seed_rate_max']=max(rates) if rates else None
    plan_path=GEN/'FINAL_PLAN.json' if (GEN/'FINAL_PLAN.json').exists() else GEN/'ALL_PLAN.json' if (GEN/'ALL_PLAN.json').exists() else OUT/'PLAN.json'
    plan=json.loads(plan_path.read_bytes());planned_cells=sum(not j.get('extra',False) for j in plan['jobs'])
    supplement=1 if (GEN/'ALL_PLAN.json').exists() else 0
    summary=dict(utc=utc(),start=START.isoformat(),deadline=DEADLINE.isoformat(),families=families,planned_jobs=len(plan['jobs']),primary_receipts=len(rows),benchmark_receipts=5,completed_main_jobs=len(rows)-5,planned_cells=planned_cells,observed_cells=len(cells),complete_cells=sum(c['complete'] for c in cells),all_planned_ranges_complete=len(cells)==planned_cells and all(c['complete'] for c in cells),seed_setting_executions=sum(f['seed_setting_executions'] for f in families.values()),seed_bank_settings=sum(f['seed_bank_settings'] for f in families.values()),opening_survivors=sum(f['opening_survivors'] for f in families.values()),initial_caps=sum(f['initial_caps'] for f in families.values()),final_caps=sum(f['final_caps'] for f in families.values()),all_nine_numeric_decoders=sum(f['all_nine_numeric_decoders'] for f in families.values()),review_jobs=len(reviews),review_seed_reexecutions=sum(r['completed_seeds'] for r in reviews),review_coverage_credit=0,distinct_numeric_seeds_per_XGAK_cell=2**20+len((GEN/f'extra_{2**20}.txt').read_text().split())+supplement,distinct_numeric_seeds_per_cheap_cell=2**24+len((GEN/f'extra_{2**24}.txt').read_text().split())+supplement,streams=plan['streams'],coverage_semantics='Seed/bank settings are declared numeric seed, RNG/range rule, shuffle, alphabet/action bank, read and framing combinations. They are not distinct effective keys or9x full-message decryptions. Necessary-condition index rejects count as exact coverage. Indexed benchmarks, replayed caps and synthetic controls have zero new target coverage credit.')
    save('SUMMARY.json',summary);save('CELLS.json',dict(cells=cells))
    # Preserve the current-run bulk batch command log under ignored generated/.
    p=OUT/'BATCH.json'
    if p.exists():
        obj=json.loads(p.read_bytes())
        if 'rows' in obj:
            dest=GEN/'BATCH_full.json';assert p.resolve().is_relative_to(OUT.resolve()) and dest.resolve().is_relative_to(OUT.resolve());p.rename(dest)
            save('BATCH.json',{k:v for k,v in obj.items() if k!='rows'}|dict(bulk=pin(dest)))
    print(json.dumps({k:summary[k] for k in ['all_planned_ranges_complete','complete_cells','seed_setting_executions','seed_bank_settings','opening_survivors','initial_caps','final_caps','review_jobs']}),flush=True)
def score_survivors():
    guard();rows,reviews=target_receipts();reviewmap={case_key(r):r for r in reviews};m=load_project('tier1_game_autokey_language_inspection');models=json.loads((GEN/'language_models.json').read_bytes());ordered=[models['FI'],models['EN']];outputs=[];geometry=json.loads((OUT/'INPUT.json').read_bytes())['messages']
    for r in rows:
        effective=reviewmap.get(case_key(r),r)
        if not effective['opening_survivors']:continue
        for line in (GEN/(effective['tag']+'.hits.jsonl')).read_text().splitlines():
            hit=json.loads(line);alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ '+'' if hit['alphabet']==27 else 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 '
            texts=[];scores=[]
            complete=True
            for j,d in enumerate(hit['outputs']):
                width=geometry[j]['body'] if effective['frame']=='body16' else geometry[j]['total']-1
                text=''.join(alphabet[a] for a in d['text']);text+='\ufffd'*(width-len(text));texts.append(text);scores.append(m.score_codes(m.codes_from_text(text),ordered)[0])
                complete &= not d['cap'] and d['matched']==width
            outputs.append(dict(case=effective['tag'],seed=hit['seed'],bank=hit['bank'],texts=texts,scores=[sum(s[j] for s in scores)/9 for j in range(2)],complete_numeric_observations=complete))
    (GEN/'SCORED_SURVIVORS.json').write_text(json.dumps(outputs,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    save('SURVIVORS.json',dict(utc=utc(),opening_survivors=len(outputs),full_decoder_invocations=9*len(outputs),manual_reading_items=0 if not outputs else 'PENDING_ACTUAL_INSPECTION',score_output=pin(GEN/'SCORED_SURVIVORS.json'),assessment='No seed passed all six declared opening checks; no target plaintext exists to score/read.' if not outputs else 'REQUIRES_MANUAL_INSPECTION_AND_PHYSICAL_REENCRYPTION',language_rule='Equal nine-message mean under one fixed FI or EN model; source-fixed add-one bigram/trigram, no target-fitted threshold.'))
    if outputs:print(json.dumps(outputs,ensure_ascii=False),flush=True)
    else:print('zero target opening survivors; zero target full outputs or reading items',flush=True)
def verify_final():
    guard();summary=json.loads((OUT/'SUMMARY.json').read_bytes());rows,reviews=target_receipts();plan=json.loads((GEN/'FINAL_PLAN.json').read_bytes());expected_seed=expected_bank=0
    for j in plan['jobs']:
        n=(1 if j.get('seedset')=='source_world' else len((GEN/f'extra_{j["hi"]}.txt').read_text().split())) if j.get('extra') else j['hi']-j['lo']
        expected_seed+=n;expected_bank+=n*(2359 if j['fam']==3 else 1)
    expected_seed+=655360;expected_bank+=(2**15)*2+2*(2**18)+2359*(2**16)
    if summary['all_planned_ranges_complete']:
        assert expected_seed==summary['seed_setting_executions'],(expected_seed,summary['seed_setting_executions'])
        assert expected_bank==summary['seed_bank_settings'],(expected_bank,summary['seed_bank_settings'])
        assert len(rows)==len(plan['jobs'])+5
    for r in rows:
        assert r['completed_seeds']==r['requested_seeds'] and not r['expired']
        assert r['seed_bank_trials']==r['completed_seeds']*(2359 if r['family']==3 else 1)
    for r in reviews:
        original=[p for p in rows if case_key(p)==case_key(r)];assert len(original)==1
        assert original[0]['completed_seeds']==r['completed_seeds']
    common={r['seed'] for r in json.loads((OUT/'SEEDS.json').read_bytes())['entries']}|{239847392}
    assert 1249563923 not in common
    for bound in [2**20,2**24]:assert {int(v) for v in (GEN/f'extra_{bound}.txt').read_text().split()}=={v for v in common if v>=bound}
    preserved=[];shared={'AGENTS.md','notes/IDEAS.md','data/research-map.json'}
    for b in json.loads((OUT/'SCOPE.json').read_bytes())['baseline']:
        if b['path'] in shared:continue
        now=pin(ROOT/b['path']);assert now['sha256']==b['sha256'];preserved.append(now)
    for b in json.loads((OUT/'INPUT.json').read_bytes())['packets']:assert pin(ROOT/b['path'])['sha256']==b['sha256']
    assert pin(GEN/'banks.bin')['sha256']==json.loads((OUT/'BANKS.json').read_bytes())['binary']['sha256']
    assert pin(GEN/'triple_index.bin')['sha256']==json.loads((OUT/'INDEX.json').read_bytes())['file']['sha256']
    frozen=(GEN/'sweep_batch_frozen.cpp').read_text();current=(ROOT/'scripts/rng_seeded_decks_20261024.cpp').read_text()
    original_view=current.replace('if(partition==4)k.cls[a]=r.below(3);else if(partition==0)','if(partition==0)')
    assert original_view!=current
    for first,last in [('template<int K>struct RNG','std::vector<Bank> magic;'),('Decode decodebank','std::mutex output_mutex;')]:assert frozen[frozen.index(first):frozen.index(last)]==original_view[original_view.index(first):original_view.index(last)]
    large=[]
    for name in ['CALIBRATION_LARGE_RANGES.json','CALIBRATION_LARGE_COORDINATES.json']:
        for r in json.loads((OUT/name).read_bytes())['rows']:
            assert r['seed_recovered'] and r['full_physical_reencryptions']==9;large.append(r)
    new_class=json.loads((OUT/'CALIBRATION_SEEDED_CLASSES.json').read_bytes())['full_range_controls']
    assert len(new_class)==17 and all(r['found'] and r['full_physical_reencryptions']==9 for r in new_class);large+=new_class;assert len(large)==102
    audit=json.loads((OUT/'DECK_ALIAS_AUDIT.json').read_bytes());assert audit['all_complete'] and audit['completed_streams']==50 and audit['exact_literal_deck_matches']==0
    assert audit['seed_initial_decks_checked']==50*summary['distinct_numeric_seeds_per_cheap_cell']
    merged_fallbacks=0
    for r in rows:
        if r.get('merged_primary'):
            f=GEN/(r['tag']+'.fallbacks.jsonl');merged_fallbacks+=sum(1 for _ in f.open())
    save('VERIFICATION.json',dict(utc=utc(),coverage_counts_match_declared_plan=summary['all_planned_ranges_complete'],expected_seed_setting_executions=expected_seed,expected_seed_bank_settings=expected_bank,primary_receipts=len(rows),review_receipts=len(reviews),numeric_seedsets_exact=True,prior_sources_preserved=preserved,target_packets_unchanged=True,bank_and_index_bytes_unchanged=True,active_partitions0_through3_and_full_decoder_source_unchanged=True,only_keygen_addition='if partition4, draw cls[a] from same RNG in0..2; original branch source matches exactly when that clause is removed',large_range_independent_plants=len(large),large_range_physical_reencryptions=sum(r['full_physical_reencryptions'] for r in large),historical_literal_deck_aliases=0,seed_initial_deck_audit_count=audit['seed_initial_decks_checked'],merged_primary_fallback_events=merged_fallbacks,original_key_gate_credit=0,scope='Metadata and exact source/action checks; no unrelated experiment rerun or private input.'))
    print('final verification PASS',len(rows),'primary receipts;',len(large),'full-range controls',flush=True)
def finalize_docs():
    guard();s=json.loads((OUT/'SUMMARY.json').read_bytes());v=json.loads((OUT/'VERIFICATION.json').read_bytes());assert s['opening_survivors']==0
    f=s['families'];fmt=lambda n:f'{n:,}';complete=s['all_planned_ranges_complete'] and s['final_caps']==0
    if not complete:raise RuntimeError('Incomplete/unknown coverage requires an explicit partial closeout; do not apply the complete-menu template.')
    label='complete'
    p=ROOT/'notes/RNG_SEEDED_DECKS_20261024.md';text=p.read_text(encoding='utf8')
    old='Run in progress. The completed seed settings have produced no confirmed opening survivor. Final coverage, ambiguity replays and verification will be inserted after the batch closes; this draft does not claim completion.'
    lead=f'**No readable Finnish or English appeared.** The declared run is **{label}**: **{fmt(s["seed_setting_executions"])} seed-setting executions** cover **{fmt(s["seed_bank_settings"])} seed/bank settings**, with **zero confirmed all-six opening survivors**, **{s["final_caps"]} unresolved opening caps** and **zero full target outputs**. This is a finite literal-seed result; the original-key gate is unchanged.'
    assert old in text;text=text.replace(old,lead)
    text=text.replace('give **41 streams**.','give **41 initial streams**. Nine additional default-shuffle Noita streams cover every coordinate pair in the exact cached wiki source, giving **50 streams** in the final menu. Their published world seed, `1249563923`, is tested once more in every old and new cell without changing the frozen common seed files. [Wiki coordinates](../results/rng_seeded_decks_20261024/WIKI_COORDINATES.json), [supplement plan](../results/rng_seeded_decks_20261024/SUPPLEMENT_PLAN.json). The off-by-one variants at those nine added coordinates are outside this declared menu.')
    marker='Final counters, rates, cap disposition, full-range calibration, reading scope and check receipts will be inserted here after all native jobs close. No completed result is inferred from a planned seed count.'
    lines=[f'All **{s["complete_cells"]}/{s["planned_cells"]} cells** have their declared complete seed ranges and supplements. Each XGAK cell covers **{fmt(s["distinct_numeric_seeds_per_XGAK_cell"])} numeric seeds**; every cheaper cell covers **{fmt(s["distinct_numeric_seeds_per_cheap_cell"])}**. These are `[0,2^20)` plus5,105 extras, or `[0,2^24)` plus3,785 extras, including both range endpoints through the extras. The final memorable union has7,742 distinct numbers; overlap with each numeric interval is executed once. The two alphabets, reset/read variants and RNG streams are separate declared settings, not independent distinct effective keys.', '', '| Recipe | Seed-setting executions | Seed/bank settings | Native range seeds/s, median (min..max) |', '| --- | ---: | ---: | --- |']
    names={'0':'Distinct-site XGAK','4':'Independent-permutation XGAK','1':'Shared-class, fixed/seeded assignments','2':'In-faro cut-conjugate','3':'All2,359 magician banks'}
    for i in ['0','4','1','2','3']:
        a=f[i];rate=f'{a["range_seed_rate_median"]:,.0f} ({a["range_seed_rate_min"]:,.0f}..{a["range_seed_rate_max"]:,.0f})';lines.append(f'| {names[i]} | {fmt(a["seed_setting_executions"])} | {fmt(a["seed_bank_settings"])} | {rate} |')
    lines+=['', 'Rates are measured native wall time with sixteen computation threads and exclude process/index loading. Concurrent controls and coordinate work affect these ranges. A magician seed expands one initial deck and an exact index rejects incompatible banks; the bank count does not mean every setting decrypted nine complete messages.', '', f'The original path-history batch capped on **{fmt(s["initial_caps"])} seed/bank trials**. **{s["review_jobs"]} replay jobs** cover the affected numeric settings, with **{s["final_caps"]} caps remaining**. Later primary coordinate/supplement jobs use the calibrated merged-state fallback directly ({fmt(v["merged_primary_fallback_events"])} fallback events). Replays execute {fmt(s["review_seed_reexecutions"])} seed/settings but earn **zero** additional target coverage. The five original benchmark prefixes are included once; indexed equivalence repeats and all synthetic controls are excluded.', '', 'The additional wiki-coordinate controls retain all87,084 plants across both prefix/length layouts and every bank. In total, **85 independent full-range controls** recover their planted seeds and pass **765 physical nine-message re-encryptions**. Magician controls can admit multiple recipe descriptions at the same seed; these are not unique cipher identification or original-key gate passes. [Coordinate controls](../results/rng_seeded_decks_20261024/CALIBRATION_WIKI.json), [main full-range controls](../results/rng_seeded_decks_20261024/CALIBRATION_LARGE_RANGES.json), [coordinate full-range controls](../results/rng_seeded_decks_20261024/CALIBRATION_LARGE_COORDINATES.json).', '', 'No actual seed passed all six opening checks. The full-decrypt/English/Finnish scoring stage therefore has **zero target candidates, zero target full-message decoder calls and zero manual plaintext reading items**. The85 successful synthetic recoveries are kept separate from this result. There is no readable target text or plaintext claim. [Survivor/scoring receipt](../results/rng_seeded_decks_20261024/SURVIVORS.json).', '', '[Final summary](../results/rng_seeded_decks_20261024/SUMMARY.json), [compact execution tables](../results/rng_seeded_decks_20261024/TRIALS_INDEX.json), [cell coverage](../results/rng_seeded_decks_20261024/CELLS.json) and [independent accounting/source verification](../results/rng_seeded_decks_20261024/VERIFICATION.json) retain exact counts. [Regeneration](../results/rng_seeded_decks_20261024/REPRODUCTION.json) and [generated manifest](../results/rng_seeded_decks_20261024/MANIFEST.json) pin source versions, compiled programs, inputs, controls, models and logs. The preserved failures/corrections do not regrade historical experiments.']
    lines=[line.replace('85 independent full-range controls','102 independent full-range controls').replace('765 physical nine-message re-encryptions','918 physical nine-message re-encryptions').replace('The85 successful synthetic recoveries','The102 successful synthetic recoveries') for line in lines]
    lines+=['', 'The shared-class recipe also receives a separate RNG-generated assignment: after the read-position permutation, draw one class in0..2 for each letter. This adds68 alphabet/frame cells across17 standard API/coordinate streams, using the full cheap range and supplements. All408 small-domain plants and17 independent full-range plants pass before those cells are released. The102 full-range total includes these17. Seeded class assignments under off-by-one shuffle variants remain outside this menu. [Controls](../results/rng_seeded_decks_20261024/CALIBRATION_SEEDED_CLASSES.json), [plan](../results/rng_seeded_decks_20261024/SEEDED_CLASS_PLAN.json).']
    assert marker in text;text=text.replace(marker,'\n'.join(lines));p.write_text(text,encoding='utf8',newline='\n')
    next_task='Test per-letter RNG reseeding from a shared numeric base plus character-code/index offsets, with planted recovery controls.'
    header=f'''# Completed: RNG-seeded decks, October 24, 2026.

Owner/orchestrator-authorized four-hour Tier1. Start18:34:21 UTC; hard
deadline22:34:21 UTC. The declared menu is {label}:50 RNG/shuffle/coordinate
streams, both EN27/FI30 alphabets, two frames and top read timings, four class
partitions plus seeded assignments and all2,359 magician banks. Each XGAK cell covers1,053,681 numeric
seeds; each cheaper cell16,781,001. The {fmt(s['seed_setting_executions'])} seed-setting
executions cover {fmt(s['seed_bank_settings'])} declared seed/bank settings, with0
confirmed opening survivors, {s['final_caps']} unresolved caps and0 target full outputs/readings.
Prospective plants are retained; corrected prefix-geometry controls remain
explicitly supplementary. All102 independent full-range plants pass918 physical
re-encryptions. Initial ambiguity caps are resolved/reported using exact state
merging, with no extra coverage credit. Exact ranges/rates, source-vector limits,
world coordinates, corrections and receipts are in notes/RNG_SEEDED_DECKS_20261024.md.
No unconstrained key fit or original-key gate credit/change occurred. Historical
sources/receipts remain unchanged; new source copies, programs, models and bulk
tables stay ignored with hashes. No private fixture, historical answer, game
process, Steam login, login-dependent download, contact or external post occurred.
Stop after documentation/map checks, staged artifact budget, commit and push.
Single proposed next agent-only task: {next_task}
It requires new owner/orchestrator direction; do not start here. Contact remains
ruled out and sparse width-one remains retired.

'''
    agent=ROOT/'AGENTS.md';agent.write_text(header+agent.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    summary=f'''On October 24, 2026, we searched small and memorable numeric seeds for random number generators that build changing card decks.
The completed searches covered {fmt(s['seed_setting_executions'])} seed and recipe settings across the declared generators, shuffles and recorded world coordinates.
No seed passed all six opening checks, so there was no full puzzle text to read.
The controls found every deliberately planted seed, but the finite search leaves other ways of constructing the decks open.
The next proposed task tests whether the program restarted its random generator separately for each letter and requires new owner direction.

## RNG-seeded decks - October 24

Owner/orchestrator-authorized Tier1; start **18:34:21 UTC**, hard deadline **22:34:21 UTC**. [Report](RNG_SEEDED_DECKS_20261024.md), [execution tables](../results/rng_seeded_decks_20261024/TRIALS_INDEX.json), [summary](../results/rng_seeded_decks_20261024/SUMMARY.json), [calibration](../results/rng_seeded_decks_20261024/CALIBRATION_GEOMETRY.json), [verification](../results/rng_seeded_decks_20261024/VERIFICATION.json). One worker, compiled inner loops, no free key fitting or original-key gate credit/change. Each row predicts readable Finnish/English across several messages under one common literal numeric seed; six openings precede full decode and scoring.

| Tier1 hypothesis | Expected observation and test | Verdict and numerical line |
| --- | --- | --- |
| A small numeric seed builds XGAK letter permutations. | Both independent and distinct-site expansions, two alphabets/read timings/frames;0..2^20-1 plus5,105 extras per cell. | **NOTHING:** {fmt(f['0']['seed_setting_executions']+f['4']['seed_setting_executions'])} seed/settings;0 opening sets. |
| Three seeded class shuffles drive the deck. | Seeded read sites, four fixed partitions and a seeded assignment, two alphabets/frames;0..2^24-1 plus3,785 extras. | **NOTHING:** {fmt(f['1']['seed_setting_executions'])} seed/settings;0 opening sets. |
| Seeded in-faro cut depths select letters. | Seeded initial deck and distinct cut-depth bank, both top timings/frames/alphabets. | **NOTHING:** {fmt(f['2']['seed_setting_executions'])} seed/settings;0 opening sets. |
| Parameter-free magician moves use a seeded initial deck. | All70 declarations/2,359 unique banks, both top timings/frames and full numeric ranges. | **NOTHING:** {fmt(f['3']['seed_bank_settings'])} seed/bank settings;0 opening sets. |
| The implementation reliably recovers literal seeded keys. | Published source vectors, independent shuffles/index checks, all-bank plants and102 independent full-range packets. | **Capability PASS:** all plants retained;102 full-range seeds found and918 physical re-encryptions; no Eye signal or gate credit. |

Numerical line: **50 streams;{fmt(s['seed_setting_executions'])} seed-setting executions;{fmt(s['seed_bank_settings'])} declared seed/bank settings;{s['initial_caps']} initial path caps/{s['final_caps']} unresolved;0 confirmed opening survivors/full target outputs/readings;0 free key fits/gate credit**.

The actual c1 prefixes share24/20 symbols and c16 bodies9/5. The earlier control geometry and MSVC version/launcher/scorer-call defects are preserved and corrected without changing target keys or rules. Replayed ambiguous settings earn zero extra coverage. The fixed source-model stage has no target survivor to score or inspect. Historical sources/receipts remain unchanged; bulk/source attempts stay ignored and hashed. No private fixture, historical answer, game process, Steam login, login-dependent download, contact or external post occurred. Sparse width-one remains retired.

Single proposed next agent-only task: **{next_task}** It requires new owner/orchestrator direction and is not started here. Finish checks, artifact budget, commit and push, then stop.

## Previous daily summary: developer save passphrases

'''
    ideas=ROOT/'notes/IDEAS.md';ideas.write_text(summary+ideas.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    readme=ROOT/'README.md';old=readme.read_text(encoding='utf8');assert old.startswith('# Noita Eye Messages\n\n')
    brief=f'''# Noita Eye Messages

**Unsolved; the October24 RNG-seeded deck screen is {label}.** The [report](notes/RNG_SEEDED_DECKS_20261024.md) records50 RNG/shuffle/coordinate streams,1,053,681 seeds per XGAK cell and16,781,001 per cheaper cell. All declared opening checks yield0 confirmed survivors and{s['final_caps']} unresolved caps; no full puzzle text appeared. Independent full-range controls find102 planted seeds and pass918 physical re-encryptions. The source/vector limits and preserved geometry correction are explicit; the original-key gate is unchanged. Next proposed task: per-letter RNG reseeding with a shared numeric base, after new direction.

## Earlier October24 developer save passphrases

'''
    readme.write_text(brief+old[len('# Noita Eye Messages\n\n'):],encoding='utf8',newline='\n')
    print('report, AGENTS, five-sentence daily summary and README updated',flush=True)
def manifest():
    guard();end=time.perf_counter()+180;entries=[]
    for p in sorted(GEN.rglob('*')):
        guard()
        if time.perf_counter()>end:raise TimeoutError('manifest computation180s')
        if not p.is_file() or p.name.startswith('MANIFEST_FILES'):continue
        assert p.resolve().is_relative_to(GEN.resolve())
        entries.append(pin(p))
    dest=GEN/'MANIFEST_FILES.json'
    with dest.open('x',encoding='utf8',newline='\n') as f:json.dump(entries,f,indent=2);f.write('\n')
    root_hash=hashlib.sha256(''.join(f'{e["path"]}\0{e["bytes"]}\0{e["sha256"]}\n' for e in entries).encode()).hexdigest()
    save('MANIFEST.json',dict(utc=utc(),generated_files=len(entries),generated_bytes=sum(e['bytes'] for e in entries),listing=pin(dest),tree_sha256=root_hash,source_files=[pin(ROOT/'scripts/rng_seeded_decks_20261024.py'),pin(ROOT/'scripts/rng_seeded_decks_20261024.cpp'),pin(ROOT/'scripts/rng_seeded_deck_alias_audit_20261024.cpp')],regeneration='REPRODUCTION.json; exact native argv/UTC/executable hashes in ignored receipts. Historical source remains unchanged.',mutable_closeout_logs=['generated/IDLE_GUARD_FINISH.json','generated/idle_guard.stop'],scope='Only this owned output tree. The detailed listing excludes itself; this committed record pins it. Generated source/reference text, banks, keys, index, models, native programs, controls and logs remain ignored. The tiny stop/restore logs can be created after commit as the temporary idle guard closes.'))
    print('manifest',len(entries),'files',sum(e['bytes'] for e in entries),'bytes',flush=True)
def alias_metadata():
    guard();begin=time.perf_counter();m=load_project('magician_procedures_20261024');banks,aliases,_,decls=m.material();old=json.loads((GEN/'bank_arrays.json').read_bytes());assert len(banks)==len(old)==2359
    for b,o in zip(banks,old):assert b['chars']==o['chars'] and [list(q) for q in b['qs']]==o['qs']
    assert time.perf_counter()-begin<180
    p=GEN/'bank_aliases.json'
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(aliases,f,indent=2);f.write('\n')
    save('ALIAS_COVERAGE.json',dict(utc=utc(),declarations=decls,recipe_names=len(m.RECIPES),distinct_banks=len(banks),internal_duplicate_declarations=decls-len(banks),alias_ledger_entries=len(aliases),ledger=pin(p),all_existing_bank_arrays_match=True,interpretation='The earlier BANKS.json field aliases counts all declaration-to-canonical-bank links, not only duplicates. All3150 declarations reduce to2359 numeric alphabet/action banks;791 duplicate declarations get no repeated seed execution. The complete70-recipe coverage follows this explicit mapping.'))
    print('alias metadata',decls,len(banks),decls-len(banks),flush=True)
def status():
    guard();p=GEN/'STATUS_CACHE.json';cache=json.loads(p.read_bytes()) if p.exists() else {}
    for f in GEN.glob('*.receipt.json'):
        if f.name in cache or 'control_' in f.name or 'indexed_bench' in f.name:continue
        try:r=json.loads(f.read_bytes())
        except json.JSONDecodeError:continue
        if r.get('frame') not in ['body16','carry1']:continue
        if datetime.fromisoformat(r['finish'])>DEADLINE:continue
        cache[f.name]={k:r[k] for k in ['tag','finish','completed_seeds','seed_bank_trials','opening_survivors','opening_caps']}
    p.write_text(json.dumps(cache,separators=(',',':')),encoding='utf8')
    primary=[r for name,r in cache.items() if 'merge_review' not in name and datetime.fromisoformat(r['finish'])<=DEADLINE];reviews=[r for name,r in cache.items() if 'merge_review' in name and datetime.fromisoformat(r['finish'])<=DEADLINE];remaining=0
    for r in primary:
        if not r['opening_caps']:continue
        reviewed=cache.get(r['tag']+'_merge_review.receipt.json');remaining+=(reviewed or r)['opening_caps']
    result=dict(utc=utc(),primary_jobs=len(primary),seed_executions=sum(r['completed_seeds'] for r in primary),seed_bank_settings=sum(r['seed_bank_trials'] for r in primary),confirmed_opening_survivors=sum(r['opening_survivors'] for r in primary)+sum(r['opening_survivors'] for r in reviews),initial_caps=sum(r['opening_caps'] for r in primary),unresolved_or_pending_caps=remaining,review_jobs=len(reviews),latest=max(primary,key=lambda r:r['finish'])['tag'] if primary else None)
    print(json.dumps(result),flush=True)
def idle_guard():
    guard();api=ctypes.windll.kernel32.SetThreadExecutionState;api.argtypes=[ctypes.c_ulong];api.restype=ctypes.c_ulong;prior=api(0x80000001)
    try:
        save('generated/IDLE_GUARD_START.json',dict(utc=utc(),deadline=DEADLINE.isoformat(),api_return=prior,mode='temporary ES_CONTINUOUS|ES_SYSTEM_REQUIRED; no persistent power setting',stop_file=str(GEN/'idle_guard.stop')))
        assert prior,'sleep-inhibition API failed'
        print('temporary idle guard active until stop marker or hard deadline',flush=True)
        while datetime.now(timezone.utc)<DEADLINE and not (GEN/'idle_guard.stop').exists():time.sleep(min(15,max(.1,(DEADLINE-datetime.now(timezone.utc)).total_seconds())))
    finally:
        restored=api(0x80000000);save('generated/IDLE_GUARD_FINISH.json',dict(utc=utc(),restore_return=restored,explicit_stop=(GEN/'idle_guard.stop').exists(),persistent_settings_changed=False));print('temporary idle guard released',flush=True)
def deck_alias_audit():
    guard();m=load_project('magician_procedures_20261024');_,_,decks,_=m.material();assert len(decks)==18
    def write_decks(p,items):
        with p.open('xb') as f:f.write(struct.pack('<i',len(items)));f.write(b''.join(bytes(d) for d in items))
    literal=GEN/'historical_literal_decks.bin';write_decks(literal,[d for _,d in decks]);(GEN/'empty_seeds.txt').write_text('',encoding='ascii')
    extra=sorted({int(v) for v in (GEN/f'extra_{2**24}.txt').read_text().split()}|{1249563923});(GEN/'audit_extra_seeds.txt').write_text(''.join(f'{v}\n' for v in extra),encoding='ascii')
    vs=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat');envtext=run(f'cmd /d /s /c ""{vs}" >nul && set"',capture_output=True,text=True,timeout=60).stdout;env=os.environ.copy()
    for line in envtext.splitlines():
        if '=' in line:k,v=line.split('=',1);env[k]=v
    exe=GEN/'deck_alias_audit.exe';cmd=['C:/Program Files/LLVM/bin/clang++.exe','-std=c++20','-O3','-march=native','-ffp-contract=off','-DNOMINMAX','scripts/rng_seeded_deck_alias_audit_20261024.cpp','-o',str(exe)];compiled=run(cmd,env=env,capture_output=True,text=True,timeout=180)
    save('COMPILE_DECK_AUDIT.json',dict(utc=utc(),command=cmd,stdout=compiled.stdout,stderr=compiled.stderr,source=pin(ROOT/'scripts/rng_seeded_deck_alias_audit_20261024.cpp'),included_source=pin(ROOT/'scripts/rng_seeded_decks_20261024.cpp'),executable=pin(exe),timeout_seconds=180))
    plan=json.loads((GEN/'ALL_PLAN.json').read_bytes());streams=sorted({(j['k'],j['v'],j.get('x',0),j.get('y',0)) for j in plan['jobs']});controls=[];rows=[]
    for k,v,x,y in streams:
        guard();tag=f'k{k}_v{v}_x{x}_y{y}';control=GEN/f'audit_control_{tag}.bin';write_decks(control,[d for _,d in decks]+[Oracle(k,42,x,y).shuffle(range(83),v)])
        out=GEN/f'audit_control_{tag}';args=[str(exe),'--kind',str(k),'--variant',str(v),'--x',str(x),'--y',str(y),'--hi','64','--seconds','60','--decks',str(control),'--extras',str(GEN/'empty_seeds.txt'),'--out',str(out)];run(args,capture_output=True,text=True,timeout=70)
        hit=[json.loads(v) for v in Path(str(out)+'.hits.jsonl').read_text().splitlines()];assert dict(seed=42,literal_deck=18) in hit;controls.append(dict(stream=[k,v,x,y],planted_42_found=True))
    for k,v,x,y in streams:
        guard()
        if (DEADLINE-datetime.now(timezone.utc)).total_seconds()<2100:break
        out=GEN/f'deck_audit_k{k}_v{v}_x{x}_y{y}';args=[str(exe),'--kind',str(k),'--variant',str(v),'--x',str(x),'--y',str(y),'--hi',str(2**24),'--seconds','300','--decks',str(literal),'--extras',str(GEN/'audit_extra_seeds.txt'),'--out',str(out)];r=run(args,capture_output=True,text=True,timeout=310);row=json.loads(Path(str(out)+'.json').read_bytes());rows.append(row);print(r.stdout,flush=True)
        if row['expired']:break
    save('DECK_ALIAS_AUDIT.json',dict(utc=utc(),controls=controls,rows=rows,declared_streams=len(streams),completed_streams=len(rows),all_complete=len(rows)==len(streams) and all(not r['expired'] for r in rows),literal_decks=[name for name,_ in decks],literal_file=pin(literal),seed_initial_decks_checked=sum(r['completed_seeds'] for r in rows),exact_literal_deck_matches=sum(r['literal_deck_matches'] for r in rows),target_cipher_trials=0,new_target_coverage_credit=0,scope='Every cheap seed union covers the XGAK subset; initial deck generation is identical across downstream recipe/alphabet/read/frame settings. Whole83-card equality is tested, bucketed by first card. Published historical source/receipts are unchanged.'))
    print('deck alias audit finished',len(rows),'streams; matches',sum(r['literal_deck_matches'] for r in rows),flush=True)
def seeded_class_controls():
    guard();pairs=[[0,0],[53296,16960]]+json.loads((OUT/'WIKI_COORDINATES.json').read_bytes())['pairs'];streams=[(k,0,0) for k in range(7)]+[(5,x,y) for x,y in pairs if x or y];assert len(streams)==17
    rows=[];large=[];rng=random.Random(202610242032)
    for k,x,y in streams:
        for frame in [0,1]:
            name=f'class_cal_k{k}_x{x}_y{y}_frame{frame}';run([str(GEN/'sweep_seeded_classes.exe'),'calibrate','--kind',str(k),'--x',str(x),'--y',str(y),'--partition','4','--frame',str(frame),'--out',str(GEN/name),'--seconds','120'],capture_output=True,text=True,timeout=130);r=json.loads((GEN/(name+'.json')).read_bytes());assert r['planted_seed_recovered']==r['fixtures'] and not r['capped_fixtures'];r.update(x=x,y=y,frame=frame);rows.append(r)
        seed=rng.randrange(2**24);key=oracle_key(k,seed,0,1,30,x,y,seed_classes=True);pts=[[rng.randrange(30) for _ in range(n)] for n in [83,87,102,86,121,108,103,104,98]]
        for j in [1,2]:pts[j][:9]=pts[0][:9]
        for j in [7,8]:pts[j][:5]=pts[6][:5]
        wires=[oracle_encode(key,pt) for pt in pts];frame=f'control_seededclass_k{k}_x{x}_y{y}';lines=['9']
        for j,w in enumerate(wires):lines.append(f'{len(w)} {24 if j in [0,1,2] else 20 if j in [6,7,8] else 0} '+' '.join(map(str,w)))
        (GEN/f'packet_{frame}.txt').write_text('\n'.join(lines)+'\n',encoding='ascii');r=job(k,1,A=30,partition=4,frame=frame,hi=2**24,x=x,y=y,seeded_classes=True)
        hits=[json.loads(line) for line in (GEN/(r['tag']+'.hits.jsonl')).read_text().splitlines()];true=[h for h in hits if h['seed']==seed];assert len(true)==1
        for pt,w,o in zip(pts,wires,true[0]['outputs']):assert not o['cap'] and o['matched']==len(w) and o['text']==pt and oracle_encode(key,o['text'])==w
        large.append(dict(kind=k,x=x,y=y,seed=seed,found=True,full_physical_reencryptions=9,other_seed_hits=len(hits)-1,seconds=r['seconds']))
    save('CALIBRATION_SEEDED_CLASSES.json',dict(utc=utc(),rows=rows,full_range_controls=large,recipe='Initial deck,3 class permutations,read-position permutation, then one bounded RNG draw in0..2 per letter in alphabet order. No balancing or target fit. Both actual prefix/length layouts; full-range independent Python physical controls precede release.',scope='Additional constructor within requested shared-class recipe. Standard shuffles for seven APIs and all ten recorded coordinate pairs; seeded assignments for off-by-one shuffle variants are outside this menu.'))
    print('seeded class controls PASS',sum(r['fixtures'] for r in rows),'small,',len(large),'full range',flush=True)
def seeded_class_plan():
    guard();cal=json.loads((OUT/'CALIBRATION_SEEDED_CLASSES.json').read_bytes());assert len(cal['full_range_controls'])==17 and all(r['found'] for r in cal['full_range_controls']);old=json.loads((GEN/'ALL_PLAN.json').read_bytes());new=[]
    for k,x,y in [(r['kind'],r['x'],r['y']) for r in cal['full_range_controls']]:
        for A in [27,30]:
            for frame in ['body16','carry1']:
                for mode in ['range','common','source_world']:
                    new.append(dict(k=k,v=0,x=x,y=y,fam=1,A=A,timing=0,partition=4,frame=frame,lo=0,hi=2**24,seconds=600,extra=mode!='range',seedset='source_world' if mode=='source_world' else 'common',seeded_classes=True))
    save('generated/FINAL_PLAN.json',dict(utc=utc(),streams=50,jobs=old['jobs']+new,additional_jobs=new));save('SEEDED_CLASS_PLAN.json',dict(utc=utc(),additional_cells=68,additional_jobs=len(new),total_jobs=len(old['jobs'])+len(new),recipe='RNG-generated letter-to-class assignments after read positions;17 standard API/coordinate streams,EN27/FI30,both frames,full0..2^24 range and both supplement seed sets.',source_change='Only a new partition==4 branch; previous0..3 constructors and frozen active binaries are unchanged.',all_plan=pin(GEN/'FINAL_PLAN.json')))
    print('seeded class plan',len(new),'jobs',flush=True)
def seeded_class_batch():
    guard();p=json.loads((GEN/'FINAL_PLAN.json').read_bytes());rows=[];ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    try:
        for j in p['additional_jobs']:
            guard()
            if (DEADLINE-datetime.now(timezone.utc)).total_seconds()<1800:break
            r=job(**j);rows.append(r)
            if r['expired']:raise TimeoutError('seeded-class native cap')
    finally:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000);save('generated/SEEDED_CLASS_BATCH_full.json',dict(utc=utc(),rows=rows,planned=len(p['additional_jobs'])));save('SEEDED_CLASS_BATCH.json',dict(utc=utc(),completed=len(rows),planned=len(p['additional_jobs'])))
def repository_checks():
    guard();rows=[];logs=[]
    commands=[[sys.executable,'-X','utf8','scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],[sys.executable,'-m','py_compile','scripts/rng_seeded_decks_20261024.py'],['git','diff','--check']]
    for cmd in commands:
        guard();start=utc();r=run(cmd,capture_output=True,text=True,timeout=120);rows.append(dict(command=cmd,start=start,finish=utc(),exit_code=r.returncode));logs.append('COMMAND '+repr(cmd)+'\n'+r.stdout+r.stderr);print('PASS',repr(cmd),flush=True)
    p=GEN/'repository_checks.log';p.write_text('\n'.join(logs),encoding='utf8');save('CHECKS.json',dict(utc=utc(),commands=rows,log=pin(p),staged_checks='After staging, run git diff --cached --check and python scripts/check_artifact_budget.py. No budget PASS is inferred before those commands execute.',scope='Required repository/documentation checks only; no unrelated experiment suite or private input.'))
def partial_docs():
    guard();s=json.loads((OUT/'SUMMARY.json').read_bytes());v=json.loads((OUT/'VERIFICATION.json').read_bytes());fmt=lambda n:f'{n:,}';f=s['families'];assert not s['all_planned_ranges_complete'] and s['opening_survivors']==0
    timing=dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),closeout_utc=utc(),wall_limit_met=False,sleep_utc='2026-10-24T21:11:26.1159131Z',wake_utc='2026-10-24T23:34:49.9463459Z',sleep_seconds=8603.8304328,sleep_reason='Application API, Windows Kernel-Power event42',requesting_application='UNIDENTIFIED',late_packet_seeds_excluded=5104,policy='Research is stopped; no unfinished search or cap replay is restarted. Only receipt accounting, documentation, required repository checks, manifests and commit/push are permitted after expiry. Original START/DEADLINE are unchanged. Metadata-only CLOSEOUT stage whitelist is explicit in the driver.')
    save('TIMING_AUDIT.json',timing)
    p=ROOT/'notes/RNG_SEEDED_DECKS_20261024.md';text=p.read_text(encoding='utf8');old='Run in progress. The completed seed settings have produced no confirmed opening survivor. Final coverage, ambiguity replays and verification will be inserted after the batch closes; this draft does not claim completion.'
    lead=f'**No readable Finnish or English appeared; this is an incomplete run, not a complete negative.** In-window receipts cover **{fmt(s["seed_setting_executions"])} seed-setting executions** / **{fmt(s["seed_bank_settings"])} declared seed/bank settings**. There are **zero confirmed all-six opening survivors**, **{s["final_caps"]} unresolved seed/bank cases** and **{s["complete_cells"]}/{s["planned_cells"]} complete cells**. The four-hour wall limit was missed during a recorded system-sleep interval; research is stopped and was not restarted on resume.'
    assert old in text;text=text.replace(old,lead)
    text=text.replace('give **41 streams**.','give **41 initial streams**. Nine further default-shuffle Noita streams cover all recorded wiki coordinate pairs, giving **50 declared streams**. Their world seed1249563923 is a separate one-seed supplement in every cell. The existing common seed files remain frozen. Full coordinate ranges at the original Binoculars pair53296,16960 were not reached for most recipes; its seeded-class assignment and source-world single-seed settings were completed. [Wiki coordinates](../results/rng_seeded_decks_20261024/WIKI_COORDINATES.json), [supplement plan](../results/rng_seeded_decks_20261024/SUPPLEMENT_PLAN.json).')
    marker='Final counters, rates, cap disposition, full-range calibration, reading scope and check receipts will be inserted here after all native jobs close. No completed result is inferred from a planned seed count.'
    lines=[f'**Only1,891 of2,268 cells have complete declared ranges and supplements.** A complete XGAK cell has **1,053,681 distinct numeric seeds** (`[0,2^20)` plus5,105 extras); a complete cheaper cell has **16,781,001** (`[0,2^24)` plus3,785 extras).376 cells have only their separately tested source-world seed; one independent-permutation XGAK cell has its numeric interval and source-world seed but its5,104 common extras completed after the deadline and receive no in-window credit. The final memorable union has7,742 numbers, with overlaps skipped per cell. No unvisited range is inferred complete from an intended count.', '', '| Recipe | Complete/planned cells | In-window seed executions | Seed/bank settings | Native range seeds/s, median (min..max) |', '| --- | ---: | ---: | ---: | --- |']
    info={'0':('Distinct-site XGAK',332,400),'4':('Independent-permutation XGAK',329,400),'1':('Shared-class, fixed/seeded assignments',732,868),'2':('In-faro cut-conjugate',332,400),'3':('All2,359 magician banks',166,200)}
    for i in ['0','4','1','2','3']:
        name,done,total=info[i];a=f[i];lines.append(f'| {name} | {done}/{total} | {fmt(a["seed_setting_executions"])} | {fmt(a["seed_bank_settings"])} | {a["range_seed_rate_median"]:,.0f} ({a["range_seed_rate_min"]:,.0f}..{a["range_seed_rate_max"]:,.0f}) |')
    lines+=['', 'Native rates use sixteen threads and exclude process/index loading; concurrent work changes the observed range. Magician initial decks are shared across the2,359-bank sieve. Counts are declared seed/rule combinations, not distinct effective keys or nine-message full decodes.', '', f'The original path filter capped on **{s["initial_caps"]} seed/bank trials**. **{s["review_jobs"]} exact-state replay jobs** resolve1,713 negatively; **113 remain UNKNOWN**, not zero. Replays execute{fmt(s["review_seed_reexecutions"])} seed/settings and receive no new coverage credit. Later primary jobs use the calibrated state-merging fallback directly ({v["merged_primary_fallback_events"]} events). No retry after the deadline is authorized.', '', 'The original main batch finished2,856/3,608 job receipts, but its final5,104-seed receipt completed after expiry and is conservatively excluded. The752 unstarted original jobs, plus that late packet, remain uncredited. The additional coordinate/source-world batch completed2,992/2,992 jobs and the seeded-class batch204/204, all before the sleep interval. The unfinished main cells include the tail of LuaJIT removal sampling, the remaining Noita/current-MSVC removal streams, the older MSVC descending MT shuffle and most full-range Binoculars-coordinate streams. [Exact cell coverage](../results/rng_seeded_decks_20261024/CELLS.json), [execution tables](../results/rng_seeded_decks_20261024/TRIALS_INDEX.json).', '', 'A natural additional shared-class constructor draws each letter\'s class0..2 from the same RNG after generating read positions. Its68 cells over17 standard API/coordinate streams are complete.408 small-domain plants and17 independent full-range plants pass before release. Across the original85 and these17 full-range controls, **all102 planted seeds are found and918 physical message re-encryptions pass**. Seeds need not be unique; those outcomes are retention/re-encryption, not original-key-gate success. The wiki-coordinate controls separately retain87,084 plants. [Seeded-class controls](../results/rng_seeded_decks_20261024/CALIBRATION_SEEDED_CLASSES.json), [plan](../results/rng_seeded_decks_20261024/SEEDED_CLASS_PLAN.json), [coordinate controls](../results/rng_seeded_decks_20261024/CALIBRATION_WIKI.json), [full-range controls](../results/rng_seeded_decks_20261024/CALIBRATION_LARGE_RANGES.json), [coordinate full-range controls](../results/rng_seeded_decks_20261024/CALIBRATION_LARGE_COORDINATES.json).', '', 'No completed opening-filter execution yields a confirmed survivor. Therefore there are **zero saved full target outputs, zero target scoring candidates and zero manual plaintext reading items**. The113 unresolved opening cases could still be survivors and remain outside the negative. The successful synthetic packets are excluded from Eye totals. [Scoring/reading scope](../results/rng_seeded_decks_20261024/SURVIVORS.json).', '', '### Wall-clock overrun', '', 'Windows records sleep from **21:11:26.1159131 to23:34:49.9463459 UTC** (8,603.830 seconds, about2h23m24s), with **Application API** as the rendered sleep reason. The requesting application is unidentified. Temporary idle-sleep inhibition was active; persistent power settings were not changed. The guard cannot run during forced sleep. On resume, the original main/review guards reject further releases and the idle guard restores its request. One already-released packet finishes outside the deadline; it receives no in-window credit. **The four-hour wall-clock requirement was missed.** No deadline was extended and no unfinished cipher search was restarted; only metadata/documentation/checks/commit closeout follows. Future work needs an absolute-UTC/suspend preflight, including checks inside native startup/chunks and after process return. [Timing audit](../results/rng_seeded_decks_20261024/TIMING_AUDIT.json), [bounded OS events](../results/rng_seeded_decks_20261024/TIMING_OS_EVENTS.json), [quarantined packet](../results/rng_seeded_decks_20261024/LATE_PACKETS.json).', '', '[Partial summary](../results/rng_seeded_decks_20261024/SUMMARY.json), [independent accounting/source verification](../results/rng_seeded_decks_20261024/VERIFICATION.json), [regeneration](../results/rng_seeded_decks_20261024/REPRODUCTION.json) and [generated hashes](../results/rng_seeded_decks_20261024/MANIFEST.json) preserve complete and incomplete scopes. Existing receipt bytes remain unchanged. The metadata-only closeout whitelist cannot release a key-search stage.']
    assert marker in text;text=text.replace(marker,'\n'.join(lines));text=text.replace('The single proposed next agent-only task is **test per-letter RNG reseeding with a shared numeric base seed and character-code/index offsets**, using planted recovery controls. It changes the key-expansion schedule rather than extending this run\'s seed range.','The single proposed next agent-only task is **resume only the unfinished frozen RNG menu after an absolute-UTC/suspend deadline preflight**, preserving the113 UNKNOWN cases and existing receipts.');p.write_text(text,encoding='utf8',newline='\n')
    next_task='Resume only the unfinished frozen RNG menu after an absolute-UTC/suspend deadline preflight.'
    header=f'''# Closed partial: RNG-seeded decks, October24,2026.

Owner/orchestrator-authorized four-hour Tier1. Start18:34:21 UTC; hard
deadline22:34:21 UTC. The wall limit was missed: Windows records an Application
API sleep21:11:26..23:34:49 UTC; requester unidentified. Guarded work stops on
resume; no unfinished search or cap replay is restarted. One late5,104-seed
packet is excluded. Metadata/documentation/checks/commit closeout only follows.
In-window receipts cover{fmt(s['seed_setting_executions'])} seed-setting executions /
{fmt(s['seed_bank_settings'])} declared seed/bank settings. Only1,891/2,268 cells
have complete ranges;0 confirmed opening survivors/full target outputs,113
opening cases remain UNKNOWN. Complete XGAK/cheap cells have1,053,681/16,781,001
numeric seeds. All102 independent full-range plants pass918 re-encryptions.
The50-stream initial-deck audit finds0 matches to18 historical literal decks.
Exact ranges/rates, corrections and timing are in notes/RNG_SEEDED_DECKS_20261024.md.
No unconstrained key fit or original-key gate credit/change occurred. Historical
sources/receipts remain unchanged; new programs/bulk/source versions stay ignored
with hashes. No private fixture, historical answer, game process, Steam login,
login-dependent download, contact or external post occurred. Stop after required
documentation/map checks, artifact budget, commit and push.
Single proposed next agent-only task: {next_task}
It requires new owner/orchestrator direction; do not restart here. Contact remains
ruled out and sparse width-one remains retired.

'''
    p=ROOT/'AGENTS.md';p.write_text(header+p.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    daily=f'''On October24,2026, we searched small numeric seeds for random number generators that construct changing card decks.
Completed receipts cover21,338,163,324 seed and recipe settings without a confirmed opening survivor or readable puzzle text.
Only1,891 of2,268 cells have complete ranges, and113 unresolved cases remain unknown.
An application-requested system sleep overran the four-hour wall limit, so unfinished research was stopped and a late packet was excluded.
The next proposed task checks suspend-safe deadlines before resuming only the unfinished frozen menu under new owner direction.

## RNG-seeded decks - October24 partial closeout

Owner/orchestrator-authorized Tier1; start **18:34:21 UTC**, deadline **22:34:21 UTC**. **UNCLEAR for unvisited/capped settings; no readable result in completed work.** [Report](RNG_SEEDED_DECKS_20261024.md), [summary](../results/rng_seeded_decks_20261024/SUMMARY.json), [tables](../results/rng_seeded_decks_20261024/TRIALS_INDEX.json), [timing](../results/rng_seeded_decks_20261024/TIMING_AUDIT.json), [verification](../results/rng_seeded_decks_20261024/VERIFICATION.json). One worker; compiled loops; no free key fitting/gate credit.

| Tier1 hypothesis | Expected observation/test | Result and numerical line |
| --- | --- | --- |
| Numeric seeds build XGAK letter permutations. | Both expansions,EN27/FI30,top timings,body/header frames; full1,053,681-seed complete cells. | **NOTHING in executed settings/UNCLEAR unvisited:** {fmt(f['0']['seed_setting_executions']+f['4']['seed_setting_executions'])} seed/settings;0 confirmed openings. |
| Three seeded class shuffles encode the letters. | Four fixed assignments plus seeded assignment in17 standard streams; distinct seeded read sites. | **NOTHING executed/UNCLEAR unvisited:** {fmt(f['1']['seed_setting_executions'])} seed/settings;0 openings. |
| Seeded in-faro cut depths select letters. | Common seeded deck/cut bank,both alphabets/top timings/frames. | **NOTHING executed/UNCLEAR unvisited:** {fmt(f['2']['seed_setting_executions'])} seed/settings;0 openings. |
| Magician procedures use a seeded initial deck. | All70 declarations/2,359 unique banks; full16,781,001-seed complete cells. | **UNCLEAR:** {fmt(f['3']['seed_bank_settings'])} seed/bank settings;0 confirmed openings,113 unresolved cases. |
| The finite seed pipeline can recover its own hypotheses. | Published vectors,independent index tests,all-bank plants and102 full-range independent controls. | **Capability PASS:**102 planted seeds found,918 physical re-encryptions; no Eye signal or gate credit. |

Numerical line: **21,338,163,324 seed executions;6,589,891,902,924 seed/bank settings;1,891/2,268 complete cells;1,826 initial caps/113 UNKNOWN;0 confirmed openings/full target outputs/readings;0 free fits/gate credit**.

The prospective control geometry correction remains explicitly supplementary. Replays earn no extra coverage; native constructor/state and historical source checks pass. The Application API sleep lasts about2h23m24s, and the four-hour wall requirement was missed despite idle inhibition. One5,104-seed packet is quarantined; no research restarts after expiry. No private fixture, historical answer, game process, Steam login, login-dependent download, contact or external post occurred. Historical sources/receipts stay unchanged; generated bulk is ignored and hashed. Sparse width-one remains retired.

Single proposed next agent-only task: **{next_task}** It requires new direction; do not start it here. Finish required checks, artifact budget, commit/push and stop.

## Previous daily summary: developer save passphrases

'''
    # Keep the mandatory five-sentence summary normally spaced for non-specialists.
    daily=daily.replace('October24,2026','October 24, 2026').replace('cover21,','cover 21,').replace('Only1,891','Only 1,891').replace('and113','and 113')
    p=ROOT/'notes/IDEAS.md';p.write_text(daily+p.read_text(encoding='utf8'),encoding='utf8',newline='\n')
    p=ROOT/'README.md';old=p.read_text(encoding='utf8');prefix='# Noita Eye Messages\n\n';assert old.startswith(prefix)
    p.write_text(prefix+'''**Unsolved; the October24 RNG-seeded deck run is closed partially.** The [report](notes/RNG_SEEDED_DECKS_20261024.md) records21.34billion in-window seed/settings with0 confirmed opening survivors,113 unresolved cases and1,891/2,268 complete cells. Complete XGAK/cheap cells cover1,053,681/16,781,001 numeric seeds;102 independent full-range plants pass918 re-encryptions. An Application API system sleep overran the four-hour wall limit; the late packet is excluded and no search is restarted. The original-key gate is unchanged. Next proposed task: certify suspend-safe UTC deadlines before resuming only the unfinished frozen menu, after new direction.

## Earlier October24 developer save passphrases

'''+old[len(prefix):],encoding='utf8',newline='\n')
    print('partial report, timing audit, AGENTS, five-sentence summary and README updated',flush=True)
def language_models():
    guard();m=load_project('tier1_game_autokey_language_inspection');models={};rows=[]
    for lang,(path,size,sha,start) in m.CORPORA.items():
        p=ROOT/path;b=p.read_bytes();assert len(b)==size and hashlib.sha256(b).hexdigest()==sha
        model=m.train(m.corpus_body(b.decode('utf8')));models[lang]=model;rows.append(pin(p))
    (GEN/'language_models.json').write_text(json.dumps(models),encoding='utf8')
    # Use the already frozen score implementation, with no target-selected thresholds.
    rng=random.Random(202610241900);tests=[]
    for lang in ['EN','FI']:
        p=ROOT/m.CORPORA[lang][0];body=m.corpus_body(p.read_text(encoding='utf8'));fold=unicodedata.normalize('NFC',body).casefold();norm=re.sub(' +',' ',''.join(c if c in m.ALPHABET else ' ' for c in fold)).strip();text=norm[1000:2000]
        ordered=[models['FI'],models['EN']];index=['FI','EN'].index(lang)
        own=m.score_codes(m.codes_from_text(text),ordered)[0][index];decoys=[m.score_codes(m.codes_from_text(''.join(rng.choice(m.ALPHABET) for _ in text)),ordered)[0][index] for _ in range(32)]
        assert own>max(decoys);tests.append(dict(language=lang,public_text_score=own,max_uniform_decoy=max(decoys),decoys=32,pass_=True))
    save('LANGUAGE_MODELS.json',dict(utc=utc(),sources=rows,model=pin(GEN/'language_models.json'),tests=tests,rule=m.METHOD['score'],scope='Frozen historical add-one bigram/trigram scoring rule and corpora. Scores only rank opening survivors; no readability threshold fitted. Public-source sanity is not held-out language identification.'))
    print('language model controls PASS',flush=True)
def main():
    global CLOSEOUT
    ap=argparse.ArgumentParser();ap.add_argument('stage');args=ap.parse_args()
    CLOSEOUT=args.stage in {'status','collect','score','verify','finalize_docs','partial_docs','manifest','checks'}
    if args.stage=='partial_docs':
        partial_docs();return
    {'init':init,'fetch':fetch,'compile':compile_cpp,'vectors':vector_checks,'material':material,'calibrate':calibration,'protocol':protocol,'benchmark':benchmark,'index':index_stage,'coordinate':coordinate_controls,'plan':make_plan,'batch':batch,'compile_review':lambda:compile_cpp(True),'calibrate_review':review_calibration,'review_one':review_one,'review_pending':review_pending,'index_check':independent_index,'models':language_models,'geometry_calibrate':actual_geometry_calibration,'large_calibrate':large_range_controls,'collect':collect,'score':score_survivors,'wiki_inventory':wiki_coordinate_inventory,'wiki_controls':wiki_controls,'supplement_plan':supplement_plan,'supplement_batch':supplement_batch,'large_wiki_calibrate':lambda:large_range_controls(True),'verify':verify_final,'finalize_docs':finalize_docs,'manifest':manifest,'aliases':alias_metadata,'status':status,'idle_guard':idle_guard,'deck_audit':deck_alias_audit,'compile_seeded_classes':lambda:compile_cpp(True,True),'class_controls':seeded_class_controls,'class_plan':seeded_class_plan,'class_batch':seeded_class_batch,'checks':repository_checks}[args.stage]()
if __name__=='__main__':main()
