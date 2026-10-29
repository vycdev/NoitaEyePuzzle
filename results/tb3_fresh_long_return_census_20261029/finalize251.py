import json,csv,collections,math,sys,hashlib
from pathlib import Path
from census251 import summarise,pin
P=Path('results/tb3_fresh_long_return_census_20261029');G=P/'generated'
def read(p,n):
 a=[json.loads(x,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x))) for x in p.read_text().splitlines()];assert a and a[-1].get('footer')==n and len(a)==n+1;return a[:-1]
def run(mode,n,base=G):
 a=read(base/(mode+'_pairs.jsonl'),n);b=read(base/(mode+'_detector.jsonl'),n);c=read(base/(mode+'_independent_offsets.jsonl'),n)
 ids=[tuple(x['identity']) for x in a];assert len(set(ids))==n and ids==[tuple(x['identity']) for x in b]==[tuple(x['identity']) for x in c]
 packets=[]
 for x,y,z in zip(a,b,c):
  assert y['max_offsets']==z['max_offsets'],(x['identity'],y['max_offsets'],z['max_offsets'])
  v={scope+'_'+view:summarise([p for p in x['pairs'] if p['scope']==scope],view=='drop') for scope in ('lag64','body') for view in ('full','drop')}
  packets.append(dict(identity=x['identity'],language=x['language'],book=x['book'],views=v,max_offsets=y['max_offsets'],fixed_mask=any(p.get('mask') and (p['i'],p['j'])==(0,1) for p in x['pairs']),fixed_d24=any(p.get('mask') and p.get('d')==24 and (p['i'],p['j'])==(0,1) for p in x['pairs'])))
 summary={}
 for arm in ('TB3','T0'):
  for lang in ('pooled','en','fi'):
   sub=[x for x in packets if x['identity'][1]==arm and (lang=='pooled' or x['language']==lang)];expected=n//2 if lang=='pooled' else n//4;assert len(sub)==expected
   out={}
   for view in ('lag64_full','lag64_drop','body_full','body_drop'):
    vs=[x['views'][view] for x in sub];out[view]=dict(n=len(sub),any13=sum(x['any13'] for x in vs),mask=sum(x['mask'] for x in vs),eligible=sum(x['eligible'] for x in vs),opportunities=sum(x['opportunities'] for x in vs),mask_opportunities=sum(x['mask_opportunities'] for x in vs),Lmax_distribution=dict(sorted(collections.Counter(str(x['Lmax']) for x in vs).items(),key=lambda z:int(z[0]))),joint_any13_offset=sum(x['any13'] and y['max_offsets']>=4 for x,y in zip(vs,sub)))
   out.update(max_offset_hits=sum(x['max_offsets']>=4 for x in sub),fixed_mask=sum(x['fixed_mask'] for x in sub),fixed_d24=sum(x['fixed_d24'] for x in sub));summary[arm+'_'+lang]=out
 (base/(mode+'_packets.json')).write_text(json.dumps(packets,indent=2,allow_nan=False)+'\n');(base/(mode+'_summary.json')).write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
 with (base/(mode+'_packets.csv')).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['trial','arm','language','max_offsets','Lmax','N4','N8','RF','S2','early','any13','mask','fixed_mask','fixed_d24'])
  for x in packets:
   v=x['views']['lag64_full'];w.writerow([*x['identity'],x['language'],x['max_offsets'],*[v[k] for k in ('Lmax','N4','N8','RF','S2','early','any13','mask')],x['fixed_mask'],x['fixed_d24']])
 return summary
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]))
