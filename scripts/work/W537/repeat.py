"""Fresh replication in three rounds. Keep protocol and native binaries fixed."""
from pathlib import Path
import sys
import screen as sc
from screen import G,R,ROOT,S,old,b,w,read,verify,write,pin,utc
from itertools import pairwise
from unittest.mock import patch
import check

work=G/'repeat'
out=R/'repeat'
namespace='W537/20261212/repeat-v1'
prior=sc.prior_windows


def configure():
    sc.G=b.G=old.WORK=w.WORK=work
    sc.R=b.R=old.RESULTS=w.RESULTS=out
    sc.NS=namespace
    sc.prior_windows=lambda:prior()+read(R/'inputs.json')['fresh']
    w.__file__=str(S/'repeat.py')
    old.STRATA=old.STRATA*3
    check.G=work
    check.R=out
    check.NS=namespace
    check.prior_windows=sc.prior_windows


def run():
    work.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    for name in ('build','short'):
        if not (work/name).exists():
            (work/name).symlink_to('../'+name)
    for name in ('native_build.json','short_build.json'):
        (out/name).write_bytes((R/name).read_bytes())
    # Specialize only the number of cases and reservation counts.
    import inspect
    source=inspect.getsource(sc.admission)
    assert source.count('old.occupied_offsets(group, used)')==1
    source=source.replace('old.occupied_offsets(group, used)','old.occupied_offsets(group, used+fresh)')
    source=source.replace('len(used)==602 and len(fresh)==56','len(used)==658 and len(fresh)==168')
    exec(source,sc.__dict__)
    execute=b.execute
    def launch(action,folders,end):
        with patch.object(old,'HERE',S/'repeat_launch'):
            failures=old.execute(action,folders,end)
            sealed=old.seal(action,folders,failures)
            assert not failures,failures
            return pin(sealed)
    b.execute=launch
    write(out/'replication.json',dict(utc=utc(),pins=list(map(pin,[
        S/'repeat.py',S/'repeat_launch/worker.py',R/'inputs.json',R/'freeze.json',
        S/'held.py',S/'check.py'])),admission=sc.digest(source)))
    sc.entry()


def grade():
    import inspect
    source=inspect.getsource(check.main).replace('range(1,5)','range(1,13)')
    exec(source,check.__dict__)
    for ref in read(out/'replication.json')['pins']:
        verify(ref)
    check.main()


if __name__=='__main__':
    configure()
    if len(sys.argv)==1:
        run()
    elif sys.argv[1]=='grade':
        grade()
    elif sys.argv[1]=='held':
        from held import analyze
        analyze(work,out)
    else:
        sc.entry()
