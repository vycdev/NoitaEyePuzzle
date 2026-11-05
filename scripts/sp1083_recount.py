"""Independent literal puzzle forward recount. Imports no solver or encrypter."""
from sp1083_common import *
def literal(w,text,n=83):
 cipher=[]
 assert sorted(w['naming'])==list(range(n));assert len(w['c'])==n and all(0<c<n and math.gcd(c,n)==1 for c in w['c'])
 for row in text:
  state=w['key'];body=[]
  for rank in row:state=(state+(rank+1)*w['c'][state])%n;body.append(w['naming'][state])
  cipher.append(body)
 return cipher
def legal(w,arm,n=83,A=27,physical_table=None):
 cs=w['c'];assert 0<=w['key']<n;assert len(cs)==n and all(0<c<n and math.gcd(c,n)==1 for c in cs)
 if arm=='H27':assert all(pow(c,-1,n)<=A for c in cs)
 if physical_table is not None:
  assert all(physical_table[state][a]==(state+(a+1)*cs[state])%n for state in range(n)for a in range(A))
 elif arm in ['CYL7','MATRIX9','P']:
  if arm=='P':k=w['parameter_k'];assert 5<=k<=12
  for state,c in enumerate(cs):
   h=1+((state//7)%27 if arm=='CYL7'else (3*(state%9)+(state//9)%3)%27 if arm=='MATRIX9'else (state//k)%27)
   assert c*h%n==1
 return True
def read_ct(call):
 p=ROOT/call['input']['path'];assert sha(p)==call['input']['sha256'];data=p.read_text();n=call.get('n',83);A=call.get('A',27)
 if p.suffix=='.json':return json.loads(data)['ciphertext']
 toks=list(map(int,data.split()));start=n*A if Path(call['binary']['path']).name=='fixed'else n if call['label'].startswith('restricted_')else 0
 B=toks[start];j=start+1;ct=[]
 for _ in range(B):length=toks[j];j+=1;ct.append(toks[j:j+length]);j+=length
 assert j==len(toks);return ct

def main():
 clock('stage4_independent_recount_before');calls={}
 for name in ['CALLS1083.jsonl','UNION_CALLS1083.jsonl']:
  if(G/name).exists():
   for line in(G/name).read_text().splitlines():
    v=json.loads(line);calls[v['output']['path']]=v
 checked=chars=0;empty_eye=0;records=[]
 for path,call in sorted(calls.items()):
  obj=read(ROOT/path);assert sha(ROOT/path)==call['output']['sha256'],path
  if not obj['witnesses']:
   empty_eye+=int('eye' in call['label']);continue
  ct=read_ct(call);n=call.get('n',83);A=call.get('A',27);physical=None
  if 'binary'in call and Path(call['binary']['path']).name=='fixed':
   toks=list(map(int,(ROOT/call['input']['path']).read_text().split()));physical=[toks[state*A:(state+1)*A]for state in range(n)]
  elif call['label'].startswith('restricted_'):
   hs=list(map(int,(ROOT/call['input']['path']).read_text().split()))[:n];physical=[[(state+(a+1)*pow(hs[state],-1,n))%n for a in range(A)]for state in range(n)]
  for w in obj['witnesses']:
   legal(w,call['arm'],n,A,physical);assert all(0<=a<A for r in w['text']for a in r);assert literal(w,w['text'],n)==ct,(call['label'],'witness');checked+=1;chars+=sum(map(len,w['text']))
  records.append(dict(label=call['label'],witnesses=len(obj['witnesses'])))
 certs=twoedge=truths=grade_rows=0
 for seal in sorted(R.glob('*_INPUT_SEAL1083.json')):
  data=read(seal)
  if 'cases'not in data:continue
  tag=seal.name.removesuffix('_INPUT_SEAL1083.json');grade=read(R/f'{tag}_GRADE1083.json');outs=read(R/f'{tag}_OUTPUT_SEAL1083.json')['calls'];kind=data['kind'];
  for entry in outs:
   for f in [entry['call']['output'],entry['selection']]:assert sha(ROOT/f['path'])==f['sha256']
  for case in data['cases']:
   for f in [case['plant'],case['answer']]+[x[k]for x in case['nulls']for k in ['input','certificate']]:assert sha(ROOT/f['path'])==f['sha256']
  A={'A27':27,'FI29':29,'EN32':32}[kind]
  for c,row in zip(data['cases'],grade['rows']):
   a=read(ROOT/c['answer']['path']);pt=a['plaintext'];w=a['witness'];parent=read(ROOT/c['plant']['path'])['ciphertext'];legal(w,data['arm'],A=A);assert literal(w,pt)==parent;truths+=1;chars+=sum(map(len,pt))
   for nc in c['nulls']:
    nul=read(ROOT/nc['input']['path'])['ciphertext'];cert=read(ROOT/nc['certificate']['path']);edge=cert['whole_family_two_edge_exclusion'];coords=[];ranks=[]
    for label in ['first','second']:
     e=edge[label];i,t=e['body'],e['offset'];assert t>=1 and pt[i][t]==e['source_rank'];coords.append(nul[i][t-1:t+1]);ranks.append(pt[i][t])
    assert coords[0]==coords[1]==edge['edge']and ranks[0]!=ranks[1];twoedge+=1
    expected=cert['parent_plaintext_exclusion'];assert len(expected)==83
    for q,claim in enumerate(expected):
     f={};iv={};found=None
     for bi,(r,cy)in enumerate(zip(pt,nul)):
      s=q
      for ti,(rank,glyph)in enumerate(zip(r,cy)):
       s=(s+(rank+1)*w['c'][s])%83
       if s in f and f[s]!=glyph:found=dict(q=q,body=bi,offset=ti,physical=s,glyph=glyph,conflicting_glyph=f[s],kind='function');break
       if glyph in iv and iv[glyph]!=s:found=dict(q=q,body=bi,offset=ti,physical=s,glyph=glyph,conflicting_state=iv[glyph],kind='injectivity');break
       f[s]=glyph;iv[glyph]=s
      if found:break
     assert found==claim;(certs:=certs+1)
   pc=next(v for v in outs if v['i']==c['i']and v['kind']=='plant');o=read(ROOT/pc['call']['output']['path']);sw=read(ROOT/pc['selection']['path'])['selected'];complete=o['status']=='COMPLETE';texts={tuple(map(tuple,v['text']))for v in o['witnesses']};present=tuple(map(tuple,pt))in texts;correct=sum(x==y for r,s in zip(pt,sw['text'])for x,y in zip(r,s))if sw else 0;reen=bool(sw)and literal(sw,sw['text'])==parent;certified=complete and present and reen;success=certified and correct>=.98*sum(L)and(len(texts)!=1 or correct==sum(L));assert row['correct']==correct and row['success']==success and row['residuals_certified']==certified;assert row['true_class_present']==present and row['saved_classes']==len(texts)and row['complete_classes']==(len(texts)if complete else None)
   if certified:
    res=[dict(body=i,offset=j,truth=x,selected=y)for i,(r,s)in enumerate(zip(pt,sw['text']))for j,(x,y)in enumerate(zip(r,s))if x!=y];assert res==row['residuals']
   if complete and present:
    with numerical_slot():
     import numpy as np
     lp=np.load(G/f'selector_{kind}.npy');score=lambda v:math.fsum(float(lp[((aa*A+bb)*A+cc)*A+dd])for r in v['text']for aa,bb,cc,dd in zip(r,r[1:],r[2:],r[3:]))
     vals={tuple(map(tuple,v['text'])):score(v)for v in o['witnesses']};ts=vals[tuple(map(tuple,pt))];assert row['true_class_rank']==1+sum(v>ts for v in vals.values())
     if sw:
      chosen=min(o['witnesses'],key=lambda v:(-score(v),v['key'],v['naming'],v['text'],v.get('c',[])));assert chosen==sw
   grade_rows+=1
  ns=[read(ROOT[v['call']['output']['path']])for v in outs if v['kind']!='plant'];em=sum(bool(v['witnesses'])for v in ns);un=sum(v['status']!='COMPLETE'for v in ns);assert grade['null_emissions']==em and grade['null_unresolved']==un and grade['nulls']==len(ns);assert grade['successes']==sum(v['success']for v in grade['rows']);assert grade['passed']==(grade['successes']>=3 and em==0 and un==0)
 # Full supplied-key semantic controls and engineering price truths.
 for p in G.glob('outputs/*truth.json'):
  x=read(p);legal(x['witness'],'H27'if'H27'in p.name else'C82');assert literal(x['witness'],x['plaintext'])==x['ciphertext'];truths+=1;chars+=sum(map(len,x['plaintext']))
 for p in list(G.glob('outputs/roundtrip_*.json'))+list(G.glob('outputs/widecontrol_*.json')):
  x=read(p)
  if p.name.startswith('roundtrip_'):legal(x['witness'],'H27'if'H27'in p.name else'C82')
  else:
   name=p.stem.split('_')[1];w=dict(x['witness'])
   if name.startswith('P'):w['parameter_k']=int(name[1:]);name='P'
   legal(w,name,A=29 if'FI29'in p.name else 32)
  assert literal(x['witness'],x['plaintext'])==x['ciphertext'];truths+=1;chars+=sum(map(len,x['plaintext']))
 eye_certificates=0
 for sp in R.glob('*_EYE_NULL_SEAL1083.json'):
  for entry in read(sp)['nulls']:
   call=entry['call'];obj=read(ROOT/call['output']['path']);cert=read(ROOT/entry['certificate']['path']);assert sha(ROOT/entry['certificate']['path'])==entry['certificate']['sha256'];assert (cert['complete_empty_exclusion']is not None)==(obj['status']=='COMPLETE'and not obj['witnesses']);eye_certificates+=1
 result=dict(witnesses=checked,planted_and_fullkey_truths=truths,characters=chars,reset_conflict_certificates=certs,two_edge_certificates=twoedge,grade_rows=grade_rows,eye_empty_certificates=eye_certificates,mismatches=0,empty_eye_calls_not_reopened=empty_eye,records=records,method='Literal legal-table membership plus emit-next-state modular forward recurrence; no inverse/encrypter imports. Recomputes grades/residuals/selector ranks and knowntext certificates. Completed latest engineering outputs perpath retained; interrupted unsaved calls earn no coverage.');write(R/'RECOUNT1083.json',result);clock('stage4_independent_recount_complete',**{k:v for k,v in result.items()if isinstance(v,int)});checkpoint('independently recount every saved witness and certificate')
if __name__=='__main__':main()
