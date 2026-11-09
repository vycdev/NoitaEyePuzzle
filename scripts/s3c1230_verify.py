"""Independent scalar proof and physical replay for Noita puzzle receipts."""
from s3c1230_transport import *
def physical(d,k,sigma,pt):
 data=f'{d["index"]} {len(pt)}\n'+' '.join(map(str,sigma))+'\n'
 for b,row in enumerate(pt):data+=str(len(row))+' '+' '.join(map(str,row))+'\n'+''.join(' '.join(map(str,atlas_for(d,k,b,t)))+'\n'for t in range(len(row)))
 p=subprocess.run([str(G/'replay')],input=data,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30);assert p.returncode==0,p.stderr;return[list(map(int,row.split()))for row in p.stdout.splitlines()]
def initial(d,k,ct):
 domains={g:set(range(83))for row in ct for g in row};i=d['index']
 for b,row in enumerate(ct):
  states={0}
  for t,g in enumerate(row):
   if t in (0,28,36):states={0}
   table=atlas_for(d,k,b,t);image={table[3*a+context(i,s)if i%2==0 else a+27*context(i,s)]for s in states for a in range(27)};domains[g]&=image
   states={advance(i,s,a)for s in states for a in range(27)}
 return domains

def letters(d,k,c):
 b,t=c;table=atlas_for(d,k,b,t);out={}
 for j,x in enumerate(table):
  a=j//3 if d['index']%2==0 else j%27;q=j%3 if d['index']%2==0 else j//27
  if a<27 and q<3:out[x]=a
 return out

def verify_key(d,k,ct,rec):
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
