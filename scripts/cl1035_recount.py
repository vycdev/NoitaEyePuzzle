import sys;sys.dont_write_bytecode=True
from cl1035_calls import *
def records(p):return [json.loads(v)for v in Path(p).read_text().splitlines()]if Path(p).exists()else[]
def journal(p):
 if Path(p).exists():
  with Path(p).open()as stream:
   for line in stream:yield json.loads(line)
def run():
 clock('closeout_recount_start');streams={k:G/file for k,file in [('portfolio','CALLS1035.jsonl'),('census','CENSUS_CALLS1035.jsonl'),('independent992','INDEPENDENT_CALLS1035.jsonl'),('independent_census','INDEPENDENT_CENSUS_CALLS1035.jsonl')]};counts={k:0 for k in streams};seen=set();witnesses=chars=keywords=0;native=0.;by_status={}
 for kind,path in streams.items():
  for row in journal(path):
   counts[kind]+=1
   assert row['name']not in seen,row['name'];seen.add(row['name']);ip=row['input'];op=row['output'];assert sha(ip['path'])==ip['sha256']and sha(op['path'])==op['sha256'];out=records(op['path']);s=out[-1];native+=s['seconds'];by_status[s['status']]=by_status.get(s['status'],0)+1
   if kind=='census':
    p=historical(ip['path']);assert len(out)==1 and s['language_evaluations']==s['hits']==0 and s['words']==math.prod(map(len,p['dom']));assert len(s['survivor_ids'])==s['root_complete']+s['naming_keywords'];keywords+=s['words']
   elif kind=='independent992':assert len(out)==1 and s['status']=='EMPTY'and s['keys']==0 and s['keywords_started']==s['keywords_finished']==531441;keywords+=s['keywords_started']
   elif kind=='independent_census':assert len(out)==1 and s['keys']==s['root_complete']==0 and s['keywords_started']==s['keywords_finished']==531441;keywords+=s['keywords_started']
   else:
    p=historical(ip['path']);hs=[h for h in out if 'w'in h];assert len(hs)==s['hits'];roots=next(h['portfolio_roots']for h in out if h.get('root_record'));assert len(roots)==row['survivor_count']and roots==sorted(roots,key=lambda r:(-r['forced'],r['id']));keywords+=s['words']
    for h in hs:
     assert sorted(h['q'])==list(range(p['n']))and all(v in p['dom'][j]for j,v in enumerate(h['w']));text=decode(p['ct'],h['w'],h['q'],p['n'],p['a']);assert text==h['text']and encrypt(text,h['w'],h['q'],p['n'],p['a'])==p['ct'];assert all(t[:len(c)]==c for t,c in zip(text,p['cr']));witnesses+=1;chars+=sum(map(len,text))
 census=read(R/'EYE_CENSUS1035.json');census_journal=records(G/'EYE_CENSUS_JOURNAL1035.jsonl');nrows=0
 for r in census['rungs']:
  declared=records(r['full_survivor_list']['path']);computed=[]
  for x in census_journal:
   if x['row']['rung']!=r['rung']:continue
   row=x['row'];s=records(x['call']['output']['path'])[-1];assert not s['root_complete']and row['surviving_keyword_ids']==s['survivor_ids']and row['surviving_keyword_count']==len(s['survivor_ids']);computed.append(row)
  assert sorted(computed,key=lambda x:(x['kind'],x['entry']))==declared
  eye=[x for x in declared if x['kind']=='parent'];null=[x for x in declared if x['kind']!='parent'];assert r['eye_dead']==sum(not x['surviving_keyword_count']for x in eye)and r['null_dead']==sum(not x['surviving_keyword_count']for x in null);nrows+=len(declared)
 grades=0
 for rel in ['LADDER1035.json','GATE1035.json']:
  if not(R/rel).exists():continue
  for g in read(R/rel).get('grades',[]):
   if g.get('kind','positive')=='positive':
    c={k:v for k,v in g.items()if k not in ['correct','total','passed','exact','emissions','equivalence_certificate']};new=grade(c);assert new['correct']==g['correct']and new['passed']==g['passed'];grades+=1
   else:assert g['passed']==(g['summary']['hits']==0);grades+=1
 pins=read(R/'PINS1035.json')
 for x in pins['files']:assert sha(x['path'])==x['sha256'],('HISTORICAL_PIN_CHANGED',x['path'])
 write(R/'RECOUNT1035.json',dict(status='PASS',primary_calls=sum(counts.values()),streams=counts,witnesses=witnesses,independently_reencrypted_characters=chars,total_keywords_visited=keywords,native_reported_seconds=native,status_counts=by_status,grades_reconstructed=grades,census_entries_reconstructed=nrows,input_output_hashes_verified=True,preserved_pins_verified=len(pins['files'])))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='GENERATED_FILES1035.json'and not any(x in p.parts for x in ['tmp','cache'])];write(G/'GENERATED_FILES1035.json',files);write(R/'GENERATED_MANIFEST1035.json',dict(full_manifest=pin(G/'GENERATED_FILES1035.json'),count=len(files),bytes=sum(x['bytes']for x in files),regeneration='See REPRODUCE1035.md;all task temp/cache/bulk inside ignored generated storage'))
 clock('closeout_recount_complete',calls=sum(counts.values()),witnesses=witnesses,characters=chars)
if __name__=='__main__':run()
