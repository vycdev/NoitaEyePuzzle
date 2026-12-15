from common import LOG,TMP,RESULT
from index import cases
from literal import values
from collections import defaultdict
import subprocess

if __name__=='__main__':
    open_cells=defaultdict(list)
    for row in (RESULT/'match.txt').read_text().splitlines():
        bits=row.split()
        if len(bits)==9 and bits[5]=='0':
            open_cells[bits[0]].append(values(bits[1:5]+bits[7:8]))
    items=list(cases())
    data=[values(j for _,j in LOG),str(len(items))]
    for item in items:
        data.extend(item)
        if not item[0].startswith('P'):
            wanted=open_cells[item[0]]
            data.extend([str(len(wanted)),*wanted])
    text=subprocess.check_output([TMP/'inject'],input='\n'.join(data)+'\n',text=True)
    (RESULT/'inject.txt').write_text(text)
    print(text[-1000:])
