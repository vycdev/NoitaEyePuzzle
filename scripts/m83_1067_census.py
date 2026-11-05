from m83_1067_common import *
class Census:
 def __init__(self,a):
  self.a=a;self.closed=False;self.p=subprocess.Popen([str(G/'m83_1067_census'),str(G/f'tables/A{a}.actions'),'-'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1)
 def call(self,name,p,category,entry=None):
  assert p['a']==self.a
  ip=G/f'inputs/{name}.in';op=G/f'outputs/{name}.json';assert not ip.exists()and not op.exists(),('completed calls are never repeated',name)
  ip.write_text(encode(p));start=time.monotonic();self.p.stdin.write(ip.read_text());self.p.stdin.flush()
  if not select.select([self.p.stdout],[],[],p.get('cap',60)+15)[0]:raise TimeoutError(name)
  line=self.p.stdout.readline();assert line,('census child ended',self.p.poll(),self.p.stderr.read())
  op.write_text(line);v=json.loads(line);assert v['status']=='ROOT_CENSUS'and v['words']==len(p.get('domains',[range(self.a),range(self.a)])[0])*len(p.get('domains',[range(self.a),range(self.a)])[1]),(name,v)
  assert v['language_evaluations']==v['naming_branches']==v['key_outputs']==0
  row=dict(name=name,category=category,entry=entry,A=self.a,input=pin(ip),output=pin(op),wall_seconds=time.monotonic()-start,**v)
  with(G/'CALLS1067.jsonl').open('a')as f:f.write(canon(row)+'\n')
  return row
 def close(self):
  if self.closed:return
  self.closed=True;self.p.stdin.close()
  try:self.p.wait(timeout=10)
  finally:
   if self.p.poll()is None:self.p.terminate();self.p.wait(timeout=10)
  assert self.p.returncode==0,self.p.stderr.read()
 def __enter__(self):return self
 def __exit__(self,*args):self.close()
