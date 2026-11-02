from pathlib import Path
D=Path(__file__).resolve().parent;old=D.parent/'solver_r2_20261102'
s=(old/'information874.py').read_text().split('def information():')[0].replace('common874','common880').replace('source874','source880').replace('study874','study880')
(D/'language880.py').write_text(s)
(D/'generated/core751.dylib').write_bytes((old/'generated/core751.dylib').read_bytes())
s=(D/'study880.py').read_text().replace("row['readable']=False # no language ranking; null readability separately evaluated if rung runs","row['readable']=False\n        if p.get('null'):\n            from language880 import language_score\n            row['language_score']=language_score(p,pt);row['readable']=row['language_score']>=-2.8")
(D/'study880.py').write_text(s)
