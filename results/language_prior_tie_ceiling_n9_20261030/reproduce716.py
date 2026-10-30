"""Full numeric replay from saved inputs into a new ignored directory.

Does not reset or overwrite the original clock/freeze/rows; generates no packet.
"""
import sys,datetime,time
sys.dont_write_bytecode=True
from common import *
import common,census716,tables716
from fractions import Fraction as F

def main():
    original=ROOT
    target=(original/(sys.argv[1] if len(sys.argv)>1 else 'generated/numeric_replay_empty')).resolve()
    assert original in target.parents and 'generated' in target.relative_to(original).parts
    assert not target.exists(),'Choose a new empty replay destination; preserve existing receipts.'
    target.mkdir(parents=True);auth=read('AUTHENTICATION.json');reference={r['stem']:r for r in read('CENSUS_ROWS.json')['rows']};start=time.monotonic();checks=[]
    for r in auth['records']:
        for p in r['files']:
            path=REPO/p['path'];assert path.stat().st_size==p['bytes'] and digest(path)==p['sha256']
    common.ROOT=target;census716.ROOT=target
    try:
        for r in auth['records']:
            assert time.monotonic()-start<2400
            fresh=census716.score(r);old=reference[r['stem']]
            assert {k:v for k,v in fresh.items() if k!='seconds'}=={k:v for k,v in old.items() if k!='seconds'}
            prev=json.loads((original/f'generated/exact/{r["stem"]}.json').read_text());now=read(f'generated/exact/{r["stem"]}.json')
            for k in ('weights','source_likelihoods','posteriors','full_posteriors'):assert now[k]==prev[k]
            checks.append(dict(stem=r['stem'],exact_equal=True))
    finally:
        common.ROOT=original;census716.ROOT=original
    # Every table is rebuilt from the original saved rows into the new empty
    # output namespace; byte identity excludes timestamps and measured costs.
    t=tables716.build();assert canonical(t)==canonical(read('TABLES.json'))
    md=tables716.render(t);assert md==(original/'TABLES.md').read_text()
    (target/'TABLES.json').write_text(json.dumps(t,indent=2,sort_keys=True)+'\n');(target/'TABLES.md').write_text(md)
    save('NUMERIC_REPLAY.json',dict(status='PASS',ties=len(checks),rows=checks,exact_weights_sources_posteriors_equal=True,all_non_timing_fields_equal=True,all_tables_canonical_equal=True,Markdown_bytes_equal=True,empty_destination=str(target.relative_to(original)),seconds=time.monotonic()-start,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    print('Numeric and table replayPASS:',len(checks),'ties;',time.monotonic()-start,'seconds',flush=True)
if __name__=='__main__':main()
