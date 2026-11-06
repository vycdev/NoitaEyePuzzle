"""Allowed per-codebook arm, with persisted explicit blocked-key exhaustion."""
from fs1124_solver import *
def packet(model,ct,D,n,switch):
 rows=[' '.join(str((s+d)%n) for d in D) for s in range(n)]+[str(len(ct))]+[str(len(row))+' '+' '.join(map(str,row)) for row in ct]+[str(switch)]+[' '.join(map(str,chart(model,b,n))) for b in range(len(ct))]+['0 0']
 return '\n'.join(rows)+'\n'
def native(model,ct,D,label,n,switch,cap,block=None):
 start=time.monotonic();op=G/f'outputs/{label}.native.json';kp=G/f'outputs/{label}.keys.jsonl';ip=G/f'inputs/{label}.txt';ip.write_text(packet(model,ct,D,n,switch))
 cmd=[str(G/'census'),model,'free',str(max(.001,cap)),str(2**20),str(n),str(len(D)),'',str(kp)]
 if block:cmd.append(str(block))
 try:
  proc=subprocess.run(cmd,input=ip.read_text(),text=True,capture_output=True,timeout=max(.01,cap)+2)
  obj=json.loads(proc.stdout);obj.update(returncode=proc.returncode,stderr=proc.stderr)
 except BaseException as e:obj=dict(status='CAPPED',reason=repr(e),accepted_keys=0)
 obj.update(seconds=time.monotonic()-start,input=pin(ip),all_keys=pin(kp) if kp.exists() else None);write(op,obj);return obj

def hybrid(model,rung,ct,label,n=83,A=27,switch=49,cap=240,blocked_recheck=True,score=False):
 start=time.monotonic();books=books_for(model,rung,n,A);kp=G/f'outputs/{label}.keys.jsonl';calls=[];count=0;complete=True;best=None;order=None
 with kp.open('w') as dest:
  for h,D in enumerate(books):
   if time.monotonic()-start>=cap:complete=False;break
   base=label+f'_h{h}';o=native(model,ct,D,base,n,switch,cap-(time.monotonic()-start));calls.append(dict(h=h,pass_kind='enumerate',result=pin(G/f'outputs/{base}.native.json')))
   if o['status']!='COMPLETE':complete=False;break
   records=[json.loads(z) for z in (ROOT/o['all_keys']['path']).read_text().splitlines()]
   for w in records:
    w['D']=list(D);dest.write(json.dumps(w,separators=(',',':'))+'\n');count+=1
    if score:
     val=score_text(w['text'],A);cand=(-val,sum(w['text'],[]),w['key'],w['naming'],w['D'])
     if order is None or cand<order:order=cand;best=dict(w,log_likelihood=val)
   if blocked_recheck:
    bp=G/f'inputs/{base}.blocks.txt';bp.write_text(''.join(' '.join(map(str,[w['key']]+w['naming']))+'\n' for w in records))
    o2=native(model,ct,D,base+'_nogood',n,switch,cap-(time.monotonic()-start),bp);calls.append(dict(h=h,pass_kind='explicit_nogood',blocked=len(records),result=pin(G/f'outputs/{base}_nogood.native.json')))
    if o2['status']!='COMPLETE' or o2['accepted_keys']!=0:complete=False;break
 status='COMPLETE' if complete and len(calls)==len(books)*(2 if blocked_recheck else 1) else 'CAPPED'
 out=dict(status=status,reason=None if status=='COMPLETE' else 'outer-value arm incomplete',accepted_keys=count,all_keys=pin(kp),calls=calls,selected=best if status=='COMPLETE' else None,seconds=time.monotonic()-start,build_seconds=0,method='per-value1121+explicit blocked-key exhaustion',terminal_status='UNSAT_AFTER_NOGOODS' if status=='COMPLETE' else 'UNKNOWN')
 write(G/f'outputs/{label}.hybrid.json',out);return out

def literal_union(model,rung,ct,cap=240,n=83,A=27,switch=49,facts=None):
 start=time.monotonic();facts=physical_facts(ct,switch,n) if facts is None else facts;books=books_for(model,rung,n,A);calls=[];witness=None
 for h,D in enumerate(books):
  remain=cap-(time.monotonic()-start)
  if remain<=0:break
  rows=[f'{n} {A} {len(ct)}',' '.join(map(str,D))]+[' '.join(map(str,chart(model,b,n))) for b in range(len(ct))]+[str(len(facts))]+[' '.join(map(str,f['edge'])) for f in facts]
  text='\n'.join(rows)+'\n'
  try:o=json.loads(subprocess.check_output([str(G/'literal'),str(remain)],input=text,text=True,timeout=remain+2))
  except BaseException as e:o=dict(status='CAPPED',reason=repr(e))
  calls.append(dict(h=h,**o))
  if o['status']=='SAT':witness=dict(D=D,**o);break
  if o['status']!='UNSAT':break
 return dict(status='SAT' if witness else 'UNSAT' if len(calls)==len(books) and all(c['status']=='UNSAT' for c in calls) else 'UNKNOWN',reason=None,keys=[],seconds=time.monotonic()-start,calls=calls,witness=witness,encoding='Independent literal forward-step walk and forward charts; separate finite DFS solver')
