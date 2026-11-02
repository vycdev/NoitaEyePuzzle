"""Runtime capability fence for the pre-text planner (no static analysis)."""
from common881 import *
import builtins,io

def execute(function,*args,**kwargs):
 from reuse881 import SB,SB871
 allowed={ROOT/p for p in ['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json']}
 oldopen,oldio=builtins.open,io.open;oldsource,oldsource2=SB.generate,SB871.generate;oldlib,oldlib2=SB.LIB,SB871.LIB
 def deny_source(*a,**k):raise AssertionError('PRETEXT_SOURCE_READ')
 class DeniedSource:
  sample759=staticmethod(deny_source)
 def checked_opener(original):
  def checked(path,*a,**k):
   if not isinstance(path,int):assert Path(path).resolve()in allowed,'PRETEXT_FILE_READ'
   return original(path,*a,**k)
  return checked
 try:
  SB.generate=SB871.generate=deny_source;SB.LIB=SB871.LIB=DeniedSource();builtins.open=checked_opener(oldopen);io.open=checked_opener(oldio)
  return function(*args,**kwargs)
 finally:builtins.open=oldopen;io.open=oldio;SB.generate=oldsource;SB871.generate=oldsource2;SB.LIB=oldlib;SB871.LIB=oldlib2
