"""Consolidate certified witnesses while preserving every earlier capped query."""
from sd1151_stage3 import receipt
from sd1151_sourcesat import *

def main():
 clock('stage3_consolidate_before');src=read(R/'SOURCESAT1151.json');assert src['status']=='COMPLETE';old=G/'source_runs/before_final_consolidation.json';write(old,src);changes=[]
 for row in src['rows']:
  name=row['id']
  for grammar in ('G_NAT','G_FREE'):
   if row[grammar]['verdict']=='WITNESS':continue
   p=G/f'witnesses/{name}_{grammar}.json'
   if p.exists():
    r=receipt(p,grammar);r['earlier_verdict']=row[grammar]['verdict'];row[grammar]=r;changes.append(dict(id=name,grammar=grammar,new='WITNESS'))
  if row['G_NAT']['verdict']=='WITNESS' and row['G_FREE']['verdict']!='WITNESS':row['G_FREE']=dict(row['G_NAT'],grammar='G_FREE',proof='Exact validated natural witness also belongs to the free grammar.');changes.append(dict(id=name,grammar='G_FREE',new='WITNESS'))
 src['rows'].sort(key=lambda r:src['scope_order'].index(r['id']));src['consolidation']=dict(earlier_queries=pin(old),new_certified_witnesses=changes);write(R/'SOURCESAT1151.json',src)
 tax=read(R/'TAXONOMY1151.json')
 for r in tax['secondary']:
  if r['id'] in ('CK_ROTATE_LENGTH','CK_PT_REPLAY','CK_CT_REPLAY_ONE'):r['conditioning_subtype']='KEY_CONDITIONED necessary dial equalities; not a universal all-key exclusion. The requested binary taxonomy needs this distinction within its non-intrinsic branch.'
 write(R/'TAXONOMY1151.json',tax)
 proto=read(R/'PRICE_PROTOCOL1151.json');proto['original_interval_wording']=proto['confidence'];proto['confidence']='Fixed-book stratification: the zero-event95%upper bound is valid byAM-GM; nonextreme no-double estimates use95%Hoeffding bounds. Exact necessary source/key prices strengthen only the lower cost endpoint. Conditional IIDhomophone fractions are exact per source, with a separately labelled source bootstrap.';write(R/'PRICE_PROTOCOL1151.json',proto)
 write(R/'SOURCE_FINAL_PROTOCOL1151.json',dict(initial_spec=pin(R/'SOURCESAT_SPEC1151.json'),grammar_unchanged=GRAMMAR,book_pool=[book_pool()[0]],amendments=[pin(R/p) for p in ('METRIC_GUARD1151.json','CAUSAL_SOURCE_FIX1151.json','SOURCE_AMENDMENT1151.json','LINEAR_CONTROLS1151.json','LINEAR_COMPILER_CONTROLS1151.json') if (R/p).exists()],current_code=[pin(p) for p in (ROOT/'scripts').glob('sd1151_*') if p.suffix in ('.py','.cpp')],qualification='All implementation repairs and supplemental witness strata occurred on exposed synthetic development data, before any fresh recovery seed. The original key spaces/encoders, literal contract thresholds and source grammar remain unchanged. Frozen owner power begins only at POWER_FREEZE1151. Caps and the interrupted queries give no negative credit.',same_old_greedy_domain_counterexample_established=False,greedy_conclusion='New G_NATwitnesses rescue design-level existence under the requested fresh-book4gramgrammar. They do not disprove old finite-prefix exhaustions or regrade old fixed-key/fixed-book packets. Future admission should retain greedy as a cheap witness front end and replace its rejection disposition with exact UNSAT-or-CAP logic.'))
 clock('stage3_consolidate_complete',free_counts=dict(collections.Counter(r['G_FREE']['verdict'] for r in src['rows'])),natural_counts=dict(collections.Counter(r['G_NAT']['verdict'] for r in src['rows'])))
if __name__=='__main__':main()
