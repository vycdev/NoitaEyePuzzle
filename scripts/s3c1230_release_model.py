"""Exact CP-SAT fallback for the frozen image-atlas puzzle hosts.

The inverse naming is one83-variable all-different permutation. Each cell
channels that inverse name through the public inverse atlas into a letter and
context. Exact finite-state transitions connect cells. No corpus is supplied.
"""
from s3c1230_base_root import *
from ortools.sat.python import cp_model
def construct_release(spec,key):
 d=spec['host'];i=d['index'];ct=spec['ct'];m=cp_model.CpModel();rr,dom=keyroot(d,key,ct)
 if rr['status']=='REJECTS':return None,rr
 xs=[]
 for g in range(83):
  bits=dom.get(g,FULL);vs=[x for x in range(83) if bits>>x&1];xs.append(m.new_int_var_from_domain(cp_model.Domain.from_values(vs),f'name{g}'))
 m.add_all_different(xs)
 if spec.get('sigma'):
  inv={g:x for x,g in enumerate(spec['sigma'])}
  for g,x in inv.items():m.add(xs[g]==x)
 letters=[];channels={};tr=[advance(i,s,a) for s in range(d['states']) for a in range(27)];contexts=[context(i,s) for s in range(d['states'])]
 crib=spec.get('crib',[]);allowed=spec.get('alphabet')
 for b,row in enumerate(ct):
  ss=m.new_int_var(0,d['states']-1,f's{b}_0');m.add(ss==0);out=[]
  for t,g in enumerate(row):
   if t and t in reset_points(d,b):ss=m.new_int_var(0,d['states']-1,f'sreset{b}_{t}');m.add(ss==0)
   ck=(g,b,t);pair=channels.get(ck)
   if pair is None:
    inv=[0]*83
    for z,x in enumerate(atlas_for(d,key,b,t)):inv[x]=z
    al=[z//3 if i%2==0 else z%27 for z in inv];ql=[z%3 if i%2==0 else z//27 for z in inv]
    a=m.new_int_var(0,26,f'a{b}_{t}');q=m.new_int_var(0,2,f'q{b}_{t}')
    m.add_element(xs[g],al,a);m.add_element(xs[g],ql,q);channels[ck]=(a,q)
   else:a,q=pair
   m.add_element(ss,contexts,q)
   if b<len(crib) and t<len(crib[b]) and crib[b][t]>=0:m.add(a==crib[b][t])
   elif allowed:m.add_allowed_assignments([a],[[v] for v in allowed])
   ix=m.new_int_var(0,27*d['states']-1,f'trix{b}_{t}');m.add(ix==27*ss+a)
   sn=m.new_int_var(0,d['states']-1,f's{b}_{t+1}');m.add_element(ix,tr,sn);ss=sn;out.append(a)
  letters.append(out)
 releases={tuple(c):m.new_bool_var('release_%s_%s'%tuple(c))for c in spec['pool']}
 for e in read(G/'pins/tie_provenance.json'):
  c,v=e['source'],e['target'];constraint=m.add(letters[c[0]][c[1]]==letters[v[0]][v[1]])
  if e['kind']=='copy'and tuple(v)in releases:constraint.only_enforce_if(~releases[tuple(v)])
 if spec.get('max_cost')is not None:m.add(sum(releases.values())<=spec['max_cost'])
 if spec.get('fixed_releases')is not None:
  fixed=set(map(tuple,spec['fixed_releases']))
  for c,z in releases.items():m.add(z==int(c in fixed))
 m.minimize(sum(releases.values()))
 for old in spec.get('block_plaintexts',[]):
  flat=sum(letters,[]);m.add_forbidden_assignments(flat,[sum(old,[])])
 return (m,xs,letters,releases),rr
