"""Read-only saved-input numerical replay into a new task-local directory.

Only clock origin and output locations change; all scientific modules and seeds
are the frozen original bytes. Never overwrites the sealed original study.
"""
import argparse,datetime,shutil
import common_253 as C
import prepare_253 as P
import study_253 as S
import validate_253 as V

def run(full):
    for x in C.read(C.OUT/'FROZEN.json')['files']:C.check_pin(x)
    destination=C.GEN/('replay_full' if full else 'replay_summary')
    assert not destination.exists(),'Replay destination must be new; preserve earlier attempts.'
    destination.mkdir();original=C.OUT
    if not full:
        seal=C.read(original/'OUTPUT_SEAL.json')
        for x in seal['files']:C.check_pin(x)
        for n in ['rows.jsonl','tests.json','footer.json']:shutil.copyfile(C.GEN/'main'/n,destination/n)
        ids=[r['uid'] for r in C.lines(destination/'rows.jsonl')]
        result=C.finalize(destination,ids,C.digest(C.GEN/'main/rows.jsonl')['sha256']);assert result['status']=='PASS'
        for n in ['BOOK_TABLE.json','COHORT_TABLE.json']:assert C.digest(destination/n)['sha256']==C.digest(C.GEN/'main'/n)['sha256']
        print('PASS: byte-identical summary replay');return
    # Dedicated reproducibility route, with a fresh measured cap for this same saved study.
    now=datetime.datetime.now(datetime.timezone.utc)
    for module in [C,P,S,V]:module.OUT=destination;module.GEN=destination/'generated';module.START=now
    C.GEN.mkdir()
    for n in ['common_253.py','prepare_253.py','study_253.py','audit_253.py','validate_253.py']:shutil.copyfile(original/n,destination/n)
    P.inventory();P.outcomes();S.rehearse();S.pilot();S.freeze();S.main();V.run();S.regenerate()
    for n in ['rows.jsonl','tests.json','BOOK_TABLE.json','COHORT_TABLE.json']:
        assert C.digest(destination/'generated/main'/n)['sha256']==C.digest(original/'generated/main'/n)['sha256'],n
    print('PASS: complete saved-study numerical replay, identical rows/tests/tables; fresh clock/output directory only')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');run(p.parse_args().full)
