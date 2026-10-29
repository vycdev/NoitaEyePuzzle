import json,pathlib
from fields import selected
from study import OLD,ROOT,source
from informed import build
class Text:
 def __init__(self,s):self.s=s
 def read_text(self):return self.s

def object_slice(s,key):
 # Search key only at current object depth, respecting strings and escapes.
 i=1; d=json.JSONDecoder()
 while True:
  while s[i].isspace() or s[i]==',':i+=1
  if s[i]=='}':break
  k,i=d.raw_decode(s,i)
  while s[i].isspace() or s[i]==':':i+=1
  start=i;depth=0;quote=False;esc=False
  while i<len(s):
   c=s[i]
   if quote:
    if esc:esc=False
    elif c=='\\':esc=True
    elif c=='"':quote=False
   elif c=='"':quote=True
   elif c in '[{':depth+=1
   elif c in ']}':
    if depth==0:break
    depth-=1
   elif c==',' and depth==0:break
   i+=1
  if k==key:return s[start:i]
 raise KeyError(key)

def main():
 books=source();maps,_=build(books);out=[]
 for A,base in ((6,212000000),(4,212002000)):
  for i in range(8):
   p=OLD/f'case_{base+100+i}.json';s=p.read_text(); _,truth=selected(Text(s),{'truth'});result=object_slice(s,'result');src=object_slice(result,'source');_,v=selected(Text(src),{'book','language','starts'});x=truth['truth'];starts=v['starts'];book=v['book'];lang=v['language'];
   if len(starts)!=9:raise ValueError('unexpected starts')
   reconstructed=[[maps[lang,A][c] for c in books[book][start:start+len(body)]] for start,body in zip(starts,x)]
   assert reconstructed==x
   out.append({'case':p.stem,'language':lang,'book':book,'starts':starts,'matches':True})
 (ROOT/'COORDINATE_VALIDATION.json').write_text(json.dumps({'plants':out,'matched':len(out)},indent=2)+'\n');print('book coordinates reconstructed',len(out),'plants; paired nulls verified separately')
if __name__=='__main__':main()
