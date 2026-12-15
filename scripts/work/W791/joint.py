from sparse import cases
from literal import values
from common import LOG,TMP,RESULT
import subprocess

if __name__=='__main__':
    items=list(cases())
    data=[values(j for _,j in LOG),str(len(items))]+[x for item in items for x in item]
    text=subprocess.check_output([TMP/'joint'],input='\n'.join(data)+'\n',text=True)
    (RESULT/'joint.txt').write_text(text)
    print(text)
