"""Record removal of task-owned interpreter caches; metadata only."""
from cd1186_common import *

def main():
    clock('scope_closeout_before')
    cache=ROOT/'scripts/__pycache__'
    paths=sorted(cache.glob('cd1186_*'))
    assert {p.name for p in paths}=={'cd1186_common.cpython-312.pyc','cd1186_harness.cpython-312.pyc'}
    removed=[pin(p)for p in paths]
    for p in paths:p.unlink()
    assert not list(cache.glob('cd1186_*'))
    write(R/'CACHE_CLEANUP1186.json',dict(removed=removed,remaining_owned_bytecode=0,scope='Two additional task-owned interpreter caches were discovered outside generated/ and removed. All frozen source, scientific results, and historical artifacts remain unchanged. Future commands use PYTHONDONTWRITEBYTECODE=1 before interpreter startup.'))
    report=ROOT/'notes/COLDECAY_20261108.md'
    text=report.read_text()
    old='apart from three initial owned bytecode files removed from scripts/__pycache__ before later in-memory syntax checks.'
    assert old in text
    text=text.replace(old,'apart from three initial owned bytecode files removed before later in-memory syntax checks and two additional owned interpreter caches discovered and removed at closeout; CACHE_CLEANUP1186 records both final removals.')
    report.write_text(text)
    finish=read(R/'FINISH1186.json');now=dt.datetime.now(dt.timezone.utc)
    finish.update(utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),before_hard_deadline=now<DEADLINE,report=pin(report),cache_cleanup=pin(R/'CACHE_CLEANUP1186.json'))
    write(R/'FINISH1186.json',finish)
    checkpoint('stage4 document and remove final owned interpreter caches')

if __name__=='__main__':main()
