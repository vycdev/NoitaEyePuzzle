import json,pathlib,sys,datetime,time,hashlib
from instrument626 import lag,graph,decisions
from physical626 import verify
from oracle626 import oracle
from rebuild626 import compare
from reduce626 import aggregate,bootstrap,rankings
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';pre=json.load(open(P/'PRECHECK.json'));paths={k:v['path'] for k,v in pre['pins'].items()}
def lines(p):
 with open(p) as f:return [json.loads(x) for x in f if x.strip()]
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def packets():
 src={('515','K0'):lines(paths['515_packets']),('570','K0'):lines(paths['570_k0']),('570','LF4_TC6'):lines(paths['570_lf'])}; data=lines(paths['582_packets'])
 for f in ['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3']:src['582',f]=[x for x in data if x['id']==f and not x['control']]
 return src
def measure(s,f,p):
 l=lag(p['S']);g=graph(p['S'],p['H']);d=decisions(g,l);return {'study':s,'family':f,'trial':p['trial'],'language':p['language'],'book':str(p['book']['id']),**{k:l[k] for k in ('S2','E8')},**{'occ'+str(i+1):x for i,x in enumerate(l['occupancy'])},**{k:g[k] for k in ('passages','extras','offsets','closures','noncommuting','triangles')},'closure_status':g['closure_status'],'conflicts':g['conflicts'],**d}
def render(out):
 lines=['# Standardized sensitivity tables','', 'Language weights are 1/2 each; retained books are equally weighted within language, and trials equally within book. Quantiles use the left-continuous inverse CDF: the first value whose cumulative normalized observed weight reaches p. Missing values are excluded and observed weight is reported.','', '| Study:family | n | S2 mean | five-floor rate | six-floor rate | corner rate |','|---|---:|---:|---:|---:|---:|']
 for k,z in out['cells'].items():lines.append('| '+k+' | '+str(z['n'])+' | '+' | '.join(f"{z['metrics'][m]['standardized']['mean']:.6f}" for m in ['S2','five','six','corner'])+' |')
 return '\n'.join(lines)+'\n'
def pilot():
 start=time.monotonic();src=packets();lf={x['trial']:x for x in lines(G/'lf_physical.jsonl')};rows=[];audits=[]
 for (s,f),ps in src.items():
  for lang in ('en','fi'):
   p=next(x for x in ps if x['language']==lang);q=lf[p['trial']] if (s,f)==('570','LF4_TC6') else p; assert p['S']==q['S'] and p['book']['id']==q['book']['id'];n=verify(q);bad=json.loads(json.dumps(q));bad['S'][0][0]=(bad['S'][0][0]+1)%83; rejected=False
   try:verify(bad)
   except (AssertionError,ValueError):rejected=True
   assert rejected; l=lag(p['S']);g=graph(p['S'],p['H']);o=oracle(p['S'],p['H']);assert l['lag_counts']==o['lag_counts'] and l['opportunities']==o['opportunities'] and g==o['graph'];rows.append(measure(s,f,p));audits.append({'study':s,'family':f,'trial':p['trial'],'characters':n})
 out=aggregate(rows);text=render(out);boot=bootstrap(rows,1000);ranks=rankings(out);checks=compare(rows,out,ranks);assert text and out['cells'] and boot['results'] and ranks and checks;return {'rows':audits,'seconds':time.monotonic()-start,'report':text,'bootstrap_draws':1000,'physical_faults_rejected':len(rows),'independent_checks':checks}
def main():
 start=time.monotonic();src=packets();lf={x['trial']:x for x in lines(G/'lf_physical.jsonl')};rows=[];chars=0;oracle_counts=0
 for (study,fam),ps in src.items():
  books=set()
  for p in ps:
   q=lf[p['trial']] if (study,fam)==('570','LF4_TC6') else p
   assert q['S']==p['S'] and q['book']['id']==p['book']['id'] and q['language']==p['language'];chars+=verify(q)
   rows.append(measure(study,fam,p));bid=(p['language'],p['book']['id'])
   if bid not in books:
    books.add(bid);l=lag(p['S']);g=graph(p['S'],p['H']);o=oracle(p['S'],p['H']);assert l['lag_counts']==o['lag_counts'] and l['opportunities']==o['opportunities'] and g==o['graph'];oracle_counts+=1
  assert len(books)==9
 assert len(rows)==816
 save(G/'rows.json',rows);out=aggregate(rows);rank=rankings(out);boot=bootstrap(rows,1000);save(P/'TABLES.json',out);save(P/'RANKS.json',rank);save(P/'BOOTSTRAP.json',boot);(P/'TABLES.md').write_text(render(out));checks=compare(rows,out,rank)
 save(P/'MAIN.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'n':len(rows),'chars':chars,'oracle_subset':oracle_counts,'independent_checks':checks,'seconds':time.monotonic()-start})
if __name__=='__main__':
 if sys.argv[1]=='pilot':save(P/'PILOT.json',pilot())
 elif sys.argv[1]=='main':main()
