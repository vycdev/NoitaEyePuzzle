"""Recompile/re-enumerate in ignored storage; preserve every original receipt."""
import json
from pathlib import Path
import subprocess
import check496 as C

D=Path(__file__).resolve().parent
G=D/'generated'


def main():
    C.clock('audit_exhaustive_before')
    exe=G/'exhaust496_replay'
    subprocess.run(['clang++','-O3','-std=c++17',str(D/'exhaust496.cpp'),'-o',str(exe)],check=True)
    census=json.loads((D/'CENSUS.json').read_text())
    checked=[]
    for family,rows in census.items():
        for original in rows:
            n,m,a=(original[k] for k in ('states','outputs','inputs'))
            args=['observable',str(n),str(a)] if family=='observable_permutation_classes' else list(map(str,(n,m,a)))
            result=subprocess.run([str(exe),*args],check=True,capture_output=True,text=True,timeout=300)
            q=json.loads(result.stdout)
            expected={k:v for k,v in original.items() if k!='elapsed_seconds'}
            assert q==expected,(family,n,m,a)
            checked.append(dict(family=family,states=n,outputs=m,inputs=a,machines=q['machines']))
    C.dump(D/'CENSUS_REPLAY.json',dict(status='exact match for every scientific field',cells=checked,
                                      total_machine_visits=sum(q['machines'] for q in checked)))
    C.clock('audit_exhaustive_checkpoint')
    C.clock('finite_window_census_before')
    wexe=G/'windows496'
    subprocess.run(['clang++','-O3','-std=c++17',str(D/'windows496.cpp'),'-o',str(wexe)],check=True)
    rows=[]
    cells=[(n,3,2) for n in range(1,5)]+[(n,4,2) for n in range(1,4)]
    for n,m,a in cells:
        result=subprocess.run([str(wexe),*map(str,(n,m,a))],check=True,capture_output=True,text=True,timeout=300)
        q=json.loads(result.stdout)
        ref=next(r for r in census['unrestricted'] if (r['states'],r['outputs'],r['inputs'])==(n,m,a))
        assert q['machines']==ref['machines']
        q['opportunity_pair_words_by_length']=[q['machines']*n*n*a**k for k in range(11)]
        alive,fail=q['surviving_pair_words_by_length'],q['first_conflict_prefixes_by_length']
        for k in range(11):
            assert alive[k]+sum(fail[d]*a**(k-d) for d in range(1,k+1))==q['opportunity_pair_words_by_length'][k]
        rows.append(q)
    C.dump(D/'FINITE_WINDOWS.json',dict(cells=rows,max_length=10,
          meaning='one injective relabeling per actual word, independently selected across words; stronger universal test is in CENSUS',
          total_pair_words=sum(sum(q['opportunity_pair_words_by_length']) for q in rows),
          total_surviving_pair_words=sum(sum(q['surviving_pair_words_by_length']) for q in rows)))
    C.clock('finite_window_census_checkpoint')


if __name__=='__main__':main()
