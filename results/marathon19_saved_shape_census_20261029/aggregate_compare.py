#!/usr/bin/env python3
import driver as D,census as C
import collections,json,math,statistics,datetime,hashlib,pathlib
oldroot=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon19_covariant_forgetting_20261029'); rows=D.loadclosed(D.GEN/'records.jsonl');groups=collections.defaultdict(list)
for z in rows:
 i=z['identity'];groups[i['stage'],i['id']].append(z)
differences=[];checked=collections.Counter();missing=collections.Counter()
def check(path,old,new):
 checked[path.split('/')[-1]]+=1
 for e in D.compare(old,new):differences.append({'path':path,'difference':e})
def dist(a,old,path):
 vals=sorted(v for v in a if isinstance(v,(int,float)) and math.isfinite(v));n=len(vals);no=len(a)-n
 computed={'n':n,'missing':no,'infinite':0,'median':statistics.median(vals) if n else None,'central95':[vals[math.ceil(.025*n)-1],vals[math.ceil(.975*n)-1]] if n else None,'ranks':[math.ceil(.025*n),math.ceil(.975*n)] if n else None}
 if 'eye' in old:computed['inside']=computed['central95'][0]<=old['eye']<=computed['central95'][1] if n else False
 for k,v in computed.items():
  if k in old:check(path+'/'+k,old[k],v)
  else:missing[path+'/'+k]+=1
def cell(c,a,path):
 n=len(a);check(path+'/n',c['n'],n);check(path+'/maximum_run',c['maximum_run'],max(z['Lmax'] for z in a));check(path+'/card/n',c['card']['n'],n)
 for k in C.NAMES:
  nh=sum(z['floor']['hits'][k] for z in a);check(path+'/floor/'+k,c['card']['structure'][k]['hits'],[nh,nh]);check(path+'/floor_required/'+k,c['card']['structure'][k]['required'],math.ceil(.1*n));check(path+'/floor_pass/'+k,c['card']['structure'][k]['pass'],nh>=math.ceil(.1*n))
 j=sum(z['floor']['joint'] for z in a);check(path+'/joint',c['card']['joint'],[j,j]);check(path+'/doubles',c['card']['doubles'],sum(z['doubles'] for z in a))
 for k,v in c['card']['scalars'].items():
  vals=sorted(z[k] for z in a);q=lambda p:vals[max(0,math.ceil(p*n)-1)];eye=v['eye'];obj={'central95':[q(.025),q(.975)],'central50':[q(.25),q(.75)],'median':q(.5),'pass':q(.025)<=eye<=q(.975),'le':sum(x<=eye for x in vals),'ge':sum(x>=eye for x in vals)}
  for x,y in obj.items():check(path+'/scalar/'+k+'/'+x,v[x],y)
 counts=collections.Counter()
 for z in a:
  t=D.adapt(z)
  for k in ('corner','triple','onset_corner','onset_exact'):counts[k]+=t[k]
 check(path+'/counts',c['counts'],dict(counts))
 for k in ('S2','E8','E8_exact','C6','D66'):
  field='E8' if k=='E8_exact' else k;dist([z[field] for z in a],c[k],path+'/'+k)
 for i,k in enumerate(('F_early','F_late','log_rate_slope','R_early_over_R_flat')):dist([z['marginals'][i] for z in a],c['marginals155'][k],path+'/marginal/'+k)
 for k,part in [('full',None),('without_E1_W1','dropped')]:
  d=[z[part] if part else z for z in a];h=c['runs64'][k]
  check(path+'/run13/'+k,h['run13'],sum(z['run13'] for z in d))
  for field in ('Lmax','N4','N8','RF'):dist([z[field] for z in d],h['statistics'][field],path+'/runs/'+k+'/'+field)
 bins=[sum(z['bins'][i] for z in a) for i in range(5)];op=[sum(z['bin_opportunities'][i] for z in a) for i in range(5)];check(path+'/pooled_counts',c['pooled_counts'],bins);check(path+'/pooled_opportunities',c['pooled_opportunities'],op);check(path+'/pooled_rates',c['pooled_rates'],[x/y if y else None for x,y in zip(bins,op)]);check(path+'/onset_D66',c['onset_D66'],sum(D.adapt(z)['onset_corner'] and z['D66']<=7.814727903251179 for z in a))
 if 'mask_template_count' in c:check(path+'/mask_template_count',c['mask_template_count'],sum(z['mask_template'] for z in a))
for stage in C.STAGES:
 report=json.load(open(oldroot/(stage.upper()+'.json')))
 for arm,c in report['cells'].items():
  a=groups[stage,arm];cell(c,a,f'{stage}/{arm}/all')
  for lang,sub in c['per_language'].items():cell(sub,[z for z in a if z['identity']['language']==lang],f'{stage}/{arm}/{lang}')
manifest=json.load(open(oldroot/'GENERATED_MANIFEST.json'));pins={pathlib.Path(x['path']).name:x for x in manifest['files']};hashes={}
for stage in C.STAGES:
 name=stage+'_scores.jsonl';raw=(oldroot/'generated'/name).read_bytes();sha=hashlib.sha256(raw).hexdigest();assert sha==pins[name]['sha256'] and len(raw)==pins[name]['bytes'];seal=json.load(open(oldroot/(stage.upper()+'_CLOSED_SEAL.json')));assert any(x['sha256']==sha and x['bytes']==len(raw) and pathlib.Path(x['path']).name==name for x in seal['files']);hashes[name]={'bytes':len(raw),'sha256':sha}
D.write(D.O/'AGGREGATE_COMPARISON.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'field_checks':sum(checked.values()),'checks_by_leaf':dict(checked),'mismatches':differences,'absent_comparable_fields':dict(missing),'historical_score_file_pins':hashes,'scope':'All common scalar/card/distribution/pooled/run numerical fields, combined stage-arm and EN/FI subcells; confidence/selection/p-value decision fields are historical-only, not new census estimands. Old card scalar median is lower-middle, new primary summary arithmetic.'});print('checks',sum(checked.values()),'mismatches',len(differences),'missing',len(missing));print(differences[:4])
