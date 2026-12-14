"""Regenerate in an isolated output directory, compare counts and decisions."""
from common import HERE,OUT,TMP,save,subprocess,sys,os,json,perf_counter

STEPS=[
    ('validate','controls'),
    ('primary','all menus bounds'),
    ('origins','origins origin_controls'),
    ('covers','covers'),
    ('price','prices'),
    ('tight','tight'),
    ('threshold','threshold'),
    ('carry','carry'),
    ('shared','shared_survey'),
    ('groups','groups'),
    ('six','shared_6'),
    ('seven','shared_7'),
    ('rejoin','rejoin_5 rejoin_6'),
    ('delay','delay'),
    ('overlap','overlap'),
    ('window','window'),
    ('phase','phase'),
    ('mark','mark'),
    ('prefix','prefix'),
    ('certificate','certificate'),
    ('robust','robust'),
    ('short',''),
    ('wide','wide'),
    ('boundary','boundary'),
    ('carry --card','card')
]


def stripped(obj):
    if isinstance(obj,dict):
        return {k:stripped(v) for k,v in obj.items() if not k.endswith('seconds')}
    if isinstance(obj,list):
        return list(map(stripped,obj))
    return obj


def audit():
    assert 'W734_REPLAY' not in os.environ
    check=TMP/'verification'
    check.mkdir(exist_ok=True,parents=True)
    env=dict(os.environ,W734_REPLAY='1',TMPDIR=str(TMP))
    d=dict(seconds={},compared=[],mismatches=[])
    for driver,names in STEPS:
        start=perf_counter()
        source,*args=driver.split()
        output=subprocess.check_output([sys.executable,'-B',str(HERE/(source+'.py')),*args],
                                       env=env,text=True,timeout=900)
        if driver=='short':
            d['standalone']=output.splitlines()
        for name in names.split():
            path=name+'.json'
            x=stripped(json.loads((OUT/path).read_text()))
            y=stripped(json.loads((check/path).read_text()))
            d['compared'].append(name)
            if x!=y:
                d['mismatches'].append(name)
        d['seconds'][driver]=round(perf_counter()-start,6)
        print(driver,d['seconds'][driver],d['mismatches'],flush=True)
    assert not d['mismatches']
    save('audit',d)


if __name__=='__main__':
    audit()
