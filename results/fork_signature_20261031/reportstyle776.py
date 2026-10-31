print('776_REPORT_STYLE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import re

def style(text):
 out=[];previous_list=False
 for line in text.splitlines():
  is_list=bool(re.match(r'^\s*(?:[-*+]\s|\d+\.\s)',line))
  if is_list and out and out[-1]and not previous_list:out.append('')
  previous_list=is_list
  if not line.startswith('|'):
   kept=[]
   def protect(m):kept.append(m.group());return '\x01'+chr(0xE000+len(kept)-1)+'\x02'
   pattern=r'\[[^\]]*\]\([^)]*\)|[A-Za-z0-9_]+\.(?:py|jsonl?|md|cpp|cjs|dylib|txt)\b|\b\d+(?:\.\d+)?e[+-]?\d+\b|(?<!\w)[A-Z][A-Z0-9_]*(?!\w)'
   line=re.sub(pattern,protect,line)
   line=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])|(?<=[a-z])(?=[A-Z])',' ',line)
   for i,value in enumerate(kept):line=line.replace('\x01'+chr(0xE000+i)+'\x02',value)
   line=line.replace('branch.62,208','branch. 62,208')
  out.append(line)
 return '\n'.join(out)+'\n'
