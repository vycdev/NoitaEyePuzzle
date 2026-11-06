"""COUNTGATE1141 exact image/projection sums and certified bounds, unchanged."""
from fd3b_1153_solver import *
defs(ROOT/'scripts/fv1148_count.py',{'random_packet'},globals())

def logsum(vals):
 m=max(vals);return m+math.log10(sum(10**(v-m) for v in vals))
def count_rows():
 rows=[]
 for name in CODECS:
  for layer in LAYERS:
   q=spec(name)['q'];K=math.factorial(83) if layer=='SUB' else 83**(int(layer[-1]) if layer.startswith('ADD') else 1)
   row=dict(codec=name,family=spec(name)['family'],layer=layer,mechanical_count=1 if layer=='SUB' else K,naming_count=K if layer=='SUB' else 1,paid_key_count=K,mechanical_bits=0 if layer=='SUB' else math.log2(K),naming_bits=math.log2(K) if layer=='SUB' else 0,alias_classes_upper_bound=K,all_text_alias_note='Upper bound is paidkeycount; alias classes never exceed it. ADD/DIFFkeys differ on the first source emission at each visited phase. SUBunusedrawlabels cause aliases and cannot be charged as distinctfunctions without a support proof.',reach='Nonconstant. Exact finite projected image counts or certified upper/lower cardinalities, summed per sharedkey; never a product of averaged reaches.')
   if name.startswith('HUFF'):
    d=huff_dfa(name);counts=language_counts(d,max(L));P=prefix_count(d,49,L[0]);prod=math.prod(counts[n] for n in L);e49=math.log10(K)+math.log10(P)-49*math.log10(83);efixed=math.log10(prod)-1027*math.log10(83);efull=math.log10(K)+efixed
    row.update(exact_projected_raw_prefixes49=P,exact_raw_body_image_counts={str(n):counts[n] for n in L},expected_paid49_exact_log10=e49,expected_alias1027_upper_log10=efull,expected_alias1027_lower_log10=efixed,proof='A deterministic automaton recognizes exactly (legalprefixcodewords)*,digit1,0..w-1zeros at chunk boundaries. It is independently checked against literal unpadding and parsing. For every fixed layer key the packet map and prefix map are bijections, so its legal language cardinalities are invariant. Completebodyimagecounts multiply only AFTER fixing that key; summing identical cardinalities over keys is exact for paidexpectation. Alias quotient can only reduce thefullsum.',exact_E49_expression=f'{K}*{P}/83^49',exact_paid_E1027_expression=f'{K}*product(W[L_b])/83^1027')
    if layer=='SUB' and q==5:
     # Prove everyrawlabel occurs in some accepted98cell word. Distinct
     #permutations then differ on the ciphertext of some named A27source.
     reach={0};witnesslabels=set();good=list(d['accept']);co=[good]
     for _ in range(98):co.append([any(co[-1][j] for j in r) for r in d['transitions']])
     for t in range(98):
      nxt=set()
      for st in reach:
       for x,j in enumerate(d['transitions'][st]):
        if co[97-t][j]:witnesslabels.add(x)
        nxt.add(j)
      reach=nxt
     assert witnesslabels==set(range(83));row.update(alias_classes=K,expected_alias1027_exact_log10=efull,expected_alias1027_lower_log10=efull,all_text_alias_note='All83rawlabels occur in accepted98cellwords (complete reachability/coreachability census). Two distinct output permutations disagree on some legal named source; all83!permutations are distinct total functions within this literal tree.')
   else:
    first=27 if name in ['LZ78','LZ77'] else 1 if name=='LZW' else 4
    upper=math.log10(K)+math.log10(first)+48*math.log10(64)-49*math.log10(83)
    row.update(expected_paid49_upper_log10=upper,expected_alias1027_upper_log10=math.log10(K)+1027*math.log10(64/83),first_raw_chunk_support_upper_bound=first,proof='Everybinaryrawchunk has64choices. LZ78/LZ77muststartwitha literal(27firstchunkchoices); LZWfixed12bitclear27hasfirst6bits0(1choice); ARITH16bitlength<=4095hasfourhighzerobits(4firstchunkchoices). A49prefixextendibletoafull98cellbodycannotbeempty-source termination. Even ignoring ALLlater grammar restrictions gives first*64^48prefixes perkey. Every fixed keyedlayer is prefix-bijective, so the sum isKtimes this bound. The full rawlanguage is a subset of64^1027. No model-state counts or average reaches are substituted.')
   if q==2 and layer=='SUB':status='REFUTED_BY_64_LABEL_BOUND';admitted=False
   elif row.get('expected_paid49_upper_log10',row.get('expected_paid49_exact_log10',0))<0:status='COUNT_FAIL_E49';admitted=False
   elif row.get('expected_alias1027_lower_log10',-999)>-6:status='COUNT_FAIL_FULL_ALIAS';admitted=False
   elif row.get('expected_paid49_exact_log10',-999)>=0 and row['expected_alias1027_upper_log10']<=-6:status='COUNT_PASS';admitted=True
   else:status='UNRESOLVED_CERTIFIED_INTERVAL';admitted=False
   row.update(status=status,admitted=admitted);rows.append(row)
 return rows

