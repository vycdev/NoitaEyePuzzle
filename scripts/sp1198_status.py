"""Read compact owned progress; no experiment or outside-process inspection."""
from sp1198_common import *
if __name__=='__main__':
 print(dt.datetime.now(dt.timezone.utc).isoformat())
 for name in ('stage5','stage4','stage3','stage2'):
  p=G/f'logs/{name}.log'
  if not p.exists():continue
  lines=p.read_text().splitlines();active=next((json.loads(l) for l in reversed(lines) if l.startswith('{') and 'child_before' in l),None)
  print(name+': '+(lines[-1] if lines else 'started'))
  if active:
   ep=G/f'outputs/{active["tag"]}.json.events.jsonl'
   if ep.exists():
    raw=ep.read_bytes();last=None
    for line in reversed(raw.splitlines()):
     try:last=json.loads(line);break
     except json.JSONDecodeError:pass
    print('Native event lines '+str(raw.count(b'\n'))+'; latest depth '+str(last['depth'] if last else None))
  break
 for group in ('E1','E4'):
  p=R/f'CENSUS_{group}_1198.json'
  if not p.exists():continue
  x=read(p);eye=x['cases'][0];nn=x['cases'][1:];print(group+' '+x['label']+'; Eye '+str([(l['depth'],l['nodes'],l['open'],l['unrun']) for l in eye['levels']])+'; null deepest nodes '+str([c['levels'][-1]['nodes'] if c['levels'] else 0 for c in nn]))
