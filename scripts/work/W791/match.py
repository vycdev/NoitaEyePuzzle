from common import LOG,TMP,RESULT
from index import cases
from literal import values
import subprocess

if __name__=='__main__':
    items=list(cases())
    data=[values(j for _,j in LOG),str(len(items))]+[x for item in items for x in item]
    text=subprocess.check_output([TMP/'match'],input='\n'.join(data)+'\n',text=True)
    (RESULT/'match.txt').write_text(text)
    print(text.splitlines()[-1])
