"""Formatting-only canonical dictionary order, with unchanged numerical values."""
from common701 import *
import ast

def canonical_markdown(path):
 path=pathlib.Path(path);before=path.read_text();out=[]
 for line in before.splitlines():
  cells=line.split('|')
  if line.startswith('|') and len(cells)>3:
   text=cells[-2]
   if text.startswith('{') and text.endswith('}'):
    value=ast.literal_eval(text)
    if isinstance(value,dict) and all(str(k).isdigit() for k in value):cells[-2]=repr(dict(sorted(value.items(),key=lambda x:int(x[0]))))
  out.append('|'.join(cells))
 after='\n'.join(out)+'\n';path.write_text(after);return before!=after

def main():
 changed=[]
 for base in (D,G/'writer_rehearsal'):
  for p in sorted(base.glob('*EXTENDED.md')):
   if canonical_markdown(p):changed.append(str(p.relative_to(D)))
 save('FORMATTING.json',dict(status='CANONICALIZED',formatting_repairs=1,logic_repairs=1,scope='Sort passage-length dictionary display only; JSON and every numerical value unchanged. Apply same formatter to empty rebuild.',changed=changed))

if __name__=='__main__':main()
