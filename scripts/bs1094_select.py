"""Unchanged frozen English selection for Noita puzzle class sets."""
from bs1094_common import *
TABLE=ROOT/'generated/fs1076/selector27.bin'
def scores(texts,label):
 ip=G/f'outputs/{label}.score_input.txt';op=G/f'outputs/{label}.scores.txt'
 with ip.open('w') as f:
  f.write('9 '+' '.join(map(str,L))+'\n')
  for pt in texts:
   f.write(''.join(chr(97+a) for row in pt for a in row)+' '+''.join(chr(97+row[0]) for row in pt)+'\n')
 with ip.open() as f,op.open('w') as g:
  subprocess.run([str(G/'score'),str(TABLE),'27','5'],stdin=f,stdout=g,check=True)
 vals=[float(x) for x in op.read_text().splitlines()];assert len(vals)==len(texts);return vals

def ranked(obj,label):
 if obj['status']!='COMPLETE':return dict(status='UNRESOLVED',selected=None),[]
 ws=obj['witnesses']
 if not ws:return dict(status='EMPTY',selected=None),[]
 vals=scores([w['text'] for w in ws],label)
 order=sorted(range(len(ws)),key=lambda i:(-vals[i],ws[i]['text'],ws[i]['naming']))
 ranks=G/f'outputs/{label}.ranks.json';write(ranks,[dict(rank=k+1,index=i,score=vals[i]) for k,i in enumerate(order)])
 sp=G/f'outputs/{label}.selection.json';write(sp,dict(selected=ws[order[0]],index=order[0],score=vals[order[0]],top5=[ws[i] for i in order[:5]]))
 return dict(status='SELECTED',selected=pin(sp),classes=len(ws),ranks=pin(ranks),score=vals[order[0]],gap_runnerup=vals[order[0]]-vals[order[1]] if len(order)>1 else None),order
