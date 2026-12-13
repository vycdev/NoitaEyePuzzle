from check import *
import subprocess
bulk=ROOT/'generated/work_W612'
if __name__=='__main__':
    t=time.monotonic()
    b,_,_=load()
    msg=''.join(f'83 9 5 {k} 1\n'+''.join(str(len(w))+' '+' '.join(map(str,w))+'\n' for w in b) for k in (1,2))
    path=bulk/'pools.bin'
    with path.open('wb') as f:subprocess.run([bulk/'menu'],input=msg.encode(),stdout=f,check=True)
    print(path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest(),time.monotonic()-t)
