from m101_1175_common import *
from m101_1175_proposals import audit

def control(script,args,tag):
 r=child(script,args,120,tag)
 if r['reason'] in ('TIME','MEMORY'):r=child(script,args,600,tag+'_rerun')
 return r

def main():
 clock('stage1_start');proposals=audit();r=control('scripts/m101_1175_admission.py',['build'],'build_detectors');assert r['reason']=='EXIT';rows=[]
 for p in proposals:
  if p['support_upper']<83:
   row=dict(id=p['id'],status='EXACT_SUPPORT_DEATH',first_death='PRINTED_SUPPORT83',upper_support=p['support_upper'],proof='Every raw codeword symbol is in the fixed declared rank alphabet for every source and every key. One injective shared embedding cannot enlarge its cardinality; fewer than83printed symbols is exact. No bound transferred to repacking, changing clocks or dynamic embeddings.',later_stages='NOT_REACHED')
  else:
   out=G/f'admission/{p["id"]}_result.json';r=control('scripts/m101_1175_admission.py',[p['id'],out],'admission_'+p['id']);row=read(out) if out.exists() and r['reason']=='EXIT' else dict(id=p['id'],status='CAP',first_death=None,monitor=r)
  rows.append(row);write(R/'KILL_TABLE1175.json',dict(rows=rows,proposals=14,new_axes=8,deaths=dict(collections.Counter(r['first_death'] for r in rows if r.get('first_death'))),admitted=[r['id'] for r in rows if r['status']=='ADMITTED']))
 with (ROOT/'notes/MARATHON101_20261107.md').open('a') as f:f.write('\nStage1: five unused professional perspectives;14proposals,8new scoped axes. Ordered first-death table is in KILL_TABLE1175. Arbitrary83!glyph naming is paid from initial proposal, never added after the admission screen. COPYCORE1169adopted unchanged with its frozen8/8qualification.\n')
 clock('stage1_complete',admitted=[r['id'] for r in rows if r['status']=='ADMITTED']);checkpoint('stage1 fourteen proposals and exact ordered admission')
if __name__=='__main__':main()
