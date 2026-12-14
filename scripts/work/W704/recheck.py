"""Compile in the work-specific scratch directory, cross-check all fault bins."""
import hashlib
import json
import os
import subprocess
from time import perf_counter
from core import HERE,TEMP,OUT,save,from_csv,STOPS,POLICIES


def compile_local(stem):
    TEMP.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ,TMPDIR=str(TEMP),CLANG_MODULE_CACHE_PATH=str(TEMP/'modules'))
    target = TEMP/stem
    subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra',str(HERE/(stem+'.cpp')),
                    '-o',str(target)],check=True,env=env)
    return target


def feed(rows):
    return ''.join(' '.join(map(str,[len(r)]+r))+'\n' for r in rows)


if __name__=='__main__':
    exe = compile_local('recheck')
    t = perf_counter()
    main = json.loads((OUT/'primary.json').read_text())
    lines = subprocess.check_output([exe],text=True,input=feed(from_csv())).splitlines()
    assert len(lines)==48
    total=0
    nos=0
    for i,line in enumerate(lines):
        trial,policy=divmod(i,4)
        series,mode=divmod(trial,2)
        row=main['rows'][4*series+policy]
        assert (row['stop'],row['start'])==(STOPS[series//2],1+2*(series%2))
        assert (row['offset'],row['skip'])==POLICIES[policy]
        base=row['subsets' if mode else 'interval']
        values=list(map(int,line.split()))
        sizes,faults,missing=values[:84],values[84:-1],values[-1]
        assert {str(k):v for k,v in enumerate(sizes) if v}==base['eligible']
        assert sum(sizes)+sum(faults)==base['checked']
        total+=base['checked']
        hist=''.join('%d %d\n'%(k,v) for k,v in enumerate(faults) if v)
        assert hashlib.sha256(hist.encode()).hexdigest()==base['rejection_histogram_sha256']
        if mode:
            assert missing==base['uncovered']
        # With each slot covered by a singleton and nothing larger,
        # the only possible number of groups is the number of slots.
        assert sizes[1]==sum(sizes)==83 and missing==0
        assert all(q<83 for q in main['targets']) and base['yes']==[False]*3
        nos+=3
    proof=dict(histograms=len(lines),comparisons=total,only_singletons=True,
               missing_slot_count=0,confirmed_no=nos,seconds=perf_counter()-t)
    save('recheck.json',proof)
    print(proof)
