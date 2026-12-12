"""Recheck local compatibility with the actual sign alternation and fixed shifts."""
import itertools
import json
import subprocess
import time
from windows import OUT, MENU, ABC, material


def direct(text,k,length,width,budget):
    costs=[]
    for panel in text:
        tail=panel[3*len(k):]
        bad=[int(not (c==' ' or (c.isalpha() and (width>30 or c.isupper()))
                      or width==55 and ord(c) in [46,44,33,63,58,59,39,34,45,40])) for c in tail]
        costs.append(min(sum(bad[t:t+length]) for t in range(len(bad)-length+1)))
    return ''.join(str(int(sum(v)<=budget)) for v in itertools.combinations(costs,3))


def main():
    before=(OUT/'windows.txt').read_text().splitlines()
    actual=json.loads((OUT/'screen.json').read_text())['actual']
    assert len(before)==360
    for mode in [1,2]:
        reports=[]
        for route in [0,1]:
            start=time.perf_counter()
            # With no translations left both routes need the literal origin.
            payload='\n'.join(material(route if mode==1 else 1))+'\n'
            results=subprocess.check_output(['generated/work_W488/windows',str(route),str(mode)],
                                             input=payload,text=True).splitlines()
            print(mode,route,len(results),time.perf_counter()-start,flush=True)
            reports.append(results)
        n=min(map(len,reports))
        assert reports[0][:n]==reports[1][:n]
        rows=reports[0][:n]
        for old,row in zip(before,rows):
            arm,w,l,b,v=row.split()
            k,s,c=MENU[int(arm)]
            assert old.split()[:4]==row.split()[:4]
            assert all(x>=y for x,y in zip(old.split()[4],v))
            if mode==1 and (s==-1 or c=='C'):
                assert old==row
            if mode==2:
                assert v==direct(actual[int(arm)]['text'],k,int(l),int(w),int(b))
        (OUT/f'linked{mode}.txt').write_text('\n'.join(rows)+'\n')
        for size in (30,45,55):
            for budget in (0,3):
                print(size,budget,[sum(row.split()[4].count('1') for row in rows
                        if list(map(int,row.split()[1:4]))==[size,length,budget])
                        for length in (16,24,32,40,48)])
        before=rows


if __name__=='__main__':
    main()
