"""Derive final step976 cell/pricing receipts from sealed censuses."""
import json,pathlib,datetime,hashlib,collections
ROOT=pathlib.Path(__file__).resolve().parents[1];P=ROOT/'results/fn_redteam_976_20261103';G=P/'generated'
def load(p):return json.loads(p.read_text())
def save(p,o):p.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
def run():
 ladder=load(P/'LADDER.json')['rows'];cells=[]
 for rule in ['T1','H2','H3','B3','L1','B2']:
  for A in [27,30]:
   selected=[]
   for i in range(2):
    name=f'{rule}_A{A}_{i}';rows=[r for r in ladder if r['plant']==name and r['kind']=='truth'];r=max(rows,key=lambda r:r['cap']);selected.append(r)
   exhaustive=all(r['exhaustive']for r in selected);tight=exhaustive and all(r['correct']and min(r['correct'])>=1007 for r in selected)
   label='1X_FINISHES'if tight else'1X_LOOSE'if exhaustive else'1X_CAPPED'
   eligible=tight and all(r['cap']<=600 for r in selected)
   cell={'rule':rule,'A':A,'label':label,'fresh_eligible':eligible,'plants':[{k:r[k]for k in ['plant','cap','status','exhaustive','hits','nodes','depth','seconds','correct']}for r in selected]}
   for p in cell['plants']:p['nodes_per_second']=p['nodes']/p['seconds'];p['explored_fraction']=None;p['fraction_reason']='Joint word/naming tree is data-dependent; no finite denominator or subtree accounting is available.'
   cells.append(cell)
 save(P/'CELL_TABLE976.json',{'cells':cells,'counts':dict(collections.Counter(c['label']for c in cells)),'98_percent_threshold':1007,'equivalence_certificate':'Every emitted alternative has a complete legal key and independent exact 1027-character re-encryption. Unused-label completions change no emitted label or plaintext.'})
 eligible=[c for c in cells if c['fresh_eligible']]
 if eligible:
  print('STAGE3_REQUIRED',[(c['rule'],c['A'])for c in eligible]);return
 # All measured time and node-rate comparisons are descriptive. No depth-based
 # extrapolation is substituted for an unmeasured remaining subtree.
 h3=[r for r in ladder if r['plant'].startswith('H3_A27')and r['kind']=='truth'];growth=[]
 for name in sorted({r['plant']for r in h3}):
  rs=sorted((r for r in h3 if r['plant']==name),key=lambda r:r['cap'])
  growth.append({'plant':name,'runs':[{k:r[k]for k in ['cap','seconds','nodes','depth','status','exhaustive']}for r in rs],'node_rate_growth':[rs[j]['nodes']/rs[j-1]['nodes']if rs[j-1]['nodes']else None for j in range(1,len(rs))]})
 decoys=[r for r in ladder if r['plant'].startswith('H3_A27')and r['kind'].startswith('wrong')];mean=sum(r['wall_seconds']for r in decoys)/len(decoys)
 menu=load(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/free_naming_crib_972_20261103/generated/MENU.json'))['alphabets']['27'];menu_entries=len(menu)
 # Preserve 972's exact allocation and show its remaining completion assumption.
 request={'name':'new1327','status':'NO_GO','submitted':False,'cell':{'rule':'H3','A':27},'workers':1,'machine_hours':40,'prior_allocation_hours':{'pilot_two_truths':4,'gate_12_menu_calls':24,'conditional_eye_five_menus':10,'recount_reserve':2},'arithmetic':'2*2h + 12*2h + 5*2h + 2h = 40h. Per complete menu, a 2h allocation leaves 7200 - measured_decoy_overhead seconds for the true entry and any hard false entries.','menu_entries':menu_entries,'observed_four_wrong_mean_seconds':mean,'optimistic_menu_wrong_overhead_seconds':(menu_entries-1)*mean,'optimistic_true_allowance_within_two_hours_seconds':7200-(menu_entries-1)*mean,'growth':growth,'reason':'No exhaustively recovered 1x cell and no TIGHT_1X cell. The observed joint-search node count has no measured remaining-tree denominator. Continued capped growth supplies no defensible forecast that truth plus matched-control censuses finish inside the priced two-hour menu slots. NO_GO is a budget decision under censored evidence, not a proof of non-recovery or a cipher-family exclusion.','null_scope':'The actual required null work cannot be inferred from four sampled wrong cribs. Sealed 2x companions are replayed separately.','eye_access':False,'gate_credit':0,'blocked_until':'Joint long job releases slot; this is an unsubmitted pricing receipt, not a job request.'}
 replay=load(P/'REPLAY.json')['rows'];null_times=[r['summary']['wall_seconds']for r in replay if r['name'].startswith('H3_A27')and r['kind']in ['null0_1','null1_1']and r['result']=='REPLICATES'];null_max=max(null_times)
 decoy_cost=(menu_entries-1)*mean;available=144000-7200-19*decoy_cost-12*1.5*null_max
 request['reallocated_capacity']={'menu_calls':19,'hard_truth_calls':7,'null_calls':12,'observed_matched_null_max_seconds':null_max,'null_reserve_multiplier':1.5,'all_menu_decoy_seconds':19*decoy_cost,'all_null_search_reserve_seconds':12*1.5*null_max,'delivery_reserve_seconds':7200,'remaining_for_truth_seconds':available,'per_hard_truth_seconds':available/7,'per_hard_truth_hours':available/7/3600,'arithmetic':'(144000 -7200 -19*menu_decoy_cost -12*1.5*observed_null_max)/7','interpretation':'Capacity ceiling only. Censored600-second measurements and unknown remaining joint-tree size do not establish completion inside this ceiling.'}
 request['reason']='No TIGHT_1X cell or exhaustively recovered1x truth. The reallocated40h budget could fund the computed hours per hard truth, but no measured remaining-work fraction supports a completion forecast inside it. NO_GO is an unsupported-price decision; recovery and the cipher family remain UNKNOWN.'
 save(P/'REQUEST_DRAFT_976.json',request);print(json.dumps({'cells':[(c['rule'],c['A'],c['label'])for c in cells],'new1327':request['status']}))
if __name__=='__main__':run()
