"""Measure exact readable-window copying under a wrong literal setting."""
import itertools
import json
import re
import time

from deal import (KEY, MENU, OUT, SIZES, LENS, audit_books, inputs, decode, emit,
                  longest, render, route)
from replay603 import addresses

WIDTHS=(8,10,25)


def spans(n,a,b):
    # Where does each source index land under encryption a, decryption b?
    path=addresses(n,*a[:2])
    dest=addresses(n,*b[:2])
    target=[None]*n
    for t,(i,j) in enumerate(zip(path,dest)):
        if (a[2]-b[2])*KEY[t%5]%83==0:
            target[i]=j
    # Compare against evaluation on a basis that separates all cell labels.
    zero,lo,hi=[decode(emit(row,a),b) for row in
                ([0]*n,[i%83 for i in range(n)],[i//83 for i in range(n)])]
    mirror=[None]*n
    for j in range(n):
        if zero[j]==0:
            mirror[lo[j]+83*hi[j]]=j
    assert target==mirror
    lengths=[0]*n
    for i in reversed(range(n)):
        if target[i] is not None:
            lengths[i]=1
            if i+1<n and target[i+1]==target[i]+1:
                lengths[i]+=lengths[i+1]
    # Check every reported 8-, 10- and 25-window independently as a slice.
    for w in WIDTHS:
        for i in range(n-w+1):
            j=mirror[i]
            exact=j is not None and mirror[i:i+w]==list(range(j,j+w))
            assert exact==(lengths[i]>=w)
    return lengths


def trace(packet):
    peaks=[]
    for k,m in enumerate(MENU):
        for j,wire in enumerate(packet):
            row=render(decode(wire,m))
            for match in re.finditer(r'[A-ZÅÄÖ ]{8,}',row):
                loc=route(len(wire),m[0],not m[1])[match.start():match.end()]
                assert [addresses(len(wire),*m[:2])[t] for t in loc]==list(range(*match.span()))
                peaks.append([k,j,match.start(),match.group(),loc])
    return peaks


def main():
    start=time.monotonic()
    report={'lengths':SIZES,'widths':WIDTHS,'trace':trace(inputs()[2])}
    matrix={}
    coverage={}
    for n in SIZES:
        matrix[n]=[]
        coverage[n]=[]
        for a in MENU:
            lengths=[spans(n,a,b) for b in MENU]
            matrix[n].append(list(map(max,lengths)))
            longest_wrong=[max(v for j,v in enumerate(row) if MENU[j]!=a)
                           for row in zip(*lengths)]
            coverage[n].append([sum(x>=w for x in longest_wrong) for w in WIDTHS])
    report['longest']=matrix
    report['copied']=coverage
    report['third']=[[sorted((matrix[n][i][j] for n in LENS),reverse=True)[2]
                      for j in range(12)] for i in range(12)]
    report['total_windows']=[sum(n-w+1 for n in LENS) for w in WIDTHS]
    report['by_encoder']=[[sum(coverage[n][i][k] for n in LENS)
                           for k in range(len(WIDTHS))] for i in range(12)]
    sizes={}
    for lang,book in audit_books().items():
        scores=[]
        for a in MENU:
            wires=[emit(list(book[j+1][:n]),a) for j,n in enumerate(LENS)]
            scores.append([max(longest(decode(w,b)) for w in wires) for b in MENU])
            assert all(x==max(LENS) for x,b in zip(scores[-1],MENU) if b[2]==a[2])
        sizes[lang]=scores
    report['K']=sizes
    report['seconds']=time.monotonic()-start
    print({k:v for k,v in report.items() if k not in ('longest','copied','K')})
    print({k:[sum(v==135 for v in x) for x in rows] for k,rows in sizes.items()})
    print([[max(matrix[n][i][j] for n in LENS) for j in range(0,12,2)] for i in range(0,12,2)])
    (OUT/'overlap.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
