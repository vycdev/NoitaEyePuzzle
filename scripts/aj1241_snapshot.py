"""Small progress-only view; never opens evaluator answers or partial plaintext."""
from aj1241_common import *

def main():
 active={}
 for line in(R/'CHILDREN1241.jsonl').read_text().splitlines():
  x=json.loads(line)
  if x['action']=='launch':active[x['pid']]=x
  else:active.pop(x['pid'],None)
 out=[]
 for x in active.values():
  p=G/'runs'/x['label']/'output.txt.progress';op=p.with_name('output.txt');status='RUNNING'
  if op.exists():
   with op.open()as f:status=f.readline().split(' ',1)[0].strip()or'FINALIZING'
  out.append(dict(call=x['label'],cap=x['cap'],saved_status=status,progress=p.read_text().strip()if p.exists()else'initializing'))
 print(json.dumps(dict(utc=utc(),active=out,pilot_complete=(R/'PILOT1241.json').exists()),separators=(',',':')))
if __name__=='__main__':main()
