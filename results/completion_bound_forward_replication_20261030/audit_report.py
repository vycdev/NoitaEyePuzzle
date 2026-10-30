#!/Users/vycdev/eyeloop/venv/bin/python
import itertools,json,pathlib,sys,time
from fractions import Fraction as Q
from rebuild_literal import masks,make_rows,admissible,literal_row,row_bound
ROOT=pathlib.Path(__file__).parent
specs=json.loads((ROOT/'SPECIFICATIONS.json').read_text())['main']
producer=json.loads(pathlib.Path('results/finite_cap_completion_success_bound_20261030/CENSUS.json').read_text())['carriers']
census=json.loads((ROOT/'generated'/'census_progress.json').read_text())['records']
table=['| Carrier | Full P | Bases | Zero bases | Informative / cells |','|---|---:|---:|---:|---:|']; total=0
for s,p,r in zip(specs,producer,census):
    mask,fixed=masks(s); bases=set(); n=0
    for perm in itertools.permutations(range(s['N'])):
        if any(perm[x]!=x for x in fixed):continue
        rows=make_rows(s,perm,mask)
        if not admissible(s,rows):continue
        n+=1;bases.add(rows)
    assert n==p['feasible_full_P'] and len(bases)==p['distinct_bases']
    zero=0
    for rows in bases:
        published=next(v for v in p['body_truth'] if v['base']==[list(row) for row in rows]); zs=False
        for source,row,b in zip(s['S'],rows,published['body_bounds']):
            K,D,_=literal_row(source,row,s['M']); u,lo=row_bound(K,D,sum(x is None for x in row),s['M'])
            assert (K,D,str(u),str(lo))==(b['legal'],b['orders'],b['uniform'],b['lower']);zs|=K==0
        zero+=zs
    assert zero==p['zero_completion_bases'];total+=n
    table.append(f"| {s['name']} | {n} | {len(bases)} | {zero} | {r['informative']}/9 |")
source=pathlib.Path('results/finite_cap_completion_success_bound_20261030/NUMERICAL_REPORT.md').read_text()
original=source[source.index('| Carrier |'):source.index('\n\nN83 numbers')].strip()
rebuilt='\n'.join(table)
assert rebuilt==original
(ROOT/'generated'/'finite_table.md').write_text(rebuilt+'\n')
print('all feasible full P:',total,'40 carrier rows and numerical Markdown table exact; body counts verified',flush=True)
