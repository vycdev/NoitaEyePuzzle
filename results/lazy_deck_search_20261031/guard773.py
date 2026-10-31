"""Search process refuses evaluator/regenerator and saved-answer reads."""
import sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DENY=('plant773.py','model518.py','.answer.json','/references/','/truth/','/landscape/','finnish_language_fixture_private')
def allowed(path):return not any(x in str(path) for x in DENY)
def install():
 def audit(event,args):
  if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)) and not allowed(os.fsdecode(args[0])):raise PermissionError('773 input-only search denies evaluator path')
 sys.addaudithook(audit)
