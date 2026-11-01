"""Separate full certificate and physical consumer, no A/B science imports."""
from support import *

def reference_certificate(m,cap=None):
 root=(m['reset'],m['reset']);todo=[root];edge={}
 # Depth-first closure differs from producer BFS; no producer graph used.
 seen={root}
 while todo:
  p=todo.pop();pay('pairs');values=[]
  for x in range(m['A']):
   pay('graphs');pay('transitions',2);pay('labels',3)
   y=m['pi'][p[0]][x];z=m['pi'][p[1]][y]
   target=(m['delta'][p[0]][x],m['delta'][p[1]][y]);values.append([x,y,z,list(target)])
   if target not in seen:seen.add(target);todo.append(target)
  edge[p]=values
 # Repeated relaxation independently proves shortest source-shortlex parents.
 best={root:[]};par={root:None};changed=True
 while changed:
  changed=False
  for p in sorted(seen):
   pay('certificates')
   if p not in best:continue
   for x,y,z,v in edge[p]:
    pay('certificates');v=tuple(v);cand=best[p]+[x]
    if v not in best or (len(cand),cand)<(len(best[v]),best[v]):best[v]=cand;par[v]=[list(p),x];changed=True
 bad=[best[p]+[x] for p in seen for x,y,z,v in edge[p] if x!=z]
 witness=min(bad,key=lambda x:(len(x),x)) if bad else None
 selected=seen;processed=seen
 if cap is not None:
  ordered=sorted(seen,key=lambda p:(len(best[p]),best[p]));processed=set(ordered[:cap]);selected={root}
  for p in processed:
   for x,y,z,v in edge[p]:selected.add(tuple(v))
 complete=selected==processed
 return dict(id=m['id'],root=list(root),cap=cap,complete=complete,decision=('NO' if witness else 'YES') if complete else 'INCOMPLETE',witness=witness if complete else None,nodes=[dict(pair=list(p),word=best[p],depth=len(best[p]),parent=par[p],edges=edge[p] if p in processed else []) for p in sorted(selected)])

def direct(m,w):
 pay('constructions');s=m['reset'];out=[]
 for a in w:pay('transitions');pay('labels',2);out.append(m['pi'][s][a]);s=m['delta'][s][a]
 return out

def reference_row(m,w):
 # Direct labelled relations, accumulated integer sums, and candidate inverse.
 def emit(source,second=False):
  pay('constructions');s=m['reset'];total=0;out=[];wire=[];history=[]
  for a in source:
   pay('transitions');pay('labels',4);z=m['pi'][s][a];v=m['delta'][s][a];history.append([s,a,z,v]);out.append(z);total+=z+1;wire.append(total % m['N']);s=v
  return out,wire,history
 image,wire,path=emit(w)
 pay('constructions');state=m['reset'];last=0;rec=[];ip=[]
 for position in wire:
  pay('transitions');pay('labels',4+m['A']);inc=(position-last)%m['N'];candidates=[a for a in range(m['A']) if m['pi'][state][a]+1==inc];assert len(candidates)==1
  a=candidates[0];b=inc-1;n=m['delta'][state][a];ip.append([state,b,a,n]);rec.append(a);state=n;last=position
 _,replay,rp=emit(rec);second,wire2,path2=emit(image,True)
 return dict(id=m['id'],word=list(w),image=image,wire=wire,path=path,recovered=rec,inverse_path=ip,replay=replay,replay_path=rp,second=second,second_wire=wire2,second_path=path2)

def oracle(models):
 results=[]
 for m in models:
  if m['native']:continue
  cert=reference_certificate(m);bound=len(cert['nodes']);first=None;count=0
  for length in range(bound+1):
   # Independent radix word enumeration (not shared product word helper).
   for code in range(m['A']**length):
    digits=[0]*length
    for i in range(length-1,-1,-1):digits[i]=code%m['A'];code//=m['A']
    pay('constructions');pay('labels',length);count+=1
    twice=direct(m,direct(m,digits))
    if twice!=digits and first is None:first=digits
  results.append(dict(id=m['id'],bound=bound,words=count,witness=first))
  assert first==cert['witness']
 return results

def visit_json(x):
 pay('parser')
 if isinstance(x,dict):
  for k,v in x.items():pay('parser');visit_json(v)
 elif isinstance(x,list):
  for v in x:visit_json(v)

def parse_entire(text):
 result={'certs':[],'rows':[],'errors':[]};lines=text.splitlines();pay('bytes',len(text.encode()))
 for i,line in enumerate(lines):
  pay('parser');pay('labels',len(line))
  if i==0:
   if line!='# Complete finite transducer audit v1':result['errors'].append('header')
   continue
  prefix,sep,payload=line.partition(' ')
  if prefix not in ('META','MODEL','TRACE','VERDICT') or not sep:result['errors'].append('line:'+str(i));continue
  try:value=json.loads(payload)
  except (ValueError,TypeError):result['errors'].append('json:'+str(i));continue
  visit_json(value)
  if prefix=='META':
   if i!=1 or 'meta' in result:result['errors'].append('meta_order')
   result['meta']=value
  elif prefix=='VERDICT':
   if i!=len(lines)-1 or 'summary' in result:result['errors'].append('verdict_order')
   result['summary']=value
  else:
   if 'summary' in result:result['errors'].append('after_verdict')
   result['certs' if prefix=='MODEL' else 'rows'].append(value)
 if not text.endswith('\n'):result['errors'].append('terminal_newline')
 if 'meta' not in result or 'summary' not in result:result['errors'].append('missing_envelope')
 return result

