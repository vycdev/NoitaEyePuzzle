"""Raw-Eye I/O fence. A blocked request never reaches the underlying opener."""
import builtins,io,os,pathlib
EYE=str(pathlib.Path(__file__).resolve().parents[2]/'data/derived/messages.json')
class EyeFence:
 def __init__(self,allow=False):self.allow=allow;self.requests=0;self.open_calls=0
 def __enter__(self):
  self.old_builtin=builtins.open;self.old_io=io.open
  def wrap(opener):
   def guarded(file,*args,**kwargs):
    try:is_eye=os.path.abspath(os.fspath(file))==EYE
    except TypeError:is_eye=False
    if is_eye:
     self.requests+=1
     if not self.allow or self.open_calls>=1:raise PermissionError('raw Eye forbidden in this phase, or already attempted')
     self.open_calls+=1
    return opener(file,*args,**kwargs)
   return guarded
  builtins.open=wrap(self.old_builtin);io.open=wrap(self.old_io);return self
 def __exit__(self,*args):builtins.open=self.old_builtin;io.open=self.old_io
