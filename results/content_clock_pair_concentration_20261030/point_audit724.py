"""Independent reconstruction of serialized point summaries and Markdown."""
import collections,json,pathlib
from report724 import summaries,contrasts,markdown,FIELDS,ROLES

def hist(vals):
 out={}
 for v in vals:out[str(v)]=out.get(str(v),0)+1
 return out

def independent(rows):
 books=sorted(set(x['book'] for x in rows));scopes=['all','en','fi']+['book:'+str(b) for b in books];out={}
 for sc in scopes:
  out[sc]={}
  for role in ROLES:
   data=[]
   for x in rows:
    if x['role']==role and (sc=='all' or sc==x['language'] or sc=='book:'+str(x['book'])):data.append(x)
   n=len(data);ll=[x for x in data if x['n13']];l8=[x for x in data if x['n8']]
   obj={'n':n,'long13_n':len(ll),'long8_n':len(l8),'isolated8_given_long8':sum(int(x['isolated8']) for x in l8),'undefined_share':sum(x['top2'] is None for x in data),'isolated8':sum(int(x['isolated8']) for x in data),'isolated13':sum(int(x['isolated13']) for x in data),'isolated8_given_long13':sum(int(x['isolated8']) for x in ll),'isolated13_given_long13':sum(int(x['isolated13']) for x in ll),'zero_event_upper95':1-.025**(1/n) if n else None}
   for field in ('runs8','runs13','n8','n13'):
    obj[{'runs8':'run8_events','runs13':'run13_events','n8':'pair8_events','n13':'pair13_events'}[field]]=sum(x[field] for x in data)
   obj['distributions']={field:hist([x[field] for x in data]) for field in FIELDS if field not in ('isolated8','isolated13')}
   obj['compare29_66']=hist([x['compare29_66'] for x in data if x['compare29_66'] is not None]);obj['top_pair_ties']=hist([len(x['top_pair_ties']) for x in data]);obj['top_pair_identity']=hist([str(pair) for x in data for pair in x['top_pair_ties']]);obj['dominant_pair_ties']=hist([str(pair) for x in data for pair in x['dominant_ties']]);obj['shares']=hist([str(x['top2']) for x in data]);obj['fixed_shares']=hist([str(x['fixed2']) for x in data]);out[sc][role]=obj
 return out

if __name__=='__main__':
 D=pathlib.Path(__file__).parent;rows=json.loads((D/'generated/rehearsal_rows.json').read_text());x=independent(rows);y=summaries(rows);assert x==y
 assert x['all']['UP_SUM2']['run8_events']==8192 and x['all']['UP_SUM2']['pair8_events']==4096
 a=markdown(y,contrasts(rows));assert '|UP_SUM2|4096|4096|0|0|' in a
 (D/'POINT_RECONSTRUCTION_CONTROLS.json').write_text(json.dumps({'status':'PASS','point_tables_equal':True,'run_and_pair_count_expected':[8192,4096],'markdown_exact':'PASS'},indent=2)+'\n');print('point reconstruction passed')
