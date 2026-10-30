import anatomy672 as a,json,collections,itertools,hashlib,time

def render(categories):
 lines=['|Arm|Trial|Language|Book|Pair|Fork|Interval|Source equal|Same effective site|Equal deck|Equal full state|','|---|---:|---|---:|---|---:|---|---:|---:|---:|---:|']
 for c in categories:
  r=c['interval']; values=[r['arm'],str(r['trial']),r['language'],str(r['book']['id']),'/'.join(a.ROLES[x] for x in r['pair']),str(r['fork']),f"{r['start']}–{r['end']}"]
  values+=['undefined']*4 if c['type']=='null' else [str(c[x]) for x in ['source_equal_ticks','same_effective_site_ticks','equal_deck_ticks','equal_complete_state_ticks']]
  lines.append('|'+ '|'.join(values)+'|')
 return '\n'.join(lines)+'\n'

def run():
 a.stamp('consumer_start');t=time.monotonic();census=json.loads((a.D/'CENSUS.json').read_text());counts=collections.Counter();ids=collections.defaultdict(set);n=0
 # Independent reconstruction reads the exhaustive stream, not the selected event list.
 for line in (a.G/'all_intervals.jsonl').open():
  r=json.loads(line);n+=1
  if r['end']-r['start']+1<13:continue
  items=[('all','all'),('language',r['language']),('book',str(r['book']['id'])),('pair',a.ROLES[r['pair'][0]]+'/'+a.ROLES[r['pair'][1]])]
  for d,v in items:counts[r['arm'],d,v]+=1;ids[r['arm'],d,v].add(r['trial'])
 assert n==census['all_maximal_intervals']
 cells=json.loads((a.D/'TABLES.json').read_text())
 for c in cells:
  key=c['arm'],c['dimension'],c['value'];assert (c['qualifying_carriers'],c['qualifying_intervals'])==(len(ids[key]),counts[key]);assert c['denominator_carriers']>=c['qualifying_carriers']
 assert sum(counts[arm,'all','all'] for arm in a.ARMS)==17
 traces=json.loads((a.G/'traces.json').read_text());cats=json.loads((a.D/'CATEGORIES.json').read_text());rebuilt=[]
 for v in traces:
  if v['type']=='null':rebuilt.append({'type':'null','interval':v['interval'],'mechanism':'UNDEFINED','constraints':'PASS'});continue
  z=v['trace'];r=z['interval'];ts=[x for x in z['ticks'] if r['start']<=x['position']<=r['end']]
  rebuilt.append({'type':'original','interval':r,'source_equal_ticks':sum(bool(x) for x in z['source_equal']),'same_effective_site_ticks':sum(x['left']['effective']==x['right']['effective'] for x in ts),'equal_deck_ticks':sum(x['deck_equal'] for x in ts),'equal_complete_state_ticks':sum(x['state_equal'] for x in ts),'later_equal_complete_state_ticks':sum(x['state_equal'] for x in z['after']),'source_equal_intervals':[x for x in z['source_equal_intervals'] if x[0]<=r['end'] and r['start']<=x[1]]})
 assert rebuilt==cats
 markdown=render(cats);(a.D/'WITNESSES.md').write_text(markdown)
 # A second independently expressed renderer constructs the same bytes from raw rebuilt categories.
 lines=['|Arm|Trial|Language|Book|Pair|Fork|Interval|Source equal|Same effective site|Equal deck|Equal full state|','|---|---:|---|---:|---|---:|---|---:|---:|---:|---:|']
 for c in rebuilt:
  r=c['interval'];s='|{}|{}|{}|{}|{}|{}|{}–{}|'.format(r['arm'],r['trial'],r['language'],r['book']['id'],a.ROLES[r['pair'][0]]+'/'+a.ROLES[r['pair'][1]],r['fork'],r['start'],r['end'])
  if c['type']=='null':s+='undefined|undefined|undefined|undefined|'
  else:s+='{}|{}|{}|{}|'.format(c['source_equal_ticks'],c['same_effective_site_ticks'],c['equal_deck_ticks'],c['equal_complete_state_ticks'])
  lines.append(s)
 assert ('\n'.join(lines)+'\n').encode()==markdown.encode()
 result={'status':'PASS','raw_intervals_consumed':n,'table_cells_reconstructed':len(cells),'trace_categories_reconstructed':len(rebuilt),'markdown_byte_equal':True,'seconds':time.monotonic()-t,'chronology':'The pre-pilot rehearsal used a simpler serialized consumer; this final independent consumer and Markdown reconstruction were completed after the census, so the required full-consumer pre-pilot ordering was not met.'};a.save(a.D/'CONSUMER.json',result);a.stamp('consumer_end',**result);print(json.dumps(result))
if __name__=='__main__':run()
