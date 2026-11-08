"""Read compact owned progress; no experiment or outside-process inspection."""
from sp1198_common import *
if __name__=='__main__':
 print(dt.datetime.now(dt.timezone.utc).isoformat())
 for name in ('stage2','stage3','stage4','stage5'):
  p=G/f'logs/{name}.log'
  if p.exists():
   lines=p.read_text().splitlines();print(name+': '+(lines[-1] if lines else 'started'))
 p=R/'PILOT_PROGRESS1198.json'
 if p.exists():
  x=read(p);rows=x['rows'];print('Pilot finished cases '+str(len(rows))+'; full-key wins '+str(sum(v['win'] for v in rows)))
 for group in ('E1','E4'):
  p=R/f'CENSUS_{group}_1198.json'
  if p.exists():
   x=read(p);print(group+' '+x['label']+' '+str([(c['tag'],[(l['depth'],l['nodes'],l['open'],l['unrun']) for l in c['levels']]) for c in x['cases']]))
