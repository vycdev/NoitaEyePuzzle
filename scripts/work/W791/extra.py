from common import LOG,TMP,RESULT
from local import localcases
from literal import values
import subprocess

if __name__=='__main__':
    items=list(localcases())
    data=[values(j for _,j in LOG),str(len(items))]+[x for item in items for x in item]
    text=subprocess.check_output([TMP/'extra'],input='\n'.join(data)+'\n',text=True)
    (RESULT/'extra.txt').write_text(text)
    print(text)
