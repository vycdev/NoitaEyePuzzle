print('778_SETUP_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,subprocess,json,hashlib,datetime,os
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,z):(D/n).write_text(json.dumps(z,sort_keys=True,indent=2)+'\n')
save('START.json',dict(start_utc='2026-10-31T16:35:56+00:00',deadline_utc='2026-10-31T20:35:56+00:00',delivery_start_latest='2026-10-31T20:10:56+00:00',namespace=778000000,workers=2))
save('INDEPENDENT_DRAFT_SEAL.json',dict(before_opening_775_code=True,sha256={p.name:sha(p)for p in [D/'independent778.py',D/'independent778.cpp']},definitions_consulted=['772 note','759 note and source759','759 permitted751 discovery/algebra definitions','775 ARITHMETIC receipt (not code)'],scope_slip='During definition discovery, eye_map_source INPUT committed receipt was opened. It contains no raw Eye bodies and supplies no new values to this run. Runtime766 reconstructs fork pairs from a saved synthetic source; all Eye numeric targets use the three permitted receipts. No raw Eye/private input was read.'))
paths=[]
for folder,names in [('map_corner_redteam_20261031',['run759.py','source759.py','stages759.py','core759.cpp','keys759.cjs']),('clean_class_corner_20261031',['base766.py','cohort766.py']),('floor_multiplicity_20261031',['common770.py','reduce770.py']),('delay_window_text_20261031',['base772.py','source772.py','reduce772.py']),('fair_back_text_20261031',['base775.py','reduce775.py','stages775.py','validate775.py','pre775.py']),('solver_portfolio_eye_20261031',['watch765.cpp']),('key_selected_return_20261031',['boot754.py'])]:paths.extend(ROOT/'results'/folder/n for n in names)
save('PINS.json',{str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size)for p in paths})
src=(ROOT/'results/solver_portfolio_eye_20261031/watch765.cpp').read_text().replace('results/solver_portfolio_eye_20261031/','results/dial_fair_bx_20261031/').replace('765_NATIVE','778_NATIVE').replace('765_BOOT','778_BOOT')
start=src.index('rusage_info_v0 ri{};');end=src.index('if(!result&&cpu<1)',start)
src=src[:start]+'double cpu=0;ifstream cpuin(D+"generated/"+tag+".cpu");cpuin>>cpu;int result=cpuin.fail()?1:0;'+src[end:]
needle='import sys,runpy;sys.argv='
heart="import sys,runpy,os,time,signal;cpu_path='results/dial_fair_bx_20261031/generated/"+'"+tag+"'+".cpu';exec(\\\"def heartbeat(signum=None, frame=None):\\\\n with open(cpu_path,'w') as f: f.write(str(time.process_time()))\\\");heartbeat();signal.signal(signal.SIGALRM,heartbeat);signal.setitimer(signal.ITIMER_REAL,10,10);sys.argv="
assert needle in src;src=src.replace(needle,heart)
(D/'watch778.cpp').write_text(src)
for cmd in [['clang++','-O2','-std=c++17',str(D/'watch778.cpp'),'-o',str(G/'watch778')],['clang++','-O3','-std=c++17','-dynamiclib',str(D/'independent778.cpp'),'-o',str(G/'independent778.dylib')]]:
 subprocess.run(cmd,check=True,env=os.environ)
save('SETUP.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),watch=sha(D/'watch778.cpp'),child_cpu_source='child time.process_time heartbeat; no ps/process enumeration',compiler_processes=1))
