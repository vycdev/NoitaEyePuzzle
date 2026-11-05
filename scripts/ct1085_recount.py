"""Independent literal puzzle replay. No solver or production encoder imported."""
from ct1085_common import *
from functools import lru_cache
@lru_cache(None)
def literal_steps(m,n,A):
 if n==83 and m.endswith('_JUMP'):
  choices=sorted([x for x in range(2,83)if x<53 or x>57],key=lambda x:((x*x+3*x)%83,x));return [1]+choices[:A-1]
 return list(range(1,A+1))
@lru_cache(None)
def literal_chart(m,body,n):
 family=m.split('_')[0];local=list(range(n))
 if body==0:return local
 if family=='TRIAD':
  for k in range(n//3):
   if body==1 and k!=0:continue
   if body!=1 and(k*k+5*body*k+body)%13>=8:continue
   j=3*k;local[j:j+3]=[j+1,j+2,j]
 else:
  starts=[7*body%(n-1)]if family=='SLEEVE'else[0]if body==1 else[2*k for k in range(n//2)if(k*k+3*body*k+body*body)%11<6]
  for j in starts:local[j],local[j+1]=local[j+1],local[j]
 return [(v+(28 if n==83 else n//2))%n for v in local]

def literal(m,q,pt,naming,n=83,A=27,switch=49):
 delta=literal_steps(m,n,A);out=[]
 for b,text in enumerate(pt):
  state=q;row=[];p=literal_chart(m,b,n)
  for t,a in enumerate(text):
   assert 0<=a<A;state=(state+delta[a])%n;row.append(naming[state if t<switch else p[state]])
  out.append(row)
 return out

def parse_call(c):
 it=iter(map(int,(ROOT/c['input']['path']).read_text().split()));n=c['n'];A=c['A'];table=[[next(it)for _ in range(A)]for _ in range(n)];ct=[[next(it)for _ in range(next(it))]for _ in range(next(it))];sw=next(it);charts=[[next(it)for _ in range(n)]for _ in ct];assert list(it)==[];D=literal_steps(c['model'],n,A)
 assert table==[[(x+d)%n for d in D]for x in range(n)];assert charts==[literal_chart(c['model'],b,n)for b in range(len(ct))];assert sw==c['switch'];return ct

def stream_witnesses(path):
 # Native outputs are one JSON object; stream the only potentially large array.
 with Path(path).open()as f:
  buf=f.read(65536);tag='"witnesses":[';k=buf.index(tag)+len(tag);header=json.loads(buf[:k]+' ]}');yield header
  buf=buf[k:];dec=json.JSONDecoder()
  while True:
   buf=buf.lstrip(' \n\r\t,')
   if buf.startswith(']'):break
   try:w,end=dec.raw_decode(buf)
   except ValueError:
    more=f.read(65536);assert more,'TruncatedJSON';buf+=more;continue
   yield w;buf=buf[end:]

def scalar(w,lp):
 value=0.
 for row in w['text']:
  for t in range(len(row)):
   n=min(t+1,5);index=0
   for a in row[t-n+1:t+1]:index=27*index+a
   value+=float(lp[sum(27**k for k in range(1,n))+index])
 return value

def conflicts(m,truth,child):
 out=[]
 for q in range(83):
  canonical=literal(m,q,truth,list(range(83)));forward={};back={};bad=None
  for b,(r,s)in enumerate(zip(canonical,child)):
   for t,(x,y)in enumerate(zip(r,s)):
    if x in forward and forward[x]!=y or y in back and back[y]!=x:
     bad=dict(body=b,offset=t,site=x,label=y,previous_label=forward.get(x),previous_site=back.get(y));break
    forward[x]=y;back[y]=x
   if bad:break
  if bad is None:return None
  out.append(dict(q=q,first_bijection_conflict=bad))
 return dict(all83resets=True,conflicts=out,scope='Exact literal encoding of the entire parent plaintext under each reset; a conflicting function or inverse value excludes every global naming.')

def seal_order(*paths):
 commits=[]
 for p in paths:
  v=subprocess.check_output(['git','log','--diff-filter=A','--format=%H','--',str(Path(p).relative_to(ROOT))],text=True).splitlines();assert v;commits.append(v[-1])
 assert len(set(commits))==len(commits)
 for a,b in zip(commits,commits[1:]):assert subprocess.run(['git','merge-base','--is-ancestor',a,b]).returncode==0
 return commits

def null_properties(parent,child,cert):
 assert list(map(len,parent))==list(map(len,child))==L
 assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child))
 assert all(parent[b][t]==child[b][t]for b,ps in enumerate(cert['fixed_positions'])for t in ps)
 assert not any(a==b for row in child for a,b in zip(row,row[1:]))
 assert pattern(sum(child,[]))!=pattern(sum(parent,[]))
 assert all(lcp(child[i],child[j])==k for i,j,k in TREE)
 assert [a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK
 for h in cert['detected_blocks']:
  assert pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])

def main():
 clock('stage5_recount_before');calls=[json.loads(s)for s in(G/'calls1085.jsonl').read_text().splitlines()];assert len(calls)==len({z['label']for z in calls});statuses=collections.Counter();chars=witnesses=0;hashes={}
 for c in calls:
  for k in ['binary','input','output']:
   z=c[k];p=ROOT/z['path']
   if z['path']not in hashes:hashes[z['path']]=sha(p)
   assert hashes[z['path']]==z['sha256'],z['path']
  rows=stream_witnesses(ROOT/c['output']['path']);head=next(rows);assert head['status']==c['status'];statuses[head['status']]+=1;ct=None;count=0
  for w in rows:
   if ct is None:ct=parse_call(c)
   assert sorted(w['naming'])==list(range(c['n']))and 0<=w['key']<c['n'];assert literal(c['model'],w['key'],w['text'],w['naming'],c['n'],c['A'],c['switch'])==ct;count+=1;witnesses+=1;chars+=sum(map(len,ct))
  assert count==c['witnesses'];print('RECOUNT_CALL',c['label'],count,flush=True)
 # Every full supplied-key control truth also gets independent literal replay.
 for name in ['CONTROLS1085.json','CONTROLS_JUMP1085.json']:
  for z in read(R/name)['full']:
   x=read(ROOT/z['artifact']['path']);assert literal(x['model'],x['q'],x['text'],x['naming'])==x['ciphertext'];witnesses+=1;chars+=1027
 import numpy as np
 lp=np.memmap(ROOT/read(OLD/'SELECTOR1076.json')['table']['path'],dtype='<f8',mode='r');grades=[];certificates=residuals=0
 for p in sorted(R.glob('*_GRADE1085.json')):
  grade=read(p);m=grade['model'];phase=grade['phase'];ip=R/f'{m}_{phase}_INPUT_SEAL1085.json';op=R/f'{m}_{phase}_OUTPUT_SEAL1085.json';ins=read(ip);outs=read(op)['calls'];passes=0
  for e,old in zip(ins['cases'],grade['rows']):
   for k in ['plant','answer','null','certificate']:assert sha(ROOT/e[k]['path'])==e[k]['sha256']
   ans=read(ROOT/e['answer']['path']);ct=read(ROOT/e['plant']['path'])['ciphertext'];truth=ans['plaintext'];assert literal(m,ans['key'],truth,ans['naming'])==ct;witnesses+=1;chars+=1027
   pc=next(z for z in outs if z['i']==e['i']and z['kind']=='plant');nc=next(z for z in outs if z['i']==e['i']and z['kind']=='null');o=read(ROOT/pc['call']['output']['path']);no=read(ROOT/nc['call']['output']['path']);selected=read(ROOT/pc['selection']['path'])['selected'];ws=o['witnesses'];expected=min(ws,key=lambda w:(-scalar(w,lp),w['text'],w['key'],w['naming']))if o['status']=='COMPLETE'and ws else None;assert expected==selected
   texts={tuple(map(tuple,w['text']))for w in ws};true=tuple(map(tuple,truth))in texts;correct=sum(a==b for r,s in zip(truth,selected['text'])for a,b in zip(r,s))if selected else 0;cert=o['status']=='COMPLETE'and true and bool(selected)and literal(m,selected['key'],selected['text'],selected['naming'])==ct;success=cert and correct>=1007 and(len(texts)!=1 or correct==1027)and e['facts']['pass'];diff=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(truth,selected['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]if selected else[];rank=1+sum(scalar(w,lp)>scalar(dict(text=truth),lp)for w in ws)if o['status']=='COMPLETE'and true else None
   assert old['correct']==correct and old['success']==success and old['residuals']==(diff if cert else[])and old['true_class_rank']==rank;assert old['null_silent']==(no['status']=='COMPLETE'and not no['witnesses']);passes+=success;residuals+=len(diff)
   child=read(ROOT/e['null']['path'])['ciphertext'];cc=read(ROOT/e['certificate']['path']);null_properties(ct,child,cc);assert cc['parent_plaintext_exclusion']==conflicts(m,truth,child);certificates+=1
  assert grade['successes']==passes and grade['passed']==(passes>=3 and all(r['null_silent']for r in grade['rows']));grades.append(dict(model=m,phase=phase,successes=passes,seals=seal_order(ip,op,p)))
 eyes=[]
 for p in sorted(R.glob('*_EYE_ACCESS1085.json')):
  m=p.name.removesuffix('_EYE_ACCESS1085.json');a=read(p);assert a['parent_calls']in[0,1];result=read(R/f'{m}_EYE1085.json');ni=read(R/f'{m}_EYE_NULL_INPUT_SEAL1085.json');no=read(R/f'{m}_EYE_NULL_OUTPUT_SEAL1085.json');parent=read(G/f'inputs/eye_{m}.json')['ciphertext'];assert len(ni['nulls'])==len(no['calls'])==4
  for i,o in zip(ni['nulls'],no['calls']):
   null_properties(parent,read(ROOT/i['input']['path'])['ciphertext'],read(ROOT/i['certificate']['path']));out=read(ROOT/o['call']['output']['path']);assert o['empty']and out['status']=='COMPLETE'and not out['witnesses']
  eyes.append(dict(model=m,parent_calls=a['parent_calls'],verdict=result['verdict'],classes=result['classes'],nulls_empty=4,seals=seal_order(R/f'{m}_gate_GRADE1085.json',R/f'{m}_EYE_NULL_OUTPUT_SEAL1085.json',R/f'{m}_EYE_CLASS_SEAL1085.json')))
 # Explain the frozen detector power failure without changing its decision.
 power=[]
 for p in sorted((G/'diagnosis').glob('power*.json')):
  x=read(p);checks=[]
  for i,s,j,t,n in x['copies']:
   l=x['ciphertext'][i][s:s+n];r=x['ciphertext'][j][t:t+n];eq=pattern(l)==pattern(r);assert eq
   checks.append(dict(equal_partition=eq,richness=n-len(set(l)),literal=sum(a==b for a,b in zip(l,r)),rich_pass=n-len(set(l))>=3,literal_pass=4*sum(a==b for a,b in zip(l,r))<=n))
  power.append(dict(seed=x['seed'],guaranteed_partitions=len(checks),richness_fail=sum(not z['rich_pass']for z in checks),literal_fail=sum(not z['literal_pass']for z in checks),eligible_core_filters=sum(z['rich_pass']and z['literal_pass']for z in checks)))
 write(R/'RECOUNT1085.json',dict(status='PASS',calls=len(calls),statuses=dict(statuses),witnesses=witnesses,reencrypted_characters=chars,grades=grades,residual_coordinates=residuals,parent_text_exclusion_certificates=certificates,reset_conflicts=83*certificates,eye=eyes,power_explanation=power,independence='Separate literal public jump/chart construction; no search, inverse or production encoder imported. Every retained witness including capped interval engineering outputs re-encrypts. Empty Eye search is not rerun.'))
 clock('stage5_recount_complete',witnesses=witnesses,characters=chars);checkpoint('independently replay every witness grade equivalence and null certificate')
if __name__=='__main__':main()
