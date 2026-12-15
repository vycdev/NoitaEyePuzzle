from common import TMP,RESULT
from support import inputs
import subprocess

if __name__=='__main__':
    text=subprocess.check_output([TMP/'free'],input=inputs(),text=True)
    (RESULT/'free.txt').write_text(text)
    print(text)
