#!/usr/bin/env python3
import json,shutil,time,hashlib
import run as r
R=r.R;G=r.G

def main():
 r.clock('seal and replay start');pilot=json.loads((R/'PILOT.json').read_text());files=[];gen=[]
 for row in pilot:
  mode,lev,kind=row['mode'],row['level'],row['kind'];src=G/f'pilot_{mode}_{lev}_{kind}';files.append({'path':str(src.relative_to(R)), 'seal':r.digest(src/'seal.json')})
  p=json.loads((src/'packet.json').read_text());out=json.loads((src/'output.json').read_text());assert r.digest(src/'packet.json')==json.loads((src/'seal.json').read_text())['packet'] and r.digest(src/'output.json')==json.loads((src/'seal.json').read_text())['output']
  if kind=='plant':
   k=p['generating_key'];sig=r.o.keyclass(k['deck'],k['actions'],p['generating_words'],sorted(set(sum(p['cipher'],[]))));assert r.semantic(p,lev,sig);gen.append({'reader':mode,'level':lev,'feasible':True,'enumerated':list(sig) in out['classes']})
 r.dump(R/'PILOT_SEAL.json',{'files':files,'all_eight_outputs_sealed':True});r.dump(R/'GENERATING_FEASIBILITY.json',gen);r.clock('pilot seal checkpoint')
 dest=G/'clean_rebuild';shutil.rmtree(dest,ignore_errors=True);dest.mkdir();checks=[]
 for row in pilot:
  mode,lev,kind=row['mode'],row['level'],row['kind'];src=G/f'pilot_{mode}_{lev}_{kind}';old=json.loads((src/'packet.json').read_text());new=r.packet(8,3,24,392010000,mode,kind);assert new==old
  x=r.route(dest/f'{mode}_{lev}_{kind}',new,lev,(180 if lev=='C1' else 60) if kind=='plant' else 15)
  previous=json.loads((src/'output.json').read_text());exact=previous['status']==x['status']=='EXHAUSTED';agree=not exact or x['classes']==previous['classes'];assert agree
  checks.append({'mode':mode,'level':lev,'kind':kind,'first':previous['status'],'rebuild':x['status'],'first_count':previous['count'],'rebuild_count':x['count'],'complete_sets_agree':agree if exact else None});print(checks[-1],flush=True)
 r.dump(R/'REBUILD.json',checks);r.clock('rebuild checkpoint')
if __name__=='__main__':main()
