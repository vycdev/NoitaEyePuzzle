"""Use two independently decoded origins in each translation class."""
import time
import subprocess
from screen import MENU, OUT, data, decode, h, verses, ABC


def material(route):
    packet=data()[2]
    pal=[ABC[:30],ABC[:30]+ABC[-15:],ABC[:30]+ABC[-15:]+''.join(map(chr,[46,44,33,63,58,59,39,34,45,40]))]
    assert list(map(lambda x:len(set(x)),pal))==[30,45,55]
    for k,s,b in MENU:
        yield f'{k} {s} {b}'
        for book in list(verses())+[None]:
            for c in packet:
                if book is not None:
                    text,book=book[:len(c)],book[len(c):]
                    assert len(text)==len(c)
                    c=h.encrypt(text,k,s,b)
                if route:
                    ranks=[ABC.index(ch) for ch in h.strands(c,k,s,b)]
                else:
                    ranks=decode(c,'A'*len(k),s,b)
                yield ' '.join(map(str,[len(c)]+ranks))
            for symbols in pal:
                yield ' '.join(str(int(x in symbols)) for x in ABC)


def main():
    reports=[]
    for route in [0,1]:
        t=time.perf_counter()
        report=subprocess.check_output(['generated/work_W488/windows',str(route)],
                            input='\n'.join(material(route))+'\n',text=True)
        reports.append(report)
        print(route,len(report.splitlines()),time.perf_counter()-t,flush=True)
    rows=reports[0].splitlines()
    other=reports[1].splitlines()
    n=min(len(rows),len(other))
    assert rows[:n]==other[:n]
    (OUT/'windows.txt').write_text('\n'.join(rows[:n])+'\n')
    for size in (30,45,55):
        for budget in (0,3):
            print(size,budget,[sum(row.split()[4].count('1') for row in rows[:n]
                          if list(map(int,row.split()[1:4]))==[size,length,budget])
                          for length in (16,24,32,40,48)])


if __name__=='__main__':
    main()