def observe(rows,certs,status):
 verdicts={c['id']:c['decision'] for c in certs};inverse_fail=0;replay_fail=0;doubles=0;source_fail=0;contradictions=0
 for r in rows:
  pay('parser');pay('labels',len(r['word'])*4)
  inverse_fail+=r['recovered']!=r['word'];replay_fail+=r['replay']!=r['wire'];source_fail+=r['second']!=r['word'];doubles+=any(a==b for a,b in zip([0]+r['wire'],r['wire']))
  contradictions+=verdicts.get(r['id'])=='YES' and r['second']!=r['word']
 return dict(status=status,models=len(certs),rows=len(rows),empty=sum(not r['word'] for r in rows),yes=sum(c['decision']=='YES' for c in certs),no=sum(c['decision']=='NO' for c in certs),incomplete=sum(c['decision']=='INCOMPLETE' for c in certs),inverse_fail=inverse_fail,replay_fail=replay_fail,doubles=doubles,source_fail=source_fail,contradictions=contradictions)

def consume(parsed,models,base_override=None,cap=None):
 errors=list(parsed['errors']);expected_certs=[];expected_rows=[];certificate_errors=0;physical_errors=0;fields=0;empty=0
 for m in models:
  expected=reference_certificate(m,cap);expected_certs.append(expected)
  if expected['witness'] is not None:
   assert direct(m,direct(m,expected['witness']))!=expected['witness']
   assert 1<=len(expected['witness'])<=len(expected['nodes'])<=m['Q']**2
  ww=m['words'] if base_override is None else base_override[m['id']]
  ww=list(ww)
  if base_override is None and not m['native'] and expected['witness'] is not None and expected['witness'] not in ww:pay('constructions');pay('labels',len(expected['witness']));ww.append(expected['witness'])
  for w in ww:expected_rows.append(reference_row(m,w))
 # Check every promised node, labelled closure edge, root, parent, distance, witness,
 # and complete status by entire independently reconstructed objects. Continue all
 # row/field checks after an error; omissions never short-circuit work.
 gotcert=parsed['certs'];gotrows=parsed['rows']
 for i,c in enumerate(expected_certs):
  pay('certificates');visit_json(c)
  if i>=len(gotcert) or c!=gotcert[i]:certificate_errors+=1;errors.append('certificate:'+c['id'])
 if len(gotcert)!=len(expected_certs):errors.append('certificate_domain')
 mismatch_keys=Counter();unchanged=0;empty_unchanged=0;physical_path_fail=0;inverse_source_fail=0
 for i,r in enumerate(expected_rows):
  pay('parser');actual=gotrows[i] if i<len(gotrows) and isinstance(gotrows[i],dict) else {};keys=set(r)|set(actual);bad=False
  for key in sorted(keys):
   pay('parser');fields+=1
   if key not in actual or key not in r or actual.get(key)!=r.get(key):bad=True;physical_errors+=1;mismatch_keys[key]+=1
  if bad:errors.append('physical:'+r['id']+':'+js(r['word']))
  else:unchanged+=1;empty_unchanged+=not r['word']
  physical_path_fail+=any(actual.get(k)!=r[k] for k in ('image','wire','path','second','second_wire','second_path'))
  inverse_source_fail+=any(actual.get(k)!=r[k] for k in ('recovered','inverse_path','replay','replay_path'))
 if len(gotrows)!=len(expected_rows):errors.append('trace_domain')
 status='COMPLETE' if all(c['complete'] for c in expected_certs) else 'INCOMPLETE'
 expected_meta=dict(status=status,models=len(models),rows=len(expected_rows),schema='851-v1')
 if parsed.get('meta')!=expected_meta:errors.append('meta')
 # Recompute observer on supplied data, then separately enforce lawful semantic
 # equality against C's complete expected domain. A mutant may have honest summary.
 try:summary=observe(gotrows,gotcert,status)
 except (KeyError,TypeError,ValueError):summary=None;errors.append('observer_schema')
 if parsed.get('summary')!=summary:errors.append('summary')
 return dict(accepted=not errors,errors=errors,expected_models=len(models),expected_rows=len(expected_rows),certificate_errors=certificate_errors,physical_field_errors=physical_errors,field_checks=fields,mismatch_keys=dict(mismatch_keys),unchanged=unchanged,empty_unchanged=empty_unchanged,physical_path_fail=physical_path_fail,inverse_source_fail=inverse_source_fail,status=status)

def check_claimed_no(parsed,models):
 errors=[];byid={m['id']:m for m in models}
 for c in parsed['certs']:
  pay('certificates')
  if not isinstance(c,dict):errors.append('certificate_type');continue
  if c.get('decision')!='NO':continue
  m=byid.get(c.get('id'));w=c.get('witness')
  if m is None or not isinstance(w,list) or not w or len(w)>m['Q']**2 or any(type(x)!=int or not 0<=x<m['A'] for x in w):errors.append('claimed_no_word');continue
  if direct(m,direct(m,w))==w:errors.append('claimed_no_replay')
 return errors
