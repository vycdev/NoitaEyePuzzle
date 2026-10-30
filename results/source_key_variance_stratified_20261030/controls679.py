"""All controls and serialized final consumers, before excluded pilot/main."""
from run679 import *
import copy
import importlib.util
from unittest.mock import patch
import instruments679 as I
import matrix679 as M
import auditor679 as A

def expect_failure(call):
    try:call()
    except (AssertionError,KeyError,ValueError):return True
    raise AssertionError('fault was not detected')

def authenticate_fixtures():
    auth=load(ORIGIN/'results/r63_held_out_card_20261030/AUTHENTICATION.json')
    names=['results/action_strength_dose_v2_20261030/generated/confirmation/'+x for x in ('scores.jsonl','packets.jsonl')]
    pins=[]
    for name in names:
        r=next(x for x in auth['generated'] if x['path']==name)
        p=ORIGIN/name;b=p.read_bytes()
        assert len(b)==r['bytes'] and digest(b)==r['sha256']
        pins.append(r)
    # Deterministic fixture selection only, not a new scientific sample.
    selected={};expectations={}
    for r in rows(ORIGIN/names[0]):
        if r['id'] not in ARMS:continue
        kind=(r['language'],r['id'],bool(r['group_corner']))
        if kind not in selected:
            selected[kind]=(r['trial'],r['id']);expectations[r['trial'],r['id']]=r
    assert len(selected)==8
    wanted=set(selected.values());packets=[]
    for p in rows(ORIGIN/names[1]):
        if (p['trial'],p['id']) in wanted:packets.append(p)
    assert len(packets)==8
    save(F/'fixtures632.json',packets)
    save(F/'expectations632.json',list(expectations.values()))
    #669 exact completed diagnostics; if bulk is absent it can be regenerated
    # from its pinned probe/source/key seeds, into an owned mirror.
    rel='results/source_key_variance_20261030/generated/factory/legal_packets.json'
    p=ROOT/rel
    manifest=load(OLD/'GENERATED_MANIFEST.json')
    r=next(x for x in manifest['files'] if x['path']==rel)
    if p.exists():
        b=p.read_bytes();assert len(b)==r['bytes'] and digest(b)==r['sha256']
        q=json.loads(b)
        route='authenticated saved669'
    else:
        mirror=G/'diagnostic669';shutil.copytree(F,mirror)
        shutil.copyfile(OLD/'probe669.cjs',mirror/'probe669.cjs')
        shutil.copyfile(OLD/'PROTOCOL.json',mirror/'PLAN.json')
        e=env(mirror,669100000,669100000);e['NOITA_DATA_ROOT']=str(mirror/'public')
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(mirror/'probe669.cjs')],
                       check=True,cwd=ROOT,env=e,timeout=600)
        b=(mirror/'legal_packets.json').read_bytes()
        assert len(b)==r['bytes'] and digest(b)==r['sha256']
        q=json.loads(b);route='regenerated669 in empty owned mirror'
    assert len(q)==36
    save(F/'fixtures669.json',q)
    save(D/'FIXTURE_AUTHENTICATION.json',dict(status='PASS',pins=pins+[r],
        route669=route,fixture632_selected=[dict(language=k[0],arm=k[1],corner=k[2],trial=v[0]) for k,v in selected.items()],
        source_of_expectations='Authenticated completed632 score rows selected before own counter outcomes; physical669 expectations are exact saved source/ciphertext objects'))
    return packets,q,list(expectations.values())

