"""Resume only the two uncalled unrelated-text controls after adapter repair."""
from tk1234_controls import *

def main():
    clock('complete_unrelated_tail_controls',True)
    assert not (R/'NULLS_tail_1234.json').exists()
    rows=[read(R/f'CALL_tail_swapnull_{lang}.json') for lang in ('EN','FI')]
    tasks=[]
    for i,lang in enumerate(('EN','FI')):
        p,a=plant(lang,1234004034200+i,unrelated=True)
        p.update(engine='native',engine_binary='generated/tk1234/nativeparam',
            engine_source='scripts/tk1234_nativeparam.cpp')
        tasks.append((f'tail_realizable_unrelated_{lang}',p,60))
    rows.extend(r for o,r in wave(tasks))
    dump('NULLS_tail_1234',dict(utc=utc(),rows=rows,
        scope='Two preserved swap probes and two newly run unrelated-text probes, each60seconds, parameter engine. No matched-budget owner-gate or population evidence. Unrelated text has no copy transports.'))
    from tk1234_report import report
    report('tail_controls_complete');checkpoint('complete repaired unrelated-text controls')

if __name__=='__main__':main()
