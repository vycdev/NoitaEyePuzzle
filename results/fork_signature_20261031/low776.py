print('776_LOW_ADAPTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from native776 import *
DLL.lowpredict776.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_void_p];DLL.lowpredict776.restype=C.c_double
freq=load(ROOT/'results/sticky_class_dose_20261030/FREQUENCIES.json')
def predict(k,lang):
 r=I(k['read']);a=I(k['actions']);pi=np.array(freq[lang]['pi'],dtype=np.float64);return float(DLL.lowpredict776(len(r),r.ctypes.data,a.ctypes.data,pi.ctypes.data))
class Server:
 def __enter__(self):
  self.log=(G/'lowserver.log').open('ab');e=os.environ.copy();e['CPU776_PATH']=str(G/'lowserver.cpu');self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(P/'lowserver776.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1,env=e);return self
 def candidate(self,t,A,i):
  self.p.stdin.write(canon(dict(trial=t,A=A,candidate=i))+'\n');self.p.stdin.flush();assert select.select([self.p.stdout],[],[],90)[0],'candidate startup timeout';return json.loads(self.p.stdout.readline())
 def key(self,t,A,lang):
  for i in range(10000):
   k=self.candidate(t,A,i);p=predict(k,lang)
   if p<150:
    self.p.stdin.write(canon(dict(trial=t,A=A,candidate=i,accepted=True,language=lang))+'\n');self.p.stdin.flush();return json.loads(self.p.stdout.readline())
  raise RuntimeError('LOW acceptance cap')
 def __exit__(self,*args):self.p.stdin.close();assert self.p.wait(timeout=30)==0;self.log.close()
