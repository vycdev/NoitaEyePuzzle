"""L: combine independent per-start certificates for every existence call."""
from collections import Counter
import json
import subprocess
import time

import primary as p
from audit665 import parse


def main():
    before=time.process_time()
    book=parse()
    prior=json.loads((p.OUT/'memo.json').read_text())
    memo={(n,r,j):dec for n,r,j,_,dec,*_ in prior['rows']}
    lower=json.loads((p.OUT/'lower.json').read_text())['results']
    extra={(int(n),r,j) for n,v in lower.items() for r,j,b in v['extra'] if b>0}
    flags={}
    for mode in '01':
        for line in (p.BULK/f'paths{mode}.txt').open():
            if line.startswith('m'):
                _,n,r,seq,_=line.split()
                flags[int(n),int(r),mode]=seq
    audit={n:Counter() for n in p.N}
    todo=[]
    for n in p.N:
        for r in range(17,51):
            left=flags[n,r,'0']
            right=flags[n,r,'1']
            assert len(left)==len(right)==len(book[r])-n+1
            for i,(l,m) in enumerate(zip(left,right)):
                cell=(n,r,i)
                z=memo.get(cell)
                if z:
                    assert z in 'YN'
                if 'Y' in (l,m,z):
                    assert cell not in extra and 'N' not in (l,m,z) and 'B' not in (l,m)
                    audit[n]['witness']+=1
                elif l=='B' or cell in extra:
                    audit[n]['arithmetic']+=1
                elif z=='N':
                    audit[n]['prior_memo']+=1
                else:
                    assert 'N' in (l,m)
                    todo.append(cell)
        assert audit[n]['witness']==prior['combined'][str(n)].get('Y',0)
        assert audit[n]['arithmetic']==lower[str(n)]['counts']['certified']
    batch=''.join(book[r][i:i+n]+'\n' for n,r,i in todo)
    check=subprocess.run([p.BULK/'memo','598'],input=batch,text=True,
                         stdout=subprocess.PIPE,check=True)
    records=check.stdout.splitlines()
    assert len(records)==len(todo)
    for (n,r,i),line in zip(todo,records):
        state,calls,size,y=line.split()
        assert state=='N' and y=='-'
        audit[n]['fresh_memo']+=1
        audit[n]['calls']+=int(calls)
        audit[n]['max_cache']=max(audit[n]['max_cache'],int(size))
    for n,counts in audit.items():
        assert counts['arithmetic']+counts['fresh_memo']+counts['prior_memo']==prior['combined'][str(n)]['N']
        print(n,counts)
    p.save(p.OUT/'negative.json',audit)
    print('Python CPU',time.process_time()-before)


if __name__=='__main__':
    main()
