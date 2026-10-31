"""Input-only pinned adapter: only N,A,m,scale and required F can vary."""
import importlib.util,sys,os
from runtime749 import ROOT

def module(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m

def install():
 code=ROOT/'generated/code';sys.path.insert(0,str(code))
 core=module('core738',code/'core738.py');core.ROOT=ROOT
 c=module('common555',code/'common555.py');c.ROOT=ROOT
 c.load=lambda path,name:module(name,code/'model518.py')
 c.install();c.history();os.environ['TMPDIR']=str(ROOT/'generated/tmp');return c

def parameters(N,A,m,scale):
 c=install();p=c.history().old.params(N,a=A);p['f']=max(A,N//2);p['m']=m;p['lengths']=[v*scale for v in p['lengths']];return p

def make_case(N,A,m,scale,tag,audit=False):
 c=install();old=c.history().old;p=old.params(N,a=A);p['f']=max(A,N//2);p['m']=m;p['lengths']=[v*scale for v in p['lengths']]
 counts=[]
 if audit:
  # Trace only acceptance of each action; RNG and constructor remain byte-identical.
  import inspect
  lines,start=inspect.getsourcelines(old.make_key);line=start+next(i for i,s in enumerate(lines) if 'actions.append(U)' in s)
  def trace(frame,event,arg):
   if frame.f_code is old.make_key.__code__ and event=='line' and frame.f_lineno==line:counts.append(frame.f_locals['attempt']+1)
   return trace
  sys.settrace(trace)
 try:packet,answer=old.plant(p,tag)
 finally:
  if audit:sys.settrace(None)
 return dict(tag=tag,params=p,ciphertext=packet['ciphertext']),answer,dict(key_action_attempts=counts,source_attempts=answer['attempts'])
