"""Complete union of exact fixed-codebook censuses; caps never selected."""
from wd1121_widen import *
def packet_d(model,ct,D,n=83,switch=49):
 rows=[' '.join(str((s+d)%n) for d in D) for s in range(n)]
 rows += [str(len(ct))]+[str(len(row))+' '+' '.join(map(str,row)) for row in ct]
 rows += [str(switch)]+[' '.join(map(str,chart(model,b,n))) for b in range(len(ct))]+['0 0']
 return '\n'.join(rows)+'\n'
def solve_d(model,ct,D,label,n=83,switch=49,cap=30,limit=2**20,score=False):
 ip=G/f'inputs/{label}.txt';op=G/f'outputs/{label}.json';kp=G/f'outputs/{label}.keys.jsonl';ip.write_text(packet_d(model,ct,D,n,switch))
 args=[str(G/'census'),model,'free',str(cap),str(limit),str(n),str(len(D)),str(G/'selector27.bin') if score else '',str(kp)]
 start=time.monotonic()
 try:
  with op.open('w') as f:p=subprocess.run(args,input=ip.read_text(),text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+3)
  assert p.returncode==0,p.stderr;obj=read(op)
 except subprocess.TimeoutExpired:obj=dict(status='UNRESOLVED_EXTERNAL_CAP',accepted_keys=0,witnesses=[],selected=None);write(op,obj)
 if obj['status']!='COMPLETE':obj['selected']=None;write(op,obj)
 if not kp.exists():kp.write_text('')
 call=dict(model=model,label=label,n=n,A=len(D),switch=switch,D=list(D),cap=cap,key_cap=limit,status=obj['status'],accepted_keys=obj['accepted_keys'],seconds=time.monotonic()-start,input=pin(ip),output=pin(op),all_keys=pin(kp))
 return obj,call
def solve_wide(model,family,count,ct,label,n=83,A=27,switch=49,cap=20,limit=2**20,score=False):
 books=catalogue(model,family,n,A)[:count];assert len(books)==count;start=time.monotonic();accepted=0;calls=[];best=None;order=None;status='COMPLETE';kp=G/f'outputs/{label}.wide.keys.jsonl';op=G/f'outputs/{label}.wide.json'
 with kp.open('w') as keys:
  for h,D in enumerate(books):
   remain=cap-(time.monotonic()-start)
   if remain<=0:status='UNRESOLVED_TIME';break
   obj,c=solve_d(model,ct,D,label+f'_h{h}',n,switch,min(remain,cap),limit-accepted,score);calls.append(c)
   if c['status']!='COMPLETE':status=c['status'];break
   accepted+=obj['accepted_keys']
   with (ROOT/c['all_keys']['path']).open() as f:
    for line in f:
     w=json.loads(line);w.update(hidden=h,D=list(D));keys.write(json.dumps(w,separators=(',',':'))+'\n')
   w=obj.get('selected')
   if w:
    candidate=(-obj['best_score'],sum(w['text'],[]),w['key'],w['naming'],h)
    if order is None or candidate<order:order=candidate;best=dict(w,hidden=h,D=list(D))
   if accepted>=limit and h<count-1:status='UNRESOLVED_STORAGE';break
 if time.monotonic()-start>cap:status='UNRESOLVED_TIME'
 obj=dict(status=status,accepted_keys=accepted,completed_hidden=sum(c['status']=='COMPLETE' for c in calls),total_hidden=count,selected=best if status=='COMPLETE' else None,best_score=-order[0] if order else None,witnesses=[],seconds=time.monotonic()-start,all_keys=pin(kp),calls=calls)
 write(op,obj);call=dict(model=model,family=family,count=count,label=label,status=status,accepted_keys=accepted,seconds=obj['seconds'],completed_hidden=obj['completed_hidden'],output=pin(op),all_keys=pin(kp))
 with (G/'calls.jsonl').open('a') as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 print('WIDE',label,status,accepted,obj['completed_hidden'],round(obj['seconds'],3),flush=True);return obj,call
