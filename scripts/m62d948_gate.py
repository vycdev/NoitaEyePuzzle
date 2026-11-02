"""Fresh fixed-domain D1/D2/D4 gates; no target access."""
from m62d948_campaign import *
from m62d948_source import fetch
import subprocess,shutil
MODELS=['D1','D2','D4'];BIDS=[1023,1024,1025,1026]
def prepare():
 checkpoint('stage1_freeze_before_generation');pins={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'results/marathon62_20261102/PROPOSALS.json']+list((ROOT/'scripts').glob('m62_*'))}
 write(R/'PINS945.json',dict(files=pins,proposals=read(ROOT/'results/marathon62_20261102/PROPOSALS.json')))
 t0=time.monotonic()
 for bid in [11,84]:
  shutil.copyfile(ROOT/f'results/marathon62_20261102/generated/books/text{bid}.txt',G/f'books/text{bid}.txt')
 shutil.copyfile(ROOT/'results/marathon62_20261102/generated/lm27.npy',G/'lm27.npy')
 for name,sources in [('census945.dylib',['m62d948_native.cpp']),('null904.dylib',['m62d948_null_kernel.cpp','m62d948_null_detect.cpp'])]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib']+[str(ROOT/'scripts'/s) for s in sources]+['-o',str(G/name)],check=True)
 charge('compile_and_copy',time.monotonic()-t0)
 # Download public sources only after binding source IDs; never target data.
 prior=read(ROOT/'results/marathon62_20261102/SOURCES.json');excluded=set(prior['excludes_934_943'])|{x['book']for x in prior['rows']}
 assert not excluded.intersection(BIDS)
 fr=dict(kind='GATE',models=MODELS,count=4,books=BIDS,source_seed=948100000,key_seed=948110000,null_seed=948120000,seeds_offset='100*IDS.index(model)+i',model_and_solver_files=frozen_files(),binary_sha256=sha(G/'census945.dylib'),null_binary_sha256=sha(G/'null904.dylib'),lm_sha256=sha(G/'lm27.npy'),a27_v3_sha256=sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md'),key_domain=60507,budget='120 seconds/call;10000 legal candidate buffer;Stage1 total900 machine seconds including independent recounts and Eye calls',source='Unchanged945 final map-framed word windows,18 copied pairs and36 forks;freshPG1023/1024/1025/1026,disjoint from934-945 source receipts',null='Unchanged945 final gates:904/759 kernel,detector spans plus18planted synthetic spans and borders protected. Actual Eye nulls detector-only unchanged938/943.',solver='Unchanged945 model/full60507key census,A27v3 plus physical legality,T-only4gram descending,numeric key ties;independent full-domain direct reconstruction recount on every call',success='At least3/4 at>=98%(>=1007/1027),all residuals certified by exact reencryption under legal alternative keys;unique classes require exact;all4nulls no readable/admitted text;any cap fails;all24production outputs globally sealed before grading',before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/'GATE_FREEZE.json',fr)
 for m in MODELS:(R/f'GATE_M62_{m}_948.md').write_text('# Frozen '+m+' owner gate,step948\n\n'+json.dumps(fr,indent=2)+'\n')
 # Alias frozen contract names expected by the unchanged copied Eye finalizer.
 for m in MODELS:(R/f'GATE_M62_{m}.md').write_bytes((R/f'GATE_M62_{m}_948.md').read_bytes())
 t0=time.monotonic();sources=[fetch(bid)for bid in BIDS];charge('fetch_normalize',time.monotonic()-t0)
 write(R/'SOURCES.json',dict(rows=sources,excluded_ids=sorted(excluded),fresh=True))
 checkpoint('stage1_frozen')
def execute():
 fr=read(R/'GATE_FREEZE.json');plans=build('GATE',fr);output_all('GATE',plans);rows=grade('GATE',fr);checkpoint('stage1_gates_complete',outcomes={r['model']:r['label']for r in rows});run('stage1_gates');return rows
if __name__=='__main__':globals()[sys.argv[1]]()
