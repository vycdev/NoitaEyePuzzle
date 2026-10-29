import json,sys,time,itertools,collections,importlib.util
from pathlib import Path
P=Path(__file__).resolve().parent; G=P/'generated'
spec=importlib.util.spec_from_file_location('s',P/'step190.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
def direct(S):
 cuts=[]
 for i,a in enumerate(S):
  vals=[0]
  for b in S[:i]:
   k=0
   while k<min(len(a),len(b)) and a[k]==b[k]:k+=1
   vals.append(k)
  cuts.append(max(vals))
 hits=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   x,y=S[i],S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
    if hi-lo<24:continue
    last=-1
    for start in range(lo,hi):
     m={};inv={}; lit=0;end=start
     while end<hi:
      a=x[end];b=y[end+off]
      if (a in m and m[a]!=b) or (b in inv and inv[b]!=a):break
      m[a]=b;inv[b]=a;lit+=a==b;end+=1
     if end>last and end-start>=24 and 4*lit<=end-start and end-start-len(m)>=3:hits.append((i,j,off,start,end,tuple(sorted(m.items()))))
     last=max(last,end)
 return hits
def normalized(h):return (h['i'],h['j'],h['offset'],h['start'],h['end'],tuple(sorted(map(tuple,h['arrows']))))
def main():
 t=time.monotonic();ps=[json.loads(x) for x in (G/'pilot_input.jsonl').open()];hh=[json.loads(x) for x in (G/'pilot_detected.jsonl').open()];out=[]
 for z,h in zip(ps,hh):
  a=direct(z['S']);b=list(map(normalized,h['H']));assert a==b,(z['_cohort'],z['_index'],len(a),len(b)); groups=s.analyze(z,h['H']);out.append({'cohort':z['_cohort'],'index':z['_index'],'hits':len(a),'groups':len(groups)})
 (P/'PILOT_DIRECT.json').write_text(json.dumps({'packets':out,'seconds':time.monotonic()-t,'status':'PASS'},indent=2)+'\n')
if __name__=='__main__':main()
