import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
import re
if __name__=='__main__':
 p=ROOT/'notes/E8_KEY_REALITY_20261031.md';s=p.read_text();z=json.loads((D/'HELD.json').read_text());a=json.loads((D/'REALIZED_ANATOMY.json').read_text())['groups']['all']
 # Preserve the printed scientific values while separating estimates from confidence levels.
 def f(x):return f'{x:.6g}'
 def ci(x):return '['+', '.join(f(v) for v in x)+']'
 begin=s.index('Held-out control-minus-selected mean E8');end=s.index('|Metric|',begin)
 s=s[:begin]+f'Held-out control-minus-selected mean E8 shift={f(z["shift"])}, 95% {ci(z["shift95"])}; 10000 whole-key within-language label permutations, mid-p={f(z["p"])}. Paired block median shift={f(z["median"])}, 95% {ci(z["median95"])}. Mean/median intervals combine whole-key bootstrap and source-delete jackknife; paired keys match frozen selection rank to control draw order.\n\n'+s[end:]
 begin=s.index('Saved751 K0 was');end=s.index('The E8 variance itself',begin)
 low=a['low'];rest=a['rest'];tab=['Saved 751 K0 was 37/1024. The following exposed, post hoc contrast compares the207 low cells against the7985 remaining cells; it is descriptive conditioning, not a causal estimate.','', '|Metric|Low E8 / S2-band cells|Remaining cells|','|---|---:|---:|']
 for key in ['S2','E8',*BINS,'J',*FLOORS,'joint','C5']:tab.append('|'+key+'|'+f(low['means'][key])+'|'+f(rest['means'][key])+'|')
 for label,key in [('Largest pair share','largest_pair_share_mean'),('Contributing pairs','contributing_pairs_mean'),('Return runs per block','return_runs_mean'),('Mean run length','run_length_mean')]:tab.append('|'+label+'|'+f(low[key])+'|'+f(rest[key])+'|')
 tab+=['','The largest absolute bin-count difference is bin5_8: −12.6284 returns, versus −11.2792 for bin1_4. Per-pair shares and every run start/length histogram remain in [REALIZED_ANATOMY.json](../results/e8_key_reality_20261031/REALIZED_ANATOMY.json).','']
 s=s[:begin]+'\n'.join(tab)+'\n'+s[end:]
 replacements={'lane3':'lane 3','owner’s98':'owner’s 98','deadline05':'deadline 05','from05':'from 05','unchanged754':'unchanged 754','No752':'No 752','Lane1':'Lane 1','byte-pins751':'byte-pins 751',',748':', 748','Eight754':'Eight 754','includingS2':'including S2','bins,J':'bins, J','floors,C5':'floors, C5','subtractingI':'subtracting I','as754':'as 754','trueSD':'true SD','is7.5%':'is 7.5%','atSD':'at SD','is90%':'is 90%','has500':'has 500','real754':'real 754','exactly1/64':'exactly 1/64','below.03':'below .03','Mixed16':'Mixed 16','bottom16':'bottom 16','is1. Full':'is 1. Full','Full2048':'Full 2048','has35':'has 35','balanced4/4':'balanced 4/4','S2,five':'S2, five','J;679':'J; 679','three2/2':'three 2/2','S2,J5':'S2, J5','keys×32':'keys × 32','keys×4':'keys × 4','only16':'only 16','observed33':'observed 33','uses10000':'uses 10000','language,2048':'language, 2048','first32':'first 32','independent512':'independent 512','aK0':'a K0','exactly6':'exactly 6','underK0':'under K0','use32':'use 32','margin;0':'margin; 0','on64':'on 64','most8':'most 8','pairedC5':'paired C5','shift.07':'shift .07','threshold.05':'threshold .05','At.07':'At .07','below.70':'below .70','selection:32':'selection: 32','keyC5':'key C5','for10%':'for 10%','against5%':'against 5%','is0.993':'is 0.993','and0.053':'and 0.053','forR/J/M':'for R/J/M','to1.26784':'to 1.26784','unchangedK0':'unchanged K0','depth1/64':'depth 1/64','namespace751':'namespace 751','optional679':'optional 679','running752/753':'running 752/753','the207':'the 207','the7985':'the 7985','Bits are−':'Bits are −','Tail:45':'Tail: 45','Window:45':'Window: 45','Narrow:56':'Narrow: 56','≤95,E8':'≤95, E8','≤95,|':'≤95, |','are≥90':'are ≥90','or|J':'or |J','for E8, S2,five':'for E8, S2, five',' ; 32':'; 32',';95%':'; 95%',';10000':'; 10000',';16 balanced':'; 16 balanced'}
 for x,y in replacements.items():s=s.replace(x,y)
 s=re.sub(r'(?<=\d)UTC\b',' UTC',s)
 rep=D/'REPAIRS.json';repairs=json.loads(rep.read_text());msg='Report and pending-handoff spacing repaired from existing receipts, including separating estimates from95% confidence levels; scientific values unchanged.'
 if msg not in repairs['formatting']:repairs['formatting'].append(msg)
 rep.write_text(json.dumps(repairs,sort_keys=True,indent=2)+'\n')
 # Replace draft repair dump with the complete actual repair state.
 begin=s.index('Repairs: {');end=s.index('\n\nThe evidence is conditional',begin)
 s=s[:begin]+'Repairs: six pre-Stage 2 no-value/fixture/launch corrections; zero post-main no-value corrections; zero scientific logic repairs; one formatting-only repair to report/handoff spacing with values unchanged. Namespace/discovery/progress-message bookkeeping is logged separately. The full log is [REPAIRS.json](../results/e8_key_reality_20261031/REPAIRS.json). No main packet or scientific statistic was changed.\n'+s[end:]
 p.write_text(s)
 pending=ROOT/'notes/pending/step755_IDEAS_ROWS.md';t=pending.read_text();head=t[:t.index('|Tier|')];head=head.replace('key stability directly with 8192','key stability directly with 8,192');t=head+'|Tier|Step / idea|Result|Evidence / scope|\n|---|---|---|---|\n|1|755 stable E8 key reality|E8_NOT_KEYED|[Report](../E8_KEY_REALITY_20261031.md); key SD95 [0, .012674]; held shift −.000770, 95% [−.010825, .009285], p=.5732; zero confirmed; lead-only Context+1 / Letter-dependent−1 recommendation.|\n|1|755 held-out corner selection|CORNER_NOT_SHOWN|Exact whole-key p=.10492; C5 selected/control 73/58; no Eye fit or gate credit.|\n';pending.write_text(t)
 st=ledger(formatting_repairs=len(repairs['formatting']));final=json.loads((D/'FINAL.json').read_text());assert finalizer(z,state())==final['label'];final['ledger_hash']=hashlib.sha256((D/'CONTROL_LEDGER.json').read_bytes()).hexdigest();save('FINAL.json',final);(D/'FINAL_RENDER.json').write_text(renderer(z,state()))
 # Validate all markdown links by file metadata only, without opening input contents.
 links=re.findall(r'\]\(([^)]+)\)',s);missing=[x for x in links if not (p.parent/x).resolve().exists()];assert not missing,missing
 seal=json.loads((D/'PRE_STAGE2_SEAL.json').read_text());changed=[n for n,h in seal['pins'].items() if hashlib.sha256((D/n).read_bytes()).hexdigest()!=h];assert not changed,changed
 save('FINAL_REPORT_CHECK.json',{'status':'DONE','report_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pending_sha256':hashlib.sha256(pending.read_bytes()).hexdigest(),'links_checked':len(links),'missing_links':missing,'frozen_scientific_code_changed':changed,'formatting_repairs':len(repairs['formatting']),'shared_ledger_map_AGENTS_README_edits':0,'remaining_tasks':'artifact budget, own-files commit, push'});print('DOC_QA_DONE',flush=True)
