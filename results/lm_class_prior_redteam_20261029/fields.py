import json

def selected(path,allow):
 s=path.read_text(); dec=json.JSONDecoder(); i=0;out={}; keys=[]
 def ws(i):
  while i<len(s) and s[i].isspace():i+=1
  return i
 i=ws(i); assert s[i]=='{';i+=1
 while True:
  i=ws(i)
  if s[i]=='}':break
  key,i=dec.raw_decode(s,i); keys.append(key);i=ws(i);assert s[i]==':';i=ws(i+1)
  if key in allow:
   val,i=dec.raw_decode(s,i);out[key]=val
  else:
   # Skip a JSON value lexically, without constructing its contents.
   start=i; depth=0;inside=False;escaped=False
   while i<len(s):
    c=s[i]
    if inside:
     if escaped:escaped=False
     elif c=='\\':escaped=True
     elif c=='"':inside=False
    elif c=='"':inside=True
    elif c in '[{':depth+=1
    elif c in ']}':
     if depth==0:break
     depth-=1
    elif c==',' and depth==0:break
    i+=1
   assert i>start
  i=ws(i)
  if s[i]==',':i+=1
  else:assert s[i]=='}';break
 return keys,out
if __name__=='__main__':
 from pathlib import Path
 p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lm_source_prior_margin_20261029/generated/case_212000100.json');print(selected(p,set())[0])
