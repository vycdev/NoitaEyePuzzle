"""Isolated same-seed regeneration, never a fresh scientific replication."""
import argparse,importlib,os,shutil,subprocess,sys
from pathlib import Path
import common490 as C
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args()
    source=C.OUT;dest=Path(args.output).resolve()
    assert dest.is_relative_to(source/'generated') and not dest.exists(),'Use a new directory inside this task generated/'
    dest.mkdir(parents=True);(dest/'generated/tmp').mkdir(parents=True);(dest/'generated/cache').mkdir()
    names=['common490.py','THEORY.md','model490.py','natural490.py','natural490.cpp','keys490.cjs','pilot490.py','controls490.py','enumerate490.cpp','exact490.py','freeze490.py']
    for name in names:shutil.copyfile(source/name,dest/name)
    C.OUT=dest;C.GEN=dest/'generated';C.START=C.dt.datetime.now(C.dt.timezone.utc)
    os.environ.update(TMPDIR=str(C.GEN/'tmp'),XDG_CACHE_HOME=str(C.GEN/'cache'))
    C.save('REPLAY_CONTEXT.json',dict(original=source.as_posix(),output=dest.as_posix(),classification='Same frozen settings and seeds; deterministic regeneration only, no fresh evidence',clock_only_override='A new3h replay anchor is set in memory; historical source bytes and original receipts unchanged'))
    for stem in ('enumerate490','natural490'):
        subprocess.run(['clang++','-O3','-std=c++17',str(source/(stem+'.cpp')),'-o',str(C.GEN/stem)],check=True)
    subprocess.run([str(C.GEN/'enumerate490'),str(C.GEN/'exhaustive.csv')],check=True)
    for name in ('exact490','controls490','freeze490'):importlib.import_module(name).main()
    subprocess.run(['node','--v8-pool-size=1',str(source/'keys490.cjs'),str(dest/'KEYS.json')],check=True)
    for name in ('natural490','pilot490','audit490'):importlib.import_module(name).main()
    original=C.json.loads((source/'PILOT_AGGREGATE.json').read_text());assert C.read('PILOT_AGGREGATE.json')==original
    assert C.read('VERDICT.json')==C.json.loads((source/'VERDICT.json').read_text())
    C.save('REGENERATION_CHECK.json',dict(status='PASS',numeric_aggregate_and_verdict_exact=True,original_receipts_untouched=True,new_scientific_draws=0))
if __name__=='__main__':main()