def menus(rows):
 ans=[]
 for q in [2,5]:
  for layer in LAYERS:
   rs=[r for r in rows if r['codec'].startswith(f'HUFF_{q}_') and r['layer']==layer];e49=logsum([r['expected_paid49_exact_log10'] for r in rs]);upper=logsum([r['expected_alias1027_upper_log10'] for r in rs]);lower=max(r['expected_alias1027_lower_log10'] for r in rs)
   status='REFUTED_BY_64_LABEL_BOUND' if q==2 and layer=='SUB' else 'COUNT_FAIL_E49' if e49<0 else 'COUNT_FAIL_FULL_ALIAS' if lower>-6 else 'COUNT_PASS' if upper<=-6 else 'UNRESOLVED_CERTIFIED_INTERVAL'
   ans.append(dict(codec=f'HUFF_{q}_MENU',members=[r['codec'] for r in rs],layer=layer,paid_key_count=sum(r['paid_key_count'] for r in rs),expected_paid49_exact_log10=e49,expected_alias1027_upper_log10=upper,expected_alias1027_lower_log10=lower,status=status,admitted=status=='COUNT_PASS',proof='Unknown tree is paid as one of two listed literal branches. Epaid is exactly the sum. Aliased alltextfunctions across trees are conservatively upperbounded by that sum and lowerbounded by either single tree, never averaged. Solver must receive onlyMENU/radix, never the plantedtreechoice.'))
 return ans

def menu_solve(name,ct,layer,cap=45):
 if not name.endswith('_MENU'):o=solve(name,ct,layer,cap);o['selected_codec']=name;return o
 members=[name.replace('MENU',t) for t in ['ENGLISH','UNIFORM']];calls=[];start=time.monotonic()
 for member in members:
  remain=cap-(time.monotonic()-start)
  if remain<=0:return dict(status='UNKNOWN',reason='TREE_MENU_CAP',branches=calls)
  o=solve(member,ct,layer,remain);calls.append(dict(codec=member,status=o['status']))
  if o['status']=='SAT':return o|dict(selected_codec=member,branches=calls)
  if o['status']=='UNKNOWN':return o|dict(selected_codec=member,branches=calls)
 return dict(status='UNSAT',branches=calls,proof='Both frozen prefixcode trees are exactly illegal under every stated key.')

def run():
 clock('stage3_count_before');rows=count_rows();ms=menus(rows);ns=dict(globals());defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns)
 try:ns['admission_report'](label='AVERAGED_REACH_MUTANT',mechanical_count=83,naming_count=1,alias_classes=83,reach=[27,64],first_death=lambda _:None,proof={});bad=False
 except AssertionError:bad=True
 assert bad
 write(R/'COUNTGATE1153.json',dict(status='BOUNDS_AND_EXACT_DFA_COUNTS_SETTLED',rule='UNCHANGED1141:Epaid49>=1 AND Eall-text-alias1027<=1e-6',adapter=pin(ROOT/'scripts/m96_1141_countgate.py'),prior_adapters=[pin(ROOT/'scripts/fd1145_count.py'),pin(ROOT/'scripts/fv1148_count.py')],rows=rows,unknown_tree_menus=ms,averaged_reach_mutant_rejected=bad,qualification='Literal subbranches are reported separately; all prospective Huffmanpoweruses unknownMENU and pays both trees. A fullHUFFunion including SUBfails; no ownergate or exclusion claim is transferred between these different parameter spaces.'))
 checkpoint('stage3 exact DFA COUNT inequalities and certified LZ arithmetic prefix failures')
 # Mandatory64paired seed horizons for each nonrefuted operational arm.
 operational=ms+[r for r in rows if not r['codec'].startswith('HUFF')];horizons=[]
 for arm in operational:
  if arm['status'].startswith('REFUTED'):continue
  hs=[]
  for i in range(64):
   ct=random_packet(1150200000+i);death=None;last='SAT'
   for b in range(1,10):
    o=menu_solve(arm['codec'],ct[:b],arm['layer'],8)
    last=o['status']
    if last=='UNSAT':death=sum(L[:b]);break
    if last=='UNKNOWN':death='UNKNOWN';break
   hs.append(dict(seed=1150200000+i,unconditioned=death,conditioned=death,full_horizon_status=last))
  horizons.append(dict(codec=arm['codec'],layer=arm['layer'],samples=64,horizons=hs,summary=ns['summary']([r['unconditioned'] if isinstance(r['unconditioned'],int) else None for r in hs])))
  print('HORIZON',arm['codec'],arm['layer'],horizons[-1]['summary'],flush=True)
 write(R/'COUNT_HORIZONS1153.json',dict(status='COMPLETE',rows=horizons,qualification='As in1148, reportedhorizon is a certified complete-body UNSAThorizon, not earliest possible partial-blockdeath. COUNTfixednumericcells is empty; conditionalreplay is intentionallyidentical. Stage5separatelysamples opening-conditionedpackets. The exact fullhorizonsolver is called on completedbodies with allkeysshared. None is a readability search.'))
 clock('stage3_complete',admitted_literal_arms=sum(r['admitted'] for r in rows),admitted_unknown_tree_arms=sum(r['admitted'] for r in ms));checkpoint('stage3 sixtyfour exact completed-body horizon controls per operational arm')
if __name__=='__main__':run()
