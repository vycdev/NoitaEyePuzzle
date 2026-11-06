"""Pure read-only1140historical adapters; new bulk/binaries only under m96."""
from m96_1141_common import *
import ctypes as C
M95=ROOT.with_name('NoitaEyePuzzle')
def module(path):
    ns=dict(globals(),__name__='m96_1141_readonly_definition');nodes=[n for n in ast.parse(Path(path).read_text()).body if not isinstance(n,(ast.Import,ast.ImportFrom))]
    nodes=[n for n in nodes if not(isinstance(n,ast.For) and any(isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='setattr' for x in ast.walk(n)))]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns);return ns
OLD=module(ROOT/'scripts/cy1135_models.py')
ext=ast.parse((ROOT/'scripts/cy1135_round2_models.py').read_text());exec(compile(ast.Module(body=[n for n in ext.body if not isinstance(n,(ast.Import,ast.ImportFrom,ast.For))],type_ignores=[]),'round2','exec'),OLD)
NEW=module(M95/'scripts/m95_1137_models.py')
# This one1130definition is a pinned transitive dependency of COUNT1140.
# No1130output, recovery run, other-lane current task or Eye cache is opened.
RJMOD=module(ROOT/'scripts/rj1130_models.py');GRAM=module(ROOT/'scripts/cy1135_grammar.py')
MODELS=OLD['MODELS']+OLD['ROUND2'];NEW_MODELS=NEW['MODELS']+NEW['ROUND2']
def arr(x):return (C.c_int*len(x))(*x)
defs(ROOT/'scripts/rc1140_engine.py',{'spec','hist'},globals())
def validate():
    global LIB
    from m96_1141_countgate import summary
    clock('stage1_validation_before')
    src=ROOT/'scripts/m96_1141_count_native.cpp';src.write_text((ROOT/'scripts/rc1140_native.cpp').read_text())
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(G/'count_native.dylib')],check=True)
    LIB=C.CDLL(str(G/'count_native.dylib'));LIB.rc_hist.argtypes=[C.c_int]*5+[C.c_void_p]*4+[C.c_int]+[C.c_void_p]*2
    prior=read(ROOT/'results/redcount_1140_20261106/COUNT1140.json')['classes'];rows=[]
    for j,cls in enumerate(['1130','FINITE','DECK','1137']):
        choices=([m for m in RJMOD['MODELS'] if m!='PREFIX_FOLD'] if cls=='1130' else list(range(1,151)) if cls in ['FINITE','DECK'] else ['PAIR_INVOLUTION','EUCLID_READER','CONTEXT_SLOPE','COCHAIN_POLY','COCHAIN_TRIANGLE','LAG_DIFFERENCE','RUN_EDGE'])
        deaths=[];reaches=set();records=[]
        for i in range(64):
            seed=1141200000+64*j+i;rr=random.Random(seed);packet=[rr.randrange(83) for _ in range(49)];model=choices[i%len(choices)];r=hist(cls,model,packet);deaths.append(r['first_death']);reaches.add(tuple(r['reach']));records.append(dict(seed=seed,model=model,first_death=r['first_death']))
        s=summary(deaths);band=prior[cls]['random']['band95'];inside=band[0]<=s['mean']<=band[1];assert inside and reaches=={(27,27)},(cls,s,band,reaches)
        N=6806 if cls in ['FINITE','DECK'] else 27224
        rows.append(dict(cls=cls,paid_keys=N,exact_reach=27,formula_one_expected_horizon=math.log(N)/math.log(83/27),fresh=s,prior_empirical_band=band,mean_within_prior_band=inside,records=records))
    write(R/'COUNTGATE_VALIDATION1141.json',dict(status='PASS',classes=rows,seeded_uniform_strings=256,Eye_payload_reads=0,scope='Fresh64stringsperclass; fresh mean lies inside1140empirical individual-horizon band. This is a replication check, not equality of estimates or a simultaneous statistical test.',transitive_definition=pin(ROOT/'scripts/rj1130_models.py')))
    clock('stage1_complete',validation='4_of4classes',uniform=256)
    checkpoint('stage1 reusable COUNTGATE and four-class synthetic validation')
if __name__=='__main__':validate()
