"""Independent literal forward recount; never imports an inverse solver."""
from st1081_common import *

def height(m,s):
 if m=='CYL7':z=s//7
 elif m=='MATRIX9':z=3*(s%9)+(s//9)%3
 elif m=='NOMOQR':z=s*s+3*s
 elif m=='LENSGRAY':z=s^(s//2)
 elif m=='STARFIVE':z=s**3+5*s+1
 elif m=='MATRIXCARRY':z=s//3+2*(s%3)
 elif m=='NOMOXOR':z=s^(2*s)
 elif m=='LENSRAY':z=math.isqrt(83*s)
 elif m=='TERNARY':
  z=0
  while s:z+=s%3;s//=3
 elif m=='ROWSHEAR':z=s%9+2*(s//9)
 elif m=='LENSREV':
  z=0
  for _ in range(5):z=3*z+s%3;s//=3
 else:raise ValueError(m)
 return z

INV_CACHE={}
def literal(m,w,pt,n=83,A=27):
 units=[u for u in range(1,n)if math.gcd(u,n)==1];out=[]
 if n not in INV_CACHE:INV_CACHE[n]={u:next(v for v in range(1,n)if v*u%n==1)for u in units}
 for r in pt:
  s=w['key'];prev=s;row=[]
  for a in r:
   if m=='UNKNOWN':c=w['c'][s]
   else:
    if m=='MEM2':z=(s//7)%A+(prev==0)
    elif m=='P':z=(s//w['parameter_k'])%A
    else:z=height(m,s)%A
    h=units[z%len(units)];c=INV_CACHE[n][h]
   target=(s+(a+1)*c)%n;row.append(w['naming'][target]);prev,s=s,target
  out.append(row)
 return out

def txt_ct(call,memory=False):
 vals=list(map(int,(ROOT/call['input']['path']).read_text().split()));n,A=call.get('n',83),call.get('A',27);start=n*A*(2 if memory else 1);B=vals[start];at=start+1;ct=[]
 for _ in range(B):
  k=vals[at];at+=1;ct.append(vals[at:at+k]);at+=k
 assert at==len(vals);return ct

def json_ct(call):return read(ROOT/call['input']['path'])['ciphertext']
def is_eye(call):return 'eye'in call['label'].lower()

def recount_calls():
 summary=[];totalchars=totalw=0;allcalls=[]
 for filename,kind in [('CALLS1081.jsonl','fixed'),('UNKNOWN_CALLS1081.jsonl','unknown'),('P_CALLS1081.jsonl','P'),('MEMORY_CALLS1081.jsonl','memory')]:
  path=G/filename
  if not path.exists():continue
  calls=[json.loads(line)for line in path.read_text().splitlines()];count=chars=witnesses=0
  for call in calls:
   obj=read(ROOT/call['output']['path']);assert sha(ROOT/call['output']['path'])==call['output']['sha256'];allcalls.append(call);count+=1
   ws=obj['witnesses'];assert len(ws)==call.get('witnesses',call.get('saved_classes'))
   if not ws:
    # COMPLETE EMPTY Eye inputs need no literal replay; retain their sealed pins.
    continue
   ct=txt_ct(call,kind=='memory')if kind in ['fixed','memory']else json_ct(call);m='MEM2'if kind=='memory'else'UNKNOWN'if kind=='unknown'else'P'if kind=='P'else call['machine'];n=call.get('n',83);A=call.get('A',27)
   if kind=='unknown':
    meta=read(ROOT/call['input']['path']);n=meta['n'];A=meta['A']
   if m=='P'and kind=='fixed':
    k=int(re.search(r'_k(\d+)$',call['label'])[1])
   else:k=None
   seen=set()
   for w in ws:
    if k is not None:w={**w,'parameter_k':k}
    key=tuple(map(tuple,w['text']));assert key not in seen;seen.add(key);
    if m=='UNKNOWN':
     assert all(0<v<n and math.gcd(v,n)==1 for v in w['c'])
     if call.get('arm')=='H27':assert all(pow(v,-1,n)<=A for v in w['c'])
    assert len(w['naming'])==n and sorted(w['naming'])==list(range(n));assert literal(m,w,w['text'],n,A)==ct,(filename,call['label']);witnesses+=1;chars+=sum(map(len,w['text']))
  totalchars+=chars;totalw+=witnesses;summary.append(dict(log=filename,calls=count,witnesses=witnesses,characters=chars,complete=sum(v['status']=='COMPLETE'for v in calls),unresolved=sum(v['status']!='COMPLETE'for v in calls)))
 return summary,totalw,totalchars,allcalls

def check_conflicts(m,pt,child,cert):
 assert len(cert)==83
 for q,record in enumerate(cert):
  assert record['q']==q;w=dict(key=q,naming=list(range(83)))
  if m=='P':raise ValueError('Pfixedtablecertneeds generating step table')
  raw=literal(m,w,pt);f={};iv={};bad=None
  for bi,(r,c)in enumerate(zip(raw,child)):
   for t,(s,y)in enumerate(zip(r,c)):
    if s in f and f[s]!=y:bad=dict(q=q,body=bi,offset=t,physical=s,glyph=y,conflicting_glyph=f[s],kind='function');break
    if y in iv and iv[y]!=s:bad=dict(q=q,body=bi,offset=t,physical=s,glyph=y,conflicting_state=iv[y],kind='injectivity');break
    f[s]=y;iv[y]=s
   if bad:break
  assert bad==record,(m,q,bad,record)
 return len(cert)

def verify_edge(pt,ct,cert):
 a,b=cert['first'],cert['second'];assert a['source_rank']!=b['source_rank']
 for p in [a,b]:
  i,t=p['body'],p['offset'];assert t>=1 and pt[i][t]==p['source_rank']and ct[i][t-1:t+1]==cert['edge']
 return 1

def recount_certificates():
 resets=edges=nulls=0
 for co in ['pilot','gate']:
  p=R/f'FIXED_{co}_INPUT_SEAL1081.json'
  if p.exists():
   for group in read(p)['cohorts']:
    for c in group['cases']:
     a=read(ROOT/c['answer']['path']);child=read(ROOT/c['null']['path'])['ciphertext'];cert=read(ROOT/c['certificate']['path']);resets+=check_conflicts(group['machine'],a['plaintext'],child,cert['parent_plaintext_exclusion']);nulls+=1
  for arm in ['H27','C82','P']:
   p=R/f'{arm}_{co}_INPUT_SEAL1081.json'
   if not p.exists():continue
   for c in read(p)['cases']:
    a=read(ROOT/c['answer']['path']);pt=a['plaintext'];w=a['witness'];assert literal('UNKNOWN',w,pt)==read(ROOT/c['plant']['path'])['ciphertext']
    for nr in c['nulls']:
     cert=read(ROOT/nr['certificate']['path']);child=read(ROOT/nr['input']['path'])['ciphertext'];edges+=verify_edge(pt,child,cert['whole_unknown_family_exclusion']);fixed=cert['parent_plaintext_exclusion'];assert len(fixed)==83
     # General table cert replay, preserving its nonzero generated c table.
     for q,record in enumerate(fixed):
      raw=literal('UNKNOWN',{**w,'key':q,'naming':list(range(83))},pt);f={};iv={};bad=None
      for bi,(r,cy)in enumerate(zip(raw,child)):
       for t,(s,y)in enumerate(zip(r,cy)):
        if s in f and f[s]!=y:bad=dict(q=q,body=bi,offset=t,physical=s,glyph=y,conflicting_glyph=f[s],kind='function');break
        if y in iv and iv[y]!=s:bad=dict(q=q,body=bi,offset=t,physical=s,glyph=y,conflicting_state=iv[y],kind='injectivity');break
        f[s]=y;iv[y]=s
       if bad:break
      assert bad==record
     resets+=83;nulls+=1
  for memory_arm in ['MEM2','MEM2V8']:
   p=R/f'{memory_arm}_{co}_INPUT_SEAL1081.json'
   if p.exists():
    for c in read(p)['cases']:
     a=read(ROOT/c['answer']['path'])
     for nr in [dict(input=c['null'],certificate=c['certificate']),*c.get('extra_nulls',[])]:
      child=read(ROOT/nr['input']['path'])['ciphertext'];cert=read(ROOT/nr['certificate']['path']);resets+=check_conflicts('MEM2',a['plaintext'],child,cert['parent_plaintext_exclusion']);nulls+=1
 return dict(synthetic_nulls=nulls,all_reset_first_conflicts=resets,whole_arbitrary_table_two_edge_certificates=edges)

def recount_planted_and_control_keys():
 rows=[]
 def check(m,w,pt,ct,label,arm=None):
  assert literal(m,w,pt)==ct,label
  if 'c'in w:
   assert len(w['c'])==83 and all(1<=c<83 for c in w['c'])
   if arm=='H27':assert all(pow(c,-1,83)<=27 for c in w['c'])
  rows.append(dict(label=label,machine=m,characters=sum(map(len,pt))))
 for co in ['pilot','gate']:
  p=R/f'FIXED_{co}_INPUT_SEAL1081.json'
  if p.exists():
   for group in read(p)['cohorts']:
    for c in group['cases']:
     a=read(ROOT/c['answer']['path']);check(group['machine'],a,a['plaintext'],read(ROOT/c['plant']['path'])['ciphertext'],group['machine']+'_'+co+'_'+str(c['i']))
  for arm in ['H27','C82','P','MEM2','MEM2V8']:
   p=R/f'{arm}_{co}_INPUT_SEAL1081.json'
   if not p.exists():continue
   for c in read(p)['cases']:
    a=read(ROOT/c['answer']['path']);w=a.get('witness',a);m='MEM2'if arm.startswith('MEM2')else'P'if arm=='P'else'UNKNOWN';check(m,w,a['plaintext'],read(ROOT/c['plant']['path'])['ciphertext'],arm+'_'+co+'_'+str(c['i']),arm)
 for name in ['unknown_roundtrip_H27','unknown_roundtrip_C82','price_H27_truth','price_C82_truth','P_price_truth','MEM2_roundtrip','MEM2V8_roundtrip']:
  p=G/'outputs'/f'{name}.json'
  if not p.exists():continue
  a=read(p);w=a.get('witness',a);m='MEM2'if name.startswith('MEM2')else'UNKNOWN';check(m,w,a['plaintext'],a['ciphertext'],name,'H27'if'H27'in name else None)
 return rows

def recount_eye_attestations():
 rows=[]
 for p in sorted(R.glob('*EYE_NULLCERT*_1081.json')):
  cert=read(p);call=cert.get('exact_exhaustion')or cert.get('whole_family_empty_exhaustion')or cert.get('whole_memory_family_empty_exhaustion')or cert.get('whole_family_empty_exhaustion')
  assert call is not None,(p.name,'missing complete empty attestation');assert call['status']=='COMPLETE'and call.get('witnesses',call.get('saved_classes'))==0;obj=read(ROOT/call['output']['path']);assert obj['status']=='COMPLETE'and not obj['witnesses'];assert sha(ROOT/call['output']['path'])==call['output']['sha256'];rows.append(dict(certificate=pin(p),empty_call_output=call['output']))
 return rows

def recount_grades():
 import numpy as np
 lp=np.load(G/'readability27.npy');rows=[]
 def score(w):return math.fsum(float(lp[((a*27+b)*27+c)*27+d])for r in w['text']for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))
 for co in ['pilot','gate']:
  groups=[]
  p=R/f'FIXED_{co}_INPUT_SEAL1081.json'
  if p.exists():groups.extend((r['machine'],r['cases'],read(R/f'{r["machine"]}_{co}_GRADE1081.json'),read(R/f'FIXED_{co}_OUTPUT_SEAL1081.json')['calls'])for r in read(p)['cohorts'])
  for arm in ['H27','C82','P','MEM2','MEM2V8']:
   p=R/f'{arm}_{co}_INPUT_SEAL1081.json'
   if p.exists():groups.append((arm,read(p)['cases'],read(R/f'{arm}_{co}_GRADE1081.json'),read(R/f'{arm}_{co}_OUTPUT_SEAL1081.json')['calls']))
  for m,cases,grade,calls in groups:
   for c,gr in zip(cases,grade['rows']):
    pc=next(v for v in calls if v['i']==c['i']and v['kind']=='plant'and v.get('machine',m)==m);obj=read(ROOT/pc['call']['output']['path']);ans=read(ROOT/c['answer']['path']);ws=obj['witnesses'];truth=ans['plaintext'];selected=read(ROOT/pc['selection']['path'])['selected'];complete=obj['status']=='COMPLETE';texts={tuple(map(tuple,w['text']))for w in ws};present=tuple(map(tuple,truth))in texts;correct=sum(a==b for r,s in zip(truth,selected['text'])for a,b in zip(r,s))if selected else 0;assert correct==gr['correct']and present==gr['true_class_present'];rank=None
    if complete and present:
     vals={tuple(map(tuple,w['text'])):score(w)for w in ws};ts=vals[tuple(map(tuple,truth))];rank=1+sum(v>ts for v in vals.values())
    assert rank==gr['true_class_rank']
    if ws:
     best=min(ws,key=lambda w:(-score(w),w['key'],w['naming'],w['text']));assert selected==best
    residual=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(truth,selected['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]if selected else[]
    if gr['residuals_certified']:assert residual==gr.get('residual_certificate',gr.get('residuals'))
    nullcalls=[v['call']for v in calls if v['i']==c['i']and v['kind']!='plant'and v.get('machine',m)==m];silent=all(v['status']=='COMPLETE'and v.get('witnesses',v.get('saved_classes'))==0 for v in nullcalls)
    if 'null_silent'in gr:assert silent==gr['null_silent']
    cert=complete and present and bool(selected);success=cert and correct>=.98*sum(L)and(len(texts)!=1 or correct==sum(L));assert success==gr['success'];rows.append(dict(machine=m,cohort=co,i=c['i'],success=success,correct=correct,classes=len(texts)if complete else None,rank=rank))
   assert sum(v['success']for v in grade['rows'])==grade['successes']
   relevant=[v['call']for v in calls if v['kind']!='plant'and v.get('machine',m)==m];silent=all(v['status']=='COMPLETE'and v.get('witnesses',v.get('saved_classes'))==0 for v in relevant);assert grade['passed']==(grade['successes']>=3 and silent)
 return rows

def manifest(allcalls):
 cached={}
 def walk(x):
  if isinstance(x,dict):
   if {'path','bytes','sha256'}<=x.keys():cached[x['path']]=x
   for v in x.values():walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
 for p in R.glob('*.json'):
  if p.name.startswith('GENERATED_MANIFEST'):continue
  walk(read(p))
 for c in allcalls:walk(c)
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file()or p.suffix=='.log'or p.name.endswith('.lock')or p.name in ['.gitignore','MANIFEST1081.json']:continue
  rel=str(p.relative_to(ROOT));eye='eye'in p.name.lower()and'inputs'in p.parts
  if eye:
   assert rel in cached,'Missing sealed Eye input pin';rec={**cached[rel],'hash_reused_without_reopening':True}
  else:rec=pin(p)
  files.append(rec)
 raw=G/'MANIFEST1081.json';write(raw,dict(files=files));write(R/'GENERATED_MANIFEST1081.json',dict(files=len(files),bytes=sum(v['bytes']for v in files),manifest=pin(raw),eye_input_hashes_reused=True,scope='Only ownedgenerated/st1081. Mutable logs, lockfiles and ignoremarker excluded. Full witness/source/answer bulk stays ignored.',regeneration='Read scripts/st1081_*; frozen seeds and source usages. All public raw book bytes retained locally; no missing prior ignored input was needed.'))
 return dict(files=len(files),bytes=sum(v['bytes']for v in files))

def main():
 clock('stage5_recount_before');summ,w,ch,calls=recount_calls();cert=recount_certificates();additional=recount_planted_and_control_keys();inverse_w,inverse_chars=w,ch;w+=len(additional);ch+=sum(v['characters']for v in additional);eye_attestations=recount_eye_attestations();grades=recount_grades();man=manifest(calls);write(R/'RECOUNT1081.json',dict(all_pass=True,call_logs=summ,total_saved_witnesses=w,total_characters=ch,inverse_saved_witnesses=inverse_w,inverse_characters=inverse_chars,planted_and_control_full_keys=additional,certificates=cert,eye_empty_attestations=eye_attestations,grades=grades,manifest=man,independent='Literal integer arithmetic and full naming/reset replay; imports no inverse solver, optimized table, selector or encryption helper. Frozen numerical A27table used only to independently recount scores/ranks and grades.',eye_policy='CompleteEMPTYEye inputs not reopened forrecount ormanifest; their sealedinputpins retained. Every emitted witness and allsynthetictruth-exclusioncertificates replayed.'));clock('stage5_recount_complete',witnesses=w,characters=ch);checkpoint('independently recount every witness, null certificate, class rank and owner grade')
if __name__=='__main__':main()
