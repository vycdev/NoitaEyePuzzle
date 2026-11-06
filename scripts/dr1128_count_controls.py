"""Prove owned count-only adapter preserves complete synthetic key sets."""
import sys
sys.dont_write_bytecode = True
from dr1128_solver import *
def main():
    clock('count_controls_before')
    rec=child('build_count',['clang++','-O2','-std=c++17',str(ROOT/'scripts/dr1128_count.cpp'),'-o',str(G/'count')],60,result_json=False);assert rec['status']=='RETURNED'
    rows=[]
    for case in range(6):
        n=5;A=2;rng=random.Random(1128005000+case);D=rng.sample(range(1,n),A);P=permutation(D,n);q=rng.randrange(n);sigma=rng.sample(range(n),n)
        ct=encode(D,P,q,[[rng.randrange(A) for _ in range(8)] for _ in range(2)],sigma,2)
        co,cr=census(P,D,ct,f'count_control{case}_full',20,switch=2)
        no,nr=census(P,D,ct,f'count_control{case}_count',20,switch=2,count_only=True)
        def keys(o):
            vals=[]
            for line in (ROOT/o['key_file']).read_text().splitlines():
                x=json.loads(line);vals.append((x['key'],tuple(x['naming'])))
            return set(vals)
        eq=co['status']==no['status']=='COMPLETE' and keys(co)==keys(no)
        no_text=all('text' not in json.loads(line) for line in (ROOT/no['key_file']).read_text().splitlines()) and no['selected'] is None and not no['witnesses']
        rows.append(dict(seed=1128005000+case,keys=co['accepted_keys'],same_keys=eq,no_text=no_text,pass_=eq and no_text));write(R/'COUNT_CONTROLS1128.json',dict(status='RUNNING',rows=rows));assert eq and no_text
    write(R/'COUNT_CONTROLS1128.json',dict(status='PASS',rows=rows));clock('count_controls_complete')
if __name__=='__main__':main()
