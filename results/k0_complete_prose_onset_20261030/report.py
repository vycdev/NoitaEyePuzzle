import json,sys
from pathlib import Path
from instrument import calc,compare,valid

def render(data,jobs):
 rows=data['rows'];valid(rows,jobs);assert compare(rows)==data['comparison']
 c=data['comparison'];out=['# K0 complete-trajectory comparison','', 'Canonical K0-NAT contains edited book prose and planted motifs. UNIFORM_PARTITION preserves the equality partition at each tick while randomizing symbol assignments; it removes frequency and serial assignment together.','']
 for lang in ('en','fi','balanced'):
  out+=['## '+lang,'','| Arm | 1–4 | 5–8 | 9–16 | 17–32 | 33–64 | H | median S2 | median E8 | pooled E8 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
  for arm in ('NAT','UNIFORM_PARTITION'):
   z=c[lang][arm];p=z['pooled'];v=[str(x['hits'])+'/'+str(x['opportunities'])+' = '+str(x['occupancy']) for x in p['bins']];out.append('| '+arm+' | '+' | '.join(v+[str(p['H']),str(z['median_S2']),str(z['median_E8']),str(p['E8'])])+' |')
  out+=['','Pooled first events / risk for the five bins:']
  for arm in ('NAT','UNIFORM_PARTITION'):
   out.append('- '+arm+': '+', '.join(str(x['events'])+'/'+str(x['risk']) for x in c[lang][arm]['pooled']['bins']))
  out.append('')
 out+=['## Primary descriptive contrasts','','NAT late-minus-early: '+str(c['contrasts']['NAT'])+'; paired change: '+str(c['contrasts']['paired_change'])+'.','97.5% whole-group stratified bootstrap intervals: '+json.dumps(c['contrasts']['intervals'][:2],sort_keys=True),'','## Individual groups','','| Trial | Language | Book | Arm | S2 | E8 | Early | Late |','|---:|---|---:|---|---:|---:|---:|---:|']
 for r in rows:
  z=calc([r]);out.append('| '+ ' | '.join(map(str,[r['trial'],r['language'],r['book_id'],r['arm'],z['S2'],z['E8'],z['bins'][0]['occupancy'],z['bins'][1]['occupancy']]))+' |')
 return '\n'.join(out)+'\n'
if __name__=='__main__':
 data=json.loads(Path(sys.argv[1]).read_text());jobs=json.loads(Path(sys.argv[2]).read_text());Path(sys.argv[3]).write_text(render(data,jobs))
