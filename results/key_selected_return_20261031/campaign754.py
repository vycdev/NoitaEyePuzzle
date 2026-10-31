"""Serial key/source/null child server; no selected-key campaign ran."""
from predict754 import *
from reduce754 import *
class Server:
 def __init__(self):self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(D/'stream754.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
 def call(self,q):self.p.stdin.write(canon(q)+'\n');self.p.stdin.flush();line=self.p.stdout.readline();assert line,'node worker failed';return json.loads(line)
 def close(self):
  self.p.stdin.write(canon({'mode':'close'})+'\n');self.p.stdin.flush();self.p.stdin.close();assert self.p.wait(timeout=10)==0
