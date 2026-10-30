"""Independent physical replay and slow canonical passage discovery."""
def inv(p):
 z=[0]*len(p)
 assert sorted(p)==list(range(len(p)))
 for i,x in enumerate(p):z[x]=i
 return z

def physical(packet):
 k=packet['key'];n=len(k['deck']);sh=inv(k['S']);actions=[inv(x) for x in k['actions']];total_guards=total_selected=0
 if 'tapes' in k:
  for tape,action in zip(k['tapes'],k['actions']):
   pos=list(range(n))
   for a,b in tape:pos[a],pos[b]=pos[b],pos[a]
   assert [k['S'][x] for x in pos]==action
 def run(seq,decode=False):
  location=inv(k['deck']);queue=[None]*k['d'];history=[];last=None;out=[];guards=selected=0
  for value in seq:
   kind=k['kind'];shift=0 if kind=='K0' else sum(history) if kind=='LF4' else sum(x+1 for x in queue if x is not None);mapping=[]
   for a in range(len(k['read'])):
    site=2*((a+shift)%(n//2)) if kind=='RAIL' else k['read'][(shift-a if kind=='LF4' else a+shift)%len(k['read'])]
    if k['guard'] and last is not None and location[last]==site:site=k['spare'];guards+=1
    mapping.append(site)
   a=mapping.index(location[value]) if decode else value;symbol=value if decode else location.index(mapping[a]);out.append(a if decode else symbol);selected+=int(k['guard'] and mapping[a]==k['spare'])
   old=a if not k['d'] else queue.pop(0);move=sh if old is None else actions[old];location=[move[p] for p in location]
   if k['d']:queue.append(a)
   if kind=='LF4':history=(history+[a])[-3:]
   last=symbol
  return out,guards,selected
 for pt,S in zip(packet['pt'],packet['S']):
  e,g,s=run(pt);assert e==S and run(S,True)[0]==pt;total_guards+=g;total_selected+=s
 assert (total_guards,total_selected)==(packet['guards'],packet['selected_guards'])
 return sum(map(len,packet['pt']))

def discover(S):
 cuts=[]
 for i,a in enumerate(S):
  vals=[0]
  for b in S[:i]:
   d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   vals.append(d)
  cuts.append(max(vals))
 out=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]
   for offset in range(1-len(a),len(b)):
    lo=max(cuts[i],cuts[j]-offset,0,-offset);hi=min(len(a),len(b)-offset)
    if hi-lo<24:continue
    previous=-1
    for start in range(lo,hi):
     f={};reverse={};end=start;eq=0
     while end<hi:
      x,y=a[end],b[end+offset]
      if (x in f and f[x]!=y) or (y in reverse and reverse[y]!=x):break
      f[x]=y;reverse[y]=x;eq+=x==y;end+=1
     length=end-start
     if end!=previous and length>=24 and 4*eq<=length and length-len(f)>=3:
      out.append(dict(i=i,j=j,start=start,end=end,other_start=start+offset,other_end=end+offset,offset=offset,length=length,strength=length-len(f),distinct=len(f),literal_equalities=eq,arrows=[list(x) for x in sorted(f.items())]))
     previous=end
 return out
