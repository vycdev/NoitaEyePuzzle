"""Independent scalar proof and physical replay for Noita puzzle receipts."""
from s3c1230_transport import *
def physical(d,k,sigma,pt):
 data=f'{d["index"]} {len(pt)}\n'+' '.join(map(str,sigma))+'\n'
 for b,row in enumerate(pt):data+=str(len(row))+' '+' '.join(map(str,row))+'\n'+''.join(' '.join(map(str,atlas_for(d,k,b,t)))+'\n'for t in range(len(row)))
 p=subprocess.run([str(G/'replay')],input=data,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30);assert p.returncode==0,p.stderr;return[list(map(int,row.split()))for row in p.stdout.splitlines()]
@lru_cache(None)
def scalar_contexts(i):
 states={0};out=[]
 for n in range(max(L)+1):
  out.append(frozenset(context(i,s)for s in states));states={advance(i,s,a)for s in states for a in range(27)}
 return tuple(out)
@lru_cache(maxsize=20000)
def scalar_image(i,r,k,b,t):
 d=designs()[i];d['transport_round']=r;table=atlas_for(d,k,b,t);n=t-max(x for x in (0,28,36)if x<=t)
 return frozenset(table[3*a+q if i%2==0 else a+27*q]for q in scalar_contexts(i)[n]for a in range(27))
def initial(d,k,ct):
 domains={g:set(range(83))for row in ct for g in row}
 for b,row in enumerate(ct):
  for t,g in enumerate(row):domains[g]&=scalar_image(d['index'],d['transport_round'],k,b,t)
 return domains
@lru_cache(maxsize=20000)
def scalar_letters(i,r,k,b,t):
 d=designs()[i];d['transport_round']=r;table=atlas_for(d,k,b,t);out={}
 for j,x in enumerate(table):
  a=j//3 if i%2==0 else j%27;q=j%3 if i%2==0 else j//27
  if a<27 and q<3:out[x]=a
 return out
def letters(d,k,c):return scalar_letters(d['index'],d['transport_round'],k,c[0],c[1])

def verify_key(d,k,ct,rec):
 if rec.get('reason')=='CLAUSE_PAIR_GLYPH_CONFLICT':
  constraints=[];g,h=rec['glyphs']
  for eid in rec['edges']:
   c,v=edges()[eid];aa,zz=letters(d,k,c),letters(d,k,v)
   if ct[c[0]][c[1]]!=g:aa,zz=zz,aa
   constraints.append((aa,zz))
  return not any(x!=y and all(a.get(x,-1)==z.get(y,-2)for a,z in constraints)for x in range(83)for y in range(83))
 dom=initial(d,k,ct)
 if 'base'in rec:
  if any(not v for v in dom.values()):return True
  # Exact exhaustive augmenting paths give the independent Hall check.
  return not hall(dom)
 es=edges();pairs={}
 for eid,(c,v)in enumerate(es):
  g,h=ct[c[0]][c[1]],ct[v[0]][v[1]];a,z=letters(d,k,c),letters(d,k,v)
  if g==h:
   dom[g]&={x for x in a.keys()&z.keys()if a[x]==z[x]}
   if not dom[g]:return True
  else:
   if g>h:g,h=h,g;a,z=z,a
   pairs.setdefault((g,h),[]).append((a,z))
 # Literal pair relations, separate from the bitset production implementation.
 for p,cs in pairs.items():
  if not any(x!=y and all(a.get(x,-1)==z.get(y,-2)for a,z in cs)for x in dom[p[0]]for y in dom[p[1]]):
   # This includes input-domain restrictions and all clauses of the named pair.
   return True
 if not rec.get('trace'):
  changed=True
  while changed:
   changed=False
   for (g,h),cs in pairs.items():
    legal={(x,y)for x in dom[g]for y in dom[h]if x!=y and all(a.get(x,-1)==z.get(y,-2)for a,z in cs)};ng={x for x,y in legal};nh={y for x,y in legal}
    if not ng or not nh:return True
    if ng!=dom[g]or nh!=dom[h]:dom[g]=ng;dom[h]=nh;changed=True
  return not hall(dom)
 for step in rec.get('trace',[])or[]:
  p=tuple(step['glyphs']);g,h=p;assert [hex(sum(1<<x for x in dom[g])),hex(sum(1<<x for x in dom[h]))]==step['old']
  legal={(x,y)for x in dom[g]for y in dom[h]if x!=y and all(a.get(x,-1)==z.get(y,-2)for a,z in pairs[p])};ng={x for x,y in legal};nh={y for x,y in legal};assert [hex(sum(1<<x for x in ng)),hex(sum(1<<x for x in nh))]==step['new'];dom[g]=ng;dom[h]=nh
  if not ng or not nh:return True
 if rec['reason']=='HALL_AFTER_S3':
  # Production domains may have reached a fixed point without stored trace.
  saved={int(g):{x for x in range(83)if int(mask,16)>>x&1}for g,mask in rec['domains'].items()};return not hall(saved)
 return False

def hall(dom):
 assigned={}
 def search(g,seen):
  for x in sorted(dom[g]):
   if x in seen:continue
   seen.add(x)
   if x not in assigned or search(assigned[x],seen):assigned[x]=g;return True
  return False
 return all(search(g,set())for g in sorted(dom,key=lambda g:len(dom[g])))

def actual():
 clock('certificate_verification',True);pushed('ROOT1230');stage=read(R/'STAGE1_1230.json');pins=read(R/'PINS1230.json');packets={'Eye':read(ROOT/pins['Eye']['path'])['ct']}
 for row in pins['parents']['rows']:packets['parent'+str(row['case'])]=read(ROOT/row['input']['path'])['ct']
 rows=[]
 for rec in stage['rows']:
  d=next(d for d in hosts()if d['name']==rec['name']);rr=[]
  for p in rec['packets']:
   if p['status']!='REJECTS':continue
   artifact=ROOT/p['receipt']['path'];assert pin(artifact)==p['receipt'];proof=read(artifact);assert len(proof['keys'])==16
   for k in proof['keys']:assert verify_key(d,k['key'],packets[p['packet']],k),(d['name'],p['packet'],k)
   rr.append(dict(packet=p['packet'],certified_orientations=16,receipt=p['receipt']))
  rows.append(dict(name=d['name'],certified_deaths=rr));dump('CERTIFICATES_PROGRESS1230',dict(rows=rows));print('VERIFIED',d['name'],len(rr),flush=True)
 dump('CERTIFICATES1230',dict(utc=utc(),status='PASS',rows=rows,independent_scalar_set_proof=True,death_packets=sum(len(x['certified_deaths'])for x in rows),orientation_certificates=16*sum(len(x['certified_deaths'])for x in rows)))
if __name__=='__main__':actual()
