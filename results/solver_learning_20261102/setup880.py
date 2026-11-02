from pathlib import Path
D=Path(__file__).resolve().parent
old=D.parent/'solver_r2_20261102'
s=(old/'common874.py').read_text().replace('2026-11-02T02:40:19+00:00','2026-11-02T04:36:40+00:00')
(D/'common880.py').write_text(s)
s=(old/'source874.py').read_text().replace('from common874 import *','from common880 import *')
(D/'source880.py').write_text(s)
s=(old/'study874.py').read_text().split('def anchor():')[0].replace('common874','common880').replace('source874','source880')
s=s.replace('874000000000+trial','880000000000+trial').replace('874777000+trial','880777000+trial')
a=s.index('    if config!=\'BASE\':',s.index('def solve('));b=s.index('    ip=op.with_suffix',a)
s=s[:a]+'''    opts=dict(eq=[],hard=False,model=None)
    if extra:opts.update(extra)
    lines += [f'{int(opts["hard"])} {len(opts["eq"])} {int(bool(opts["model"]))} {int(opts.get("enumerate",False))} {int(opts.get("second",False))}']
    lines += [' '.join(map(str,e)) for e in opts['eq']]
    if opts['model']:lines += [str(opts['model'])]
'''+s[b:]
s=s.replace("str(G/('base' if config=='BASE' else 'solver874'))","str(G/config)")
s=s.replace('from information874 import language_score\n        row[\'language_score\']=language_score(p,pt);row[\'readable\']=row[\'language_score\']>=-2.8',"row['readable']=False # no language ranking; null readability separately evaluated if rung runs")
(D/'study880.py').write_text(s)
