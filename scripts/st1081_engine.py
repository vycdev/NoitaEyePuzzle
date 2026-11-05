"""Explicit-table adapter to the preserved1079 graph search."""
from st1081_models import *
from st1081_nulls import source_join,make_null,opening_ok,windows,shifted_pairs
from st1081_readability import model
FIXED=['NOMOQR','LENSGRAY','STARFIVE','MATRIXCARRY','NOMOXOR','LENSRAY','TERNARY','ROWSHEAR','LENSREV']
def packet(ct):return str(len(ct))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in ct)+'\n'
def naming(w,n=83):return w['naming']
def physical(m,q,pt,sig):return encode(m,q,pt,sig)
def score(w):
 lp=model()['lp'];return math.fsum(float(lp[((a*27+b)*27+c)*27+d])for r in w['text']for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))
def select(obj):
 if not obj['witnesses']:return None,None
 ss=[(score(w),w)for w in obj['witnesses']];s,w=min(ss,key=lambda x:(-x[0],x[1]['key'],x[1]['naming'],x[1]['text']));return w,s
def solve(m,ct,label,cap=300,n=83,A=27,limit=65536,binary=None,T=None):
 clock('before_call',machine=m,label=label,cap=cap);ip=G/'inputs'/f'{label}.txt';op=G/'outputs'/f'{label}.json';T=table(m,n,A)if T is None else T;data='\n'.join(' '.join(map(str,row))for row in T)+'\n'+packet(ct);ip.write_text(data);args=[str(binary or G/'fixed'),'TABLE','free',str(cap),str(limit),str(n),str(A)]
 tick=time.monotonic()
 try:p=subprocess.run(args,input=data,text=True,capture_output=True,timeout=cap+8,check=True);obj=json.loads(p.stdout)
 except subprocess.TimeoutExpired:obj=dict(status='UNRESOLVED_EXTERNAL_CAP',witnesses=[])
 write(op,obj);call=dict(machine=m,label=label,cap=cap,n=n,A=A,seconds=time.monotonic()-tick,status=obj['status'],witnesses=len(obj['witnesses']),input=pin(ip),output=pin(op),binary=pin(args[0]))
 with(G/'CALLS1081.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 print('CALL',label,obj['status'],len(obj['witnesses']),round(call['seconds'],3),flush=True);return obj,call

def certify(m,obj,w,ans,ct):
 truth=ans['plaintext'];total=sum(L);complete=obj['status']=='COMPLETE';texts={tuple(map(tuple,x['text']))for x in obj['witnesses']};true=tuple(map(tuple,truth))in texts;correct=sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s))if w else 0;unique=len(texts)==1
 sr=bool(w)and physical(m,w['key'],w['text'],naming(w))==ct;tr=physical(m,ans['key'],truth,ans['naming'])==ct;certified=complete and true and sr and tr;residual=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(truth,w['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]if w else[];rank=None
 if complete and true:
  best={tuple(map(tuple,x['text'])):score(x)for x in obj['witnesses']};ts=best[tuple(map(tuple,truth))];rank=1+sum(s>ts for s in best.values())
 return dict(success=certified and correct>=.98*total and(not unique or correct==total),complete=complete,correct=correct,total=total,exact=correct==total,witnesses=len(obj['witnesses']),distinct_plaintexts=len(texts),true_class_present=true,true_class_rank=rank,selected_reencrypts=sr,planted_reencrypts=tr,residuals_certified=certified,residual_certificate=residual if certified else[],unique_plaintext=unique)
