"""Optional exact full rematerialization in an empty owned generated subdirectory.
Not run as another study; executed validation replays are validate752/rebuild_extra752.
"""
import os,sys,pathlib,datetime,shutil,subprocess,json
sys.dont_write_bytecode=True
HERE=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import core752 as C
out=HERE/'generated/full_replay'
if out.exists():raise SystemExit('Use a new empty outputdirectory; preserve prior bulk.')
out.mkdir(parents=True);(out/'generated/tmp').mkdir(parents=True);(out/'generated/cache').mkdir()
for p in list(HERE.glob('*752.py'))+list(HERE.glob('*752.cpp'))+[HERE/'PROTOCOL.json',HERE/'POWER_RATE_AMENDMENT.json']:shutil.copy2(p,out/p.name)
C.P=out;C.G=out/'generated';C.START=datetime.datetime.now(datetime.timezone.utc);C.DEADLINE=C.START.timestamp()+12600;C.RESEARCH_END=C.DEADLINE-1500
os.environ.update(TMPDIR=str(C.G/'tmp'),XDG_CACHE_HOME=str(C.G/'cache'))
# All subsequent owned modules import rebound output paths and clock, retaining
# original ROOT/O and the authenticated750/747 implementation and corpus roots.
for name in ('closure','filter'):subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(out/(name+'752.cpp')),'-o',str(C.G/(name+'752.dylib'))],check=True)
import precheck752;precheck752.precheck()
import control_supplement752;control_supplement752.supplement()
import label_controls752
import native752;import site752
#128 arithmetic controls use exact same seeded fixture law as native752 main.
checks=[]
for z in range(128):
 r=site752.seed('native',z);ss=[(i,j,t)for i,j in C.Geo.PAIRS for t in range(C.fork(i,j)+1,min(C.L[i],C.L[j]))if r.random()<.02];es=C.ES if z%2 else C.ES[::2];assert native752.fast(ss,es)==site752.closure_stats(ss,es);checks.append(C.objsha(native752.fast(ss,es)))
C.save('NATIVE_CLOSURE_CONTROL.json',dict(status='PASS',cases=128,tests_hash=C.objsha(checks),source_sha256=C.sha(out/'closure752.cpp')))
old=site752.closure_stats;site752.closure_stats=lambda sites,es=C.ES,detail=False:old(sites,es,detail)if detail else native752.fast(sites,es);site752.primary=lambda sites,es:native752.fast(sites,es)['MERGES'];site752.site_stage()
import main752
main752.pilot()
C.save('PRE_MAIN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code={p.name:C.sha(p)for p in out.glob('*752.py')},protocol_sha256=C.sha(out/'PROTOCOL.json')))
main752.main()
import place_fast752;place_fast752.control();place_fast752.main()
import descriptive752;descriptive752.stage5()
import finalize_state752;finalize_state752.main()
import validate752;validate752.validation()
import rebuild_extra752;rebuild_extra752.extra()
scientific=['SITE_STRUCTURE.json','PILOT_TABLES.json','POWER.json','MAIN_TABLES.json','PLACEMENT_TABLES.json','PLACEMENT_GEOMETRY.json','PLACEMENT_RESULT.json','FRAME_SPLIT.json','RETENTION.json','FAILURE_ATTRIBUTION.json']
comparisons={n:C.objsha(C.load(out/n))==C.objsha(C.load(HERE/n))for n in scientific};C.save('FULL_REPLAY_COMPARISON.json',dict(status='PASS'if all(comparisons.values())else'DIFFERENT',tables=comparisons));print(json.dumps(comparisons),flush=True)
