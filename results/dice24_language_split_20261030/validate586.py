import json,statistics,random,math,collections,hashlib
from scipy.stats import beta
from run586 import P,G,clock,gen,rows,audit,save,F,jobs
clock('before_validation')
old=rows(G/'main.jsonl');orig=json.loads((G/'main_scores.json').read_text());by={(q['id'],q['trial']):q for q in old}; scored={(q['id'],q['trial']):q for q in orig}
ids={lang:sorted(q['trial'] for q in orig if q['language']==lang and q['id']=='K0')[:4] for lang in ('en','fi')};chosen=set(sum(ids.values(),[]));js=[j for j in jobs(586100000,16) if j['trial'] in chosen];dest=G/'replay_empty';dest.mkdir(exist_ok=False);gen(js,dest/'packets.jsonl');packets=rows(dest/'packets.jsonl');rs,chars=audit(packets)
assert all(q==by[q['id'],q['trial']] for q in packets);assert all(q==scored[q['id'],q['trial']] for q in rs)
assert set((x['language'],x['id']) for x in orig)=={(l,f) for l in ('en','fi') for f in ('K0','DICE24','K0_NULL','DICE24_NULL')}
save(P/'REGENERATION.json',{'status':'PASS','trials':ids,'carriers':len(packets),'physical_characters':chars,'comparison':'parsed canonical packet and independent score JSON identical; empty owned directory','language_family_labels':'all 8 expected combinations'})
clock('regeneration_checkpoint');clock('before_table_rebuild')
def cp(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def quant(a):
 a=sorted(x for x in a if x is not None)
 if not a:return [None]*3
 def q(p):
  i=(len(a)-1)*p;lo=int(i);hi=math.ceil(i);return a[lo]+(a[hi]-a[lo])*(i-lo)
 return [q(p) for p in (.025,.5,.975)]
labels=('1_4','5_8','9_16','17_32','33_64');stats=('S2','E8','early','late')
def get(r,s):return r[s] if s in ('S2','E8') else r['occupancy'][0 if s=='early' else 1]
def table(rs):
 out={}
 for lang in ('en','fi'):
  out[lang]={}
  for family in ('K0','DICE24','K0_NULL','DICE24_NULL'):
   a=[r for r in rs if r['language']==lang and r['id']==family];n=len(a); assert n==16
   z={'n':n,'quantiles':{s:quant([get(r,s) for r in a]) for s in stats},'occupancy_quantiles':{l:quant([r['occupancy'][i] for r in a]) for i,l in enumerate(labels)},'pooled_bins':{l:{'hits':sum(r['counts'][i] for r in a),'opportunities':sum(r['bin_opportunities'][i] for r in a)} for i,l in enumerate(labels)},'floor_passes':{},'joint':{},'corner':{},'undefined_E8':sum(r['E8'] is None for r in a),'closures':dict(collections.Counter(r['closure_status'] for r in a))}
   for f in F.T:
    k=sum(r['hits'][f] is True for r in a);z['floor_passes'][f]={'count':k,'interval':cp(k,n),'unknown':sum(r['hits'][f] is None for r in a)}
   for s in ('joint','corner'):
    k=sum(r[s] is True for r in a);z[s]={'count':k,'interval':cp(k,n)}
   out[lang][family]=z
 return out

def effects(rs):
 rng=random.Random(586100999);out={}; vals={}
 for lang in ('en','fi'):
  b={(r['id'],r['trial']):r for r in rs if r['language']==lang};ts=sorted(r['trial'] for r in rs if r['language']==lang and r['id']=='K0');vals[lang]={};out[lang]={}
  for stat in stats:
   d=[get(b['K0',t],stat)-get(b['DICE24',t],stat) for t in ts if get(b['K0',t],stat) is not None and get(b['DICE24',t],stat) is not None];vals[lang][stat]=d
   bs=[statistics.mean(rng.choices(d,k=len(d))) for _ in range(10000)] if d else []
   out[lang][stat]={'n':len(d),'mean':statistics.mean(d) if d else None,'bootstrap_CI':([quant(bs)[0],quant(bs)[2]] if bs else None)}
 out['EN_minus_FI']={}
 for stat in stats:
  a=vals['en'][stat];b=vals['fi'][stat];bs=[statistics.mean(rng.choices(a,k=len(a)))-statistics.mean(rng.choices(b,k=len(b))) for _ in range(10000)] if a and b else []
  out['EN_minus_FI'][stat]={'mean':statistics.mean(a)-statistics.mean(b) if a and b else None,'bootstrap_CI':[quant(bs)[0],quant(bs)[2]] if bs else None}
 return out
z=table(orig);e=effects(orig);save(P/'ROWS.json',orig);save(P/'TABLES.json',{'families':z,'paired_effects':e,'bootstrap':'10000 whole paired blocks per language, percentile 95%, seed 586100999'});save(dest/'tables.json',{'families':table(json.loads((P/'ROWS.json').read_text())),'paired_effects':effects(json.loads((P/'ROWS.json').read_text())),'bootstrap':'10000 whole paired blocks per language, percentile 95%, seed 586100999'});assert json.loads((dest/'tables.json').read_text())==json.loads((P/'TABLES.json').read_text());clock('tables_checkpoint')
