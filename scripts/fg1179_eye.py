"""Single original import after FREEZE1179 and durable exact menu calls."""
from fg1179_filter import *
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
defs(ROOT/'scripts/tf1172_eye.py',{'import_once'},globals())

def packet():
 p=G/'inputs/eye_once.json'
 if not p.exists():
  freeze=read(R/'FREEZE1179.json')
  for x in freeze['code']:assert pin(ROOT/x['path'])==x,('FREEZE_DRIFT',x['path'])
  head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True)
  assert subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main']).returncode==0
  ct,receipt=import_once();assert list(map(len,ct))==L;write(p,dict(ciphertext=ct))
  write(R/'EYE_IMPORT1179.json',dict(receipt=receipt,freeze_commit=head,cache=pin(p),utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_imports=1))
 return read(p)['ciphertext']

def parent(ct,seed):
 ip=G/f'inputs/parent_{seed}.json';op=G/f'outputs/parent_{seed}.json'
 if op.exists():return read(op)['ciphertext']
 write(ip,dict(parent=ct,seed=seed))
 for cap in [120,600]:
  mon=child(['scripts/fg1179_nulls.py',ip,op],cap,f'null_{seed}_{cap}')
  if op.exists()and mon['reason']=='EXIT':
   x=read(op);assert x['status']=='PASS';assert x['certificate']['changes']>=30
   receipt=R/'PARENTS1179.json';old=read(receipt)if receipt.exists()else dict(rows=[])
   old['rows'].append(dict(seed=seed,artifact=pin(op),certificate=x['certificate'],seed_replayed=x['seed_replayed']));write(receipt,old)
   return x['ciphertext']
 raise RuntimeError('NULL_CONSTRUCTION_CAPPED '+str(seed))

def review(tag,out):
 ip=G/f'outputs/{tag}.json';op=G/f'outputs/{tag}.review.json';mon=child(['scripts/fg1179_review.py',ip,op],120,tag+'_review');assert mon['reason']=='EXIT'
 r=read(op);p=R/'SAT_REVIEWS1179.json';old=read(p)if p.exists()else dict(rows=[])
 old['rows'].append(dict(tag=tag,output=pin(ip),**r));write(p,old);print('SEALED_SAT_TEXT',canon(dict(tag=tag,**r)),flush=True)
 return r

def do_entry(name,ct,e,bank,index,f,boundary):
 n=12 if name=='TOFFOLI19'else 8;tag=f'eye_{name}_{bank}_{index:05d}';rp=G/f'rows/{tag}.json';rp.parent.mkdir(exist_ok=True)
 if rp.exists()and read(rp)['status']!='UNRUN':return read(rp)
 row=dict(name=name,bank=bank,index=index,id=e['id'],filter=f)
 if f['status']=='UNSAT':row.update(status='UNSAT',source='sound_prefilter')
 elif remaining(boundary)<(610 if name=='TOFFOLI19'else 625):row.update(status='UNRUN',source='TIME_LIMIT_BEFORE_FULL_CAP',filter_survived=True)
 else:
  out=call(name,ct,crib(e,n),tag,600);row.update(status=out['status'],source='full_decoder',output=pin(G/f'outputs/{tag}.json'),seconds=out.get('seconds',out.get('total_seconds')))
  if out['status']=='SAT':row['review']=review(tag,out)
 write(rp,row);return row

def summary(name,rows,totals,path):
 counts={}
 for bank,total in totals.items():
  c=collections.Counter(r['status']for r in rows if r['bank']==bank)
  c['UNRUN']+=total-sum(c.values());counts[bank]={s:c[s]for s in ['SAT','UNSAT','CAPPED','UNRUN']}
 a=counts.get('real',{});d=counts.get('decoy',{});complete=not sum(a.get(s,0)+d.get(s,0)for s in ['CAPPED','UNRUN'])
 label=('MENU_EXCESS'if a.get('SAT',0)>=d.get('SAT',0)+4 else'NO_MENU_EXCESS')if complete else'UNRESOLVED'
 write(path,dict(name=name,counts=counts,MENU_EXCESS=label,margin=4,total_rows=len(rows),complete=all(c['UNRUN']==0 for c in counts.values()),rows=pin(G/('TOFFOLI19_LEGACY_ROWS.json'if path.name=='LEGACY1179.json'else f'{name}_ROWS.json'))if(G/('TOFFOLI19_LEGACY_ROWS.json'if path.name=='LEGACY1179.json'else f'{name}_ROWS.json')).exists()else None,interpretation='UNSAT exact only for this model/entry; CAPPED/UNRUN remain unknown; finite menu result is not family exclusion'))
 return counts

def run_toff(boundary=7200,legacy=False):
 ct=packet();real=read(G/'menu/real.json');decoy=read(G/'menu/decoy.json');order=read(G/'menu/interleave.json');ix=read(G/'menu/parent_order.json')
 if legacy:
  entries=read(G/'menu/legacy.json');banks={'legacy':(ct,entries)};jobs=[('legacy',i)for i in range(len(entries))]
 else:
  banks={'real':(ct,real),'decoy':(ct,decoy),'parent0':(parent(ct,1179300000),[real[i]for i in ix]),'parent1':(parent(ct,1179300001),[real[i]for i in ix])}
  jobs=order+[(bank,i)for bank in ['parent0','parent1']for i in range(len(real))]
 filters={}
 for bank,(target,entries)in banks.items():
  filters[bank]=toff_filter(target,[dict(id=e['id'],crib=crib(e,12))for e in entries],f'eye_toff_{bank}')
  print('TOFF_PREFILTER',bank,dict(collections.Counter(f['status']for f in filters[bank])),flush=True)
 rows=[];totals={b:len(es)for b,(_,es)in banks.items()}
 for j,(bank,i)in enumerate(jobs):
  target,entries=banks[bank];row=do_entry('TOFFOLI19',target,entries[i],bank,i,filters[bank][i],boundary);rows.append(row)
  if j%64==63 or row['source']=='full_decoder':
   write(G/('TOFFOLI19_LEGACY_ROWS.json'if legacy else'TOFFOLI19_ROWS.json'),rows);counts=summary('TOFFOLI19',rows,totals,R/('LEGACY1179.json'if legacy else'TOFFOLI19_1179.json'));print('TOFF_PROGRESS',j+1,counts,flush=True)
 write(G/('TOFFOLI19_LEGACY_ROWS.json'if legacy else'TOFFOLI19_ROWS.json'),rows)
 summary('TOFFOLI19',rows,totals,R/('LEGACY1179.json'if legacy else'TOFFOLI19_1179.json'))
 return rows

def main():
 clock('stage3_before');freeze=read(R/'FREEZE1179.json');packet()
 if 'TOFFOLI19'in freeze['consumers']:run_toff()
 clock('stage3_complete');checkpoint('stage3 one Eye import and frozen TOFFOLI19 form menu')
if __name__=='__main__':main()
