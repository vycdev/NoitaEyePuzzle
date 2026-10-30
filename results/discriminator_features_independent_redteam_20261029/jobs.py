"""Freeze matched-group seeds; groups preserve step320's language selector."""
import json,sys
from pathlib import Path
ARMS=['K0','LF4','LF3','TB3','FA16','SR12','TB3-S90','K0-independent']
def make(base,n):
 selected=[]
 for lang in ('en','fi'):
  i=0
  while sum(x[1]==lang for x in selected)<n//2:
   trial=base+i;i+=1
   if ('en' if trial%9<3 else 'fi')==lang:selected.append((trial,lang))
 return [{'id':arm,'trial':trial,'group':g} for g,(trial,lang) in enumerate(selected) for arm in ARMS]
if __name__=='__main__':
 base,n=int(sys.argv[1]),int(sys.argv[2]);Path(sys.argv[3]).write_text(json.dumps(make(base,n),indent=2)+'\n')
