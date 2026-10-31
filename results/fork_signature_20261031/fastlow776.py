print('776_FAST_LOW_ADAPTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from low776 import *
class FastServer(Server):
 def __enter__(self):
  self.log=(G/'fastlowserver.log').open('ab');e=os.environ.copy();e['CPU776_PATH']=str(G/'fastlowserver.cpu');self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(P/'fastlowserver776.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1,env=e);return self
 def verify(self,t,A,i):
  self.p.stdin.write(canon(dict(trial=t,A=A,candidate=i,verify=True))+'\n');self.p.stdin.flush();return json.loads(self.p.stdout.readline())