def math_controls():
    e=[-1,-1,1,1];f=[-1]*16+[1]*16
    cases=[('source',[[x for y in f] for x in e],(1,0,0)),
           ('key',[[y for y in f] for x in e],(0,1,0)),
           ('interaction',[[x*y for y in f] for x in e],(0,0,1)),
           ('mixed',[[2*x+3*y+5*x*y for y in f] for x in e],(4,9,25)),
           ('constant',[[7 for y in f] for x in e],(0,0,0)),
           ('binary_source',[[(1+x)//2 for y in f] for x in e],(.25,0,0)),
           ('binary_key',[[(1+y)//2 for y in f] for x in e],(0,.25,0)),
           ('binary_checker',[[(1+x*y)//2 for y in f] for x in e],(0,0,.25))]
    tests=[]
    for name,a,expected in cases:
        b=M.decompose(a,exact=True);c=M.decompose(a,exact=True,independent=True)
        assert b==c
        assert tuple(b[k] for k in M.COMP[1:])==expected
        assert b['total']==sum(expected)
        if name=='constant':assert all(x is None for x in b['fractions'].values())
        tests.append(dict(name=name,expected=list(expected),actual=b))
    # Nonzero decimal/rational constants exercise the floating bootstrap and
    # sensitivity route, separately from exact original-matrix arithmetic.
    for value in (.1,1/7):
        a=[[value]*32 for _ in range(4)]
        for r in (M.decompose(a),M.decompose(a,independent=True),A.components(a)):
            assert r['total']==0 and all(v is None for v in r['fractions'].values())
    a=[[1]*32 for _ in range(4)];a[0][0]=None;a[1][1]=None
    z=M.describe(a);assert z['rectangles']['complete_columns']['dimensions']==[4,30]
    assert z['rectangles']['complete_rows']['dimensions']==[2,32]
    assert z==M.describe(a,True)
    a=[[None]*32 for _ in range(4)];z=M.describe(a)
    assert all(x['decomposition'] is None for x in z['rectangles'].values())
    # Different arm missingness must intersect, independently of subtraction.
    a=[[0]*32 for _ in range(4)];b=[[1]*32 for _ in range(4)]
    a[0][0]=None;b[1][1]=None
    delta=[[None if a[i][j] is None or b[i][j] is None else b[i][j]-a[i][j] for j in range(32)] for i in range(4)]
    assert M.describe(delta)['missing']==2
    return tests

def artificial_rows(mode):
    out=[]
    for l in ('en','fi'):
        for i in range(4):
            for j in range(32):
                hit=int(i>=2) if mode=='source' else int(j>=16) if mode=='key' else int((i>=2)!=(j>=16)) if mode=='checker' else 0
                for arm in ARMS:
                    v=hit if arm=='R_6_3' else 0
                    out.append(dict(language=l,row=i,column=j,arm=arm,J5=v,C5=v,S2=v,
                        E8_numerator=v,E8_denominator=1))
    return out

def consumers():
    results=[]
    for mode in ('source','key','checker','zero','constant_fraction'):
        rs=artificial_rows(mode)
        if mode=='constant_fraction':
            for r in rs:r.update(S2=10,E8_numerator=1,E8_denominator=10)
        p=F/('serialized_'+mode+'.json');save(p,rs);rs=load(p)
        z,b=M.report(rs,F/('tables_'+mode))
        other=A.summary(rs);err=M.close(z,other)
        assert M.markdown(load(F/('tables_'+mode)/'SUMMARY.json'))==(F/('tables_'+mode)/'TABLES.md').read_text()
        ix=load(F/('tables_'+mode)/'BOOTSTRAP_INDICES.json')
        second=A.bootstrap(rs,ix)
        M.close(b,second);M.close(M.boot_summary(b),M.boot_summary(second))
        d=z['strata']['en']['J5']['R_minus_K0']['full']
        expected={'source':'source','key':'key','checker':'interaction'}.get(mode)
        if expected:assert d['fractions'][expected]==1
        else:assert d['total']==0 and all(v is None for v in d['fractions'].values())
        results.append(dict(mode=mode,status='PASS',full_serialized_cells=len(rs),bootstrap_draws_per_language=2000,
                            maximum_point_error=max(err,default=0)))
    rs=artificial_rows('source')
    for label,mutant in [('empty',[]),('missing',rs[1:]),('duplicate',rs+[rs[0]])]:
        assert expect_failure(lambda:M.summarize(mutant));results.append(dict(branch=label,status='CAUGHT'))
    # All missing / unequal paired missing matrices through the actual final consumer.
    rs=artificial_rows('zero')
    for r in rs:
        if r['arm']=='K0' or r['row']==0:r['E8_denominator']=0
    z,b=M.report(rs,F/'tables_missing')
    M.close(z,A.summary(rs));M.close(b,A.bootstrap(rs,M.indices()))
    assert z['strata']['en']['E8']['R_minus_K0']['missing']==128
    for status in ('FAILED_CONTROL','RUNTIME_STOP'):
        q=dict(status=status,reason='predeclared branch rehearsal');save(F/(status+'.json'),q)
        assert M.markdown(load(F/(status+'.json')))==M.markdown(q)
    return results

def physical_and_scientific_controls(packets,diagnostics,expected):
    count=chars=0
    for p in diagnostics:
        for a,b in zip(p['pt'],p['S']):
            assert I.physical(p['key'],a)==b and I.physical(p['key'],b,True)==a
            chars+=len(a)
        count+=1
    exp={(r['trial'],r['id']):r for r in expected};receipts=[]
    for p in packets:
        r=I.measure(p);s=I.recount(p['S'],p['H'])
        for f in s:assert r[f]==s[f],(f,r[f],s[f])
        old=exp[p['trial'],p['id']]
        for f in (*I.FLOORS,'max_offsets','closures','closure_status','triangle_failures','S2','E8','lag_counts','opportunities'):
            assert r[f]==old[f],(f,r[f],old[f])
        assert bool(r['J5'])==old['joint'] and bool(r['C5'])==old['group_corner']
        for a,b in zip(p['pt'],p['S']):
            assert I.physical(p['key'],a)==b and I.physical(p['key'],b,True)==a
        # Slow discovery is independently expressed, never the canonical routine.
        assert I.rediscover(p['S'])==p['H']
        receipts.append(dict(arm=p['id'],trial=p['trial'],J5=r['J5'],C5=r['C5'],S2=r['S2'],E8=r['E8']))
    # Exact corner boundaries and undefined positive-opportunity guards.
    g={**I.FLOORS,'closure_status':'AT_LEAST','triangle_failures':0}
    h=[0]*64;o=[36]*64;h[0]=6;h[4]=8;h[8]=31
    assert I.classify(g,h,o,0)['C5']==1
    h[0]+=1;assert I.classify(g,h,o,0)['C5']==0;h[0]-=1
    h[4]-=1;assert I.classify(g,h,o,0)['C5']==0;h[4]+=1
    assert I.classify(g,h,o,1)['C5']==0
    assert I.classify(g,h,[0]*64,0)['C5']==0
    assert I.classify({**g,'closure_status':'UNKNOWN'},h,o,0)['J5']==0
    assert I.classify({**g,'triangle_failures':1},h,o,0)['J5']==0
    assert I.classify(g,[0]*64,o,0)['E8'] is None
    return dict(diagnostic669_packets=count,diagnostic669_characters_each_direction=chars,
                fixture632_packets=len(packets),fixture632_slow_rediscovery=len(packets),expected_receipts=receipts)

def faults(folder,fixtures):
    sources=load(folder/'sources.json');keys=load(folder/'keys.json');packets=list(rows(folder/'packets.jsonl'))
    dims={l:(2,2) for l in ('en','fi')}
    assert I.assert_reuse(sources,keys,packets,dims)==16
    faults=[]
    for name,change in [
        ('swapped_indices',lambda p:p[0].update(row=p[0]['column']+1,column=p[0]['row'])),
        ('regenerated_per_cell_source',lambda p:p[0]['pt'][0].__setitem__(0,(p[0]['pt'][0][0]+1)%27)),
        ('language_domain_mixing',lambda p:p[0].update(language='fi')),
        ('regenerated_per_cell_key',lambda p:p[0].update(key=copy.deepcopy(keys[1]['arms']['K0']))),
        ('broken_core_pairing',lambda p:p[1]['key']['deck'].reverse())]:
        mutant=copy.deepcopy(packets);change(mutant)
        assert expect_failure(lambda:I.assert_reuse(sources,keys,mutant,dims));faults.append(name)
    original=I.lags
    def wrong_lags(S):
        h,o=original(S);o[0]+=1;return h,o
    with patch.object(I,'lags',wrong_lags):
        mutant=I.measure(fixtures[0]);truth=I.recount(fixtures[0]['S'],fixtures[0]['H'])
        assert mutant['opportunities']!=truth['opportunities']
    faults.append('wrong_opportunity_actual_production_lags')
    original_c=I.classify
    def wrong_corner(*args):
        z=original_c(*args);z['C5']=1-z['C5'];return z
    with patch.object(I,'classify',wrong_corner):
        mutant=I.measure(fixtures[0]);truth=I.recount(fixtures[0]['S'],fixtures[0]['H'])
        assert mutant['C5']!=truth['C5']
    faults.append('wrong_corner_actual_production_classifier')
    return faults

def main():
    clock('stage2_all_controls_before');checkfreeze();t=time.monotonic()
    packets,diagnostics,expected=authenticate_fixtures()
    mathematical=math_controls();physical=physical_and_scientific_controls(packets,diagnostics,expected)
    clock('stage2_scientific_physical_math_controls_checkpoint')
    folder,secs=generate('controls');caught=faults(folder,packets)
    final=consumers()
    save(D/'CONTROLS.json',dict(status='PASS',math=mathematical,physical=physical,
        actual_faults_caught=caught,serialized_final_consumers=final,
        scientific_sensitivity='Eight authenticated632 original nine-body fixtures: corner and noncorner for each arm/language; independently expected floor/lag values',
        sensitivity_scope='4x32 planted software sensitivity only; no natural-family power requirement',
        logic_repairs=1,formatting_repairs=1,separately_expressed_matrix_consumer='auditor679.py',
        seconds=time.monotonic()-t,control_generation_seconds=secs))
    clock('stage2_all_controls_checkpoint')

if __name__=='__main__':main()
