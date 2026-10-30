"""Stage 6 descriptive-only scope audit. Never imports or loads Eye data."""
from common742 import *
import re

def main():
 clock('stage6_scope_before')
 # Shared ledgers are read-only. Running 740/741 rows are excluded from extracts.
 idea=ROOT/'notes/IDEAS.md';mapping=ROOT/'data/research-map.json'
 rows=[];found=[]
 specs=[
 ('WF 1,722 wider cells',r'WF|public.geometry','yes','yes, separately for each exact action cell','local equal/unequal equations, selectors, prefix sharing and sibling distinctness; conditional rails and gap3 index0; 1599 A<=41, 123 A<=3'),
 ('BG DG SF SL CG RF AP NT SP public catalogue',r'BG00|RF11|public.geometry|public.action','yes','yes','local equations and sharing; rail/crossing/gap3 proved only where exact actions retain the property'),
 ('Fixed public positional permutations / known clock shuffles',r'public.{0,25}(permutation|shuffle)|fixed.{0,20}(permutation|rotation)|progressive','yes, when the complete action and reader map are specified','yes if updates are bijections Dprime=D o U and the reader is public','local equations, prefix sharing, sibling distinctness; geometry-specific rail constraints require a new proof'),
 ('Public fixed-rank move-to-front / positional recency',r'fixed.rank|move.to.front|recency','conditional: only if a token names a fixed public site action','conditional on public bijective positional update and reader','general cancellation only; rank/card/deck-dependent choices need state-dependent modelling and are not covered here'),
 ('K0 and unknown near-class / shared-class action tables',r'\bK0\b|near.class|shared.class|class.shared','no: secret action tables, shuffle, bank or swaps','does not reduce to the present public-action compilation','bijective cancellation is formal but leaves unknown action tables; no WF rail, gap3 or fixed-table exclusion transfers'),
 ('Solitaire / Pontifex / Mirdek / Elsie Four / Chaocipher',r'Solitaire|Pontifex|Mirdek|Elsie|Chaocipher','generally no: update depends on secret deck/card state','present fixed-public-U theorem not established','no current compiled constraints transfer without an explicit state-dependent reduction'),
 ('Arithmetic, substitution, rotor and autokey families',r'affine|Quagmire|autokey|rotor|Caesar','depends on the specified family; public arithmetic alone is insufficient','not a claim about models outside Dprime=D o U with injective initial deck','only the abstract equal-site principle when independently modelled; no blanket family exclusion')]
 lines=idea.read_text().splitlines()
 for family,pattern,public,theorem,constraints in specs:
  matches=[]
  for i,line in enumerate(lines,1):
   if re.search(r'(?<!\d)(740|741)(?!\d)',line):continue
   if re.search(pattern,line,re.I):matches.append({'line':i,'excerpt':line[:500]})
  rows.append({'family':family,'public':public,'theorem':theorem,'constraints':constraints,'ledger_matches':len(matches),'examples':matches[:4]})
 # Map discovery is a secondary inventory of labels, never a source of new results.
 def walk(x):
  if isinstance(x,dict):
   identity=' '.join(str(x.get(k,'')) for k in ('id','step','title','name','label'))
   if re.search(r'(?<!\d)(740|741)(?!\d)',identity):return
   if re.search(r'public|\bWF\b|near.class|K0|Solitaire|Chaocipher|fixed.rank|move.to.front',identity,re.I):found.append(identity[:500])
   for v in x.values():walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
 walk(read(mapping))
 sizes=read(D/'ENCODING_SIZES.json');wf=[r for r in sizes if r['cell'].startswith('WF')];mean=sum(r['cp']['compile_seconds']+r['cnf']['compile_seconds'] for r in wf)/4
 forecast={'skeleton':'1027 entirely distinct nominal edge labels, 9 bodies; compile-only structural template, not a legal 1027-face plant','WF_mean_both_compile_seconds':mean,'1722_times_mean_compile_seconds':1722*mean,'1599_times_mean_compile_seconds':1599*mean,'solver_caps_1722_both60_seconds':1722*120,'limitation':'linear dial extrapolation only; new hole widths change action groups and propagation. No wider-grid Eye run, no timing guarantee. A3 degenerate cells should be cheaper.','L24':'same public permutation state count, with additional endpoint comparisons/XORs; no factor24 token-window enumeration'}
 save(D/'TRANSFER.json',{'status':'DESCRIPTIVE_ONLY','rows':rows,'map_label_inventory':sorted(set(found)),'ledger_sha256':sha(idea),'research_map_sha256':sha(mapping),'running_740_741_entries_excluded':True,'forecast':forecast,'unknown_definitions':'conditional classifications explicitly leave unspecified public/state-dependent variants unproved; secret K0 tables never treated as public','Eye_used':False,'weights':0})
 checklist=read(D/'CONTROL_CHECKLIST.json')
 for item in checklist['items']:
  if item['class']=='DESCRIPTIVE':
   item['status']='LATE_DESCRIPTIVE'
   if (D/item['receipt']).exists():item['receipt_sha256']=sha(D/item['receipt'])
 # Preserve the pre-pilot checklist seal; this is a dated descriptive addendum.
 save(D/'CONTROL_CHECKLIST_DESCRIPTIVE_ADDENDUM.json',checklist)
 clock('stage6_checkpoint')
if __name__=='__main__':main()
