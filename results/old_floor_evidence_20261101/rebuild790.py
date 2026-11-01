print('790_EMPTY_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from census790 import *
import attribute790 as A
import conditional790 as Q
import protocol790 as P

def main():
 import argparse
 ap=argparse.ArgumentParser(description='Read-only saved-evidence rebuild; no keys/ciphertexts, scheduler imports or fresh test. Output must be new task-local generated storage.')
 ap.add_argument('--out',required=True);args=ap.parse_args();out=pathlib.Path(args.out).resolve();assert out.is_relative_to(G)and not out.exists();out.mkdir(parents=True)
 by=load();old=read(G/'census/CENSUS_ALL.json');z=build(by);assert canon(z)==canon(old);export(z,out/'census')
 for n in ['CENSUS_ALL.json','CENSUS.md','CENSUS_782.json','CENSUS_787.json','NULLS.json']:assert (out/'census'/n).read_bytes()==(G/'census'/n).read_bytes()
 attrs=list(rows(G/'attribution.jsonl'));original=read(G/'ATTRIBUTION_ALL.json');groups={}
 for name in original['groups']:
  study,a,tag=name.split('/',2);v=[r for r in attrs if r['study']==study and r['id']==a and(tag=='all'or tag in ['en','fi']and r['language']==tag or tag.startswith('book/')and str(r['book'])==tag[5:])];groups[name]=A.summarize_attr(v)
 assert canon(groups)==canon(original['groups']);save('ATTRIBUTION_GROUPS.json',groups,out)
 cond=read(G/'CONDITIONAL_ALL.json');comparisons={};nullbands={}
 for name in cond['comparisons']:
  study,pair,tag=name.split('/',2);a,b=pair.split(':');pp=join(by[study],a,b);v=[(x,y)for x,y in pp if tag=='all'or tag in ['en','fi']and x['language']==tag or tag.startswith('book/')and str(x['book'])==tag[5:]];comparisons[name]=Q.summarize_pairs(v)
 for name in cond['null_S2_bands']:
  study,a,tag=name.split('/',2);pp=join(by[study],a,a+'_NULL');pp=[(x,y)for x,y in pp if tag=='all'or tag in ['en','fi']and x['language']==tag or tag.startswith('book/')and str(x['book'])==tag[5:]];q={}
  for i,j in itertools.product([False,True],repeat=2):
   sub=[(x,y)for x,y in pp if x['_p']['base_hits']['S2_band']==i and y['_p']['base_hits']['S2_band']==j]
   q[str(int(i))+str(int(j))]=dict(n=len(sub),parent_base=sum(x['_p']['base']for x,y in sub),null_base=sum(y['_p']['base']for x,y in sub),events={ep:paired([x['_p'][ep]for x,y in sub],[y['_p'][ep]for x,y in sub])for ep in ['old','merged','CM5F','CMm5']})
  nullbands[name]=q
 assert canon(comparisons)==canon(cond['comparisons'])and canon(nullbands)==canon(cond['null_S2_bands']);rebuilt=dict(cond,comparisons=comparisons,null_S2_bands=nullbands);save('CONDITIONAL_ALL.json',rebuilt,out);assert canon(read(out/'CONDITIONAL_ALL.json'))==canon(cond)
 assert canon(P.make_protocol())==canon(read(D/'PROSPECTIVE_PROTOCOL.json'))
 powr=read(D/'POWER.json');checks=0
 for tag in ['per_endpoint','familywise_diagnostics','null_first']:
  for v in powr[tag]:
   actual=P.power(v['n'],v['discordance_rate'],v['share'],int(v['alpha'].split('/')[1]),v['minimum_discordances']);assert canon(actual)==canon(v);checks+=1
 for v in powr['required80'].values():
  if 'n'in v:
   assert canon(P.power(v['n'],v['power']['discordance_rate']))==canon(v['power']);assert v['power']['power_lower']>=.8 and v['previous']['power_lower']<.8;checks+=1
 for v in powr['saved_rate_forecast']:assert canon(P.power(powr['max_N_conservative'],v['saved_rate']))==canon(v['power_at_2to1']);checks+=1
 for v in attrs:
  assert v['raw_closures']-v['merged_closures']==v['parallel_self_retrace_closures']+v['nondegenerate_multiplicity_excess']-v['merged_walks_without_raw_cover']
 save('REBUILD.json',dict(status='PASS',input_rows=sum(map(len,by.values())),canonical_census_products=5,attribution_groups=len(groups),conditional_groups=len(comparisons),null_band_strata=len(nullbands),power_products=checks,no_fresh_draws=True),out)
 save('ALL_TABLES_EMPTY_REBUILD.json',dict(read(out/'REBUILD.json'),output=str(out.relative_to(ROOT))))
 print(canon(read(out/'REBUILD.json')),flush=True)
if __name__=='__main__':main()
