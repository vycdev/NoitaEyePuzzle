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
 specs.extend([
 ('IM24-WT10 ten-site aperture',r'IM24-WT10','public once mask, aperture, reset and reader bank are fixed','yes under the same bijective initial-label-map assumptions','general equal/unequal site equations and prefix sharing; prove alphabet embedding and any parity/gap3 rule separately'),
 ('IM30-DICE24 (three S4 voices plus C11)',r'IM30-DICE24','yes for the published complete seeded actions, routes and readers; hidden seed/readers require extra parameters','yes for a single injective initial-label map and blockwise public permutation updates','general local site comparisons and sharing; no WF rail/crossing/gap3 transfer'),
 ('710-PAIR_CAGE / 710-PAIR_HINGE',r'710-PAIR_CAGE|710-PAIR_HINGE','mixed: public P_h or action recipe is insufficient if seeded T tables are secret','conditional after every seeded table and reader is fixed publicly','general cancellation with previous-letter context h included; A-dependent cages need a separate alphabet-embedding proof; no WF gap3 claim'),
 ('Fixed affine shuffle with letter cuts; fixed faro/interleave/held swap',r'affine83.card|fixed82.tail|fixed41.41|fixed.hold GAK','yes only for each fully specified Q and rank/read-bank parameterization','yes when every event is a public positional permutation and D0 is injective','general local equal/unequal equations and sharing; unknown arbitrary Q is not covered; WF bank/parity/maximum-A bounds do not transfer'),
 ('Fixed-rank prefix reversal / inclusive prefix flip',r'prefix.flip|prefix.reversal|reverse positions0','yes once reader/reversal ranks are public or explicitly included as shared finite parameters','yes for the fixed positional update; no arbitrary secret bank claim here','general local site constraints; no WF no-double, parity or gap3 theorem follows'),
 ('Literal word-keyed swap-or-not / SHA and per-letter shuffles',r'swap.or.not|hashes into an initial83.card|word.keyed reflection','yes per completely pinned literal key; the unrestricted secret-key family is not public-action','conditional per pinned table; no letter-only reduction of unknown hash tables','general cancellation per fixed literal cell; no family-wide exclusion or secret-word search is supplied'),
 ('IM30-CUE_ROLL',r'IM30-CUE_ROLL','known tables per seed, but mode/last-label replacement is not the WF update law','no reduction established to one injective D0 followed by public site updates','no current iff comparison or opening-tree transfer asserted'),
 ('Homophonic / repeated-label decks',r'homophonic|repeated.card','may have public actions, but initial labels need not be injective','the equal-label iff equal-site theorem fails without injectivity','unequal labels still imply unequal sites for public permutation updates; equal-pair and ciphertext-prefix letter sharing do not follow')])
 lines=idea.read_text().splitlines()
 inventory=[]
 for i,line in enumerate(lines,1):
  if re.search(r'(?<!\d)(740|741)(?!\d)',line):continue
  if line.startswith('|') and re.search(r'public|known|seeded',line,re.I) and re.search(r'action|permutation|shuffle|generator|right.multipl|update',line,re.I):
   categories=[family for family,pattern,*rest in specs if re.search(pattern,line,re.I)]
   inventory.append({'line':i,'excerpt':line[:1100],'transfer_categories':categories,'status':'conditional category; see table assumptions' if categories else 'insufficient action definition in ledger row; no transfer claimed'})
 save(D/'PUBLIC_ACTION_INVENTORY.json',inventory)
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
 save(D/'TRANSFER.json',{'status':'DESCRIPTIVE_ONLY','rows':rows,'map_label_inventory':sorted(set(found)),'complete_ledger_candidate_inventory':'PUBLIC_ACTION_INVENTORY.json','inventory_scope':'Every matching public/known/seeded action row retained; unspecified recipes are explicitly unproved. Public factory code does not make secret key-specific tables public.','ledger_sha256':sha(idea),'research_map_sha256':sha(mapping),'running_740_741_entries_excluded':True,'forecast':forecast,'unknown_definitions':'conditional classifications explicitly leave unspecified public/state-dependent variants unproved; secret K0 tables never treated as public','Eye_used':False,'weights':0})
 checklist=read(D/'CONTROL_CHECKLIST.json')
 for item in checklist['items']:
  if item['class']=='DESCRIPTIVE':
   item['status']='LATE_DESCRIPTIVE'
   if (D/item['receipt']).exists():item['receipt_sha256']=sha(D/item['receipt'])
 # Preserve the pre-pilot checklist seal; this is a dated descriptive addendum.
 save(D/'CONTROL_CHECKLIST_DESCRIPTIVE_ADDENDUM.json',checklist)
 clock('stage6_checkpoint')
if __name__=='__main__':main()
