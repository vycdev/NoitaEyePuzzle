print('777_SIGNATURE_REPAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from control777 import *
clock('logic_repair2_before');native();ret=G/'retired_epoch2';ret.mkdir(exist_ok=False);(ret/'receipts').mkdir();arch=[]
for stage in ['pilot','main']:
 folder=G/stage;rr=list(rows(folder/'rows.jsonl'));arch.append(dict(stage=stage,counts=dict(collections.Counter(x['id']for x in rr)),row_count=len(rr),rows_sha256=sha(folder/'rows.jsonl'),packets_sha256=sha(folder/'packets.jsonl')));folder.rename(ret/stage)
shutil.copytree(G/'tables',ret/'tables')
for n in ['FIRST_STAGE5_BLOCK.json','PILOT_TABLES.json','PILOT_TIMING.json','PILOT_DROPS.json','PILOT_KILLS.json','STAGE5_CHECKPOINT.json','INSTRUMENT.json','MAIN_ALLOCATION.json','MAIN_DROPS.json','CONTROL_LEDGER.json','CONTROL_LEDGER.sha256','CONTROL_CHECKLIST.json','MENU_SELECTION.json','EPOCH2_PRE_MAIN_SEAL.json']:
 if not(D/n).exists():continue
 shutil.copy2(D/n,ret/'receipts'/n)
 if n.endswith('.json'):
  q=json.loads((ret/'receipts'/n).read_text())
  if isinstance(q,dict)and q.get('task777_bulk_json'):
   shutil.copy2(ret/'receipts'/n,ret/'receipts'/(n+'.original_locator.json'));q['path']=str((ret/'tables'/pathlib.Path(q['path']).name).relative_to(ROOT));assert sha(ROOT/q['path'])==q['sha256'];(ret/'receipts'/n).write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
for p in G.glob('*.log'):shutil.copy2(p,ret/(p.name+'.preserved'))
# Full-size source-independent certificate: no possible action path of odd length<=11 returns to R.
qkeys={}
for q in rows(G/'menu/packets.jsonl'):
 qkeys.setdefault(q['id'],q['key'])
proof=[];witness=[]
for A in [27,30]:
 maxr=2*A-2;bound=max(maxr,43)+12;assert bound<82
 proof.append(dict(N=83,A=A,max_reader=maxr,max_swap_support=43,max_slot_after12=bound,spare82_unreachable=True,parity_flips_every_step=True,odd_gaps_forbidden=[3,5,7,9,11],universal_over_legal_matching_keys=True))
k=qkeys['ARC_SWEEP20'];reach=set(k['read']);dp=[]
for gap in range(1,13):
 reach={u[p]for u in [k['S'],*k['actions']]for p in reach};hit=reach&set(k['read']);dp.append(dict(gap=gap,possible_reader_returns=sorted(hit)))
 if gap%2:assert not hit
for a in ['TWIN_ARC20','PERIOD21_MIX']:
 k=qkeys[a];A=len(k['read']);states={p:(p,[])for p in k['read']}
 for depth in range(3):
  nxt={}
  for p,(start,path)in states.items():
   for letter,u in enumerate(k['actions']):nxt.setdefault(u[p],(start,path+[letter]))
  states=nxt
 end=next(p for p in states if p in k['read']);start,path=states[end];history=list(reversed(path));now=(k['read'].index(end)-sum(x+1 for x in history))%A;last=(k['read'].index(start)-(now+3))%A;word=history+[now,0,0,last];ct=W.codec(k,word);assert ct[3]==ct[6]and all(x!=y for x,y in zip(ct,ct[1:]));assert W.codec(k,ct,True)==word;B.Q759.independent_physical(k,word,ct);witness.append(dict(law=a,key_hash=digest(k),word=word,cipher=ct,equal_clocks=[3,6],gap=3,reachable_from_reset=True))
eye=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled'];assert sum(eye[str(g)]for g in [3,5,7,9,11])==60
save('SIGNATURE_AUDIT_CORRECTION.json',dict(passed=True,role='binding analytic eligibility correction before fresh epoch3 draws',rejected_law='ARC_SWEEP20',reason='All readers<=58 and all swap support<=43. In<=12 right actions no slot can reach82; every action therefore flips numerical parity. An odd-length product cannot map an even reader to an even reader, so all odd gaps3..11 are exactly0 for every legal key/source. Allowed Eye receipt has60 such returns.',universal_certificate=proof,supplied_key_DP=dp,other_law_positive_witnesses=witness,empirical_GAP_KILL_demotion_does_not_waive_exact_contradiction=True))
r=read(D/'REPAIRS.json');r['logic_repairs']+=1;assert r['logic_repairs']<=2;r['events'].append(dict(kind='post_stage5_logic',number=r['logic_repairs'],description='Incorrect no-hard-gap signature claim for ARC_SWEEP20 corrected by universal parity/spare reachability proof. Retire epoch2 pilot and partial main, exclude this analytically contradicted law from comparison, and redraw legal TWIN/Period pilot and main. No numerical main endpoint census was read before retirement; only progress/drop counts were exposed.',fresh_pilot_base=777600000,fresh_main_base=777700000,retired_credit=0));save('REPAIRS.json',r);st=state();st.update(controls_done=True,complete=False,instrument=None,powered=False,killed=False,stage5_started=False,logic_repairs=r['logic_repairs']);seal(st)
m=read(D/'MENU_SELECTION.json');m['selected']=[a for a in m['selected']if a!='ARC_SWEEP20'];m['ranking']=[x for x in m['ranking']if x['id']!='ARC_SWEEP20'];m['analytic_exclusion']={'ARC_SWEEP20':'SIGNATURE_AUDIT_CORRECTION.json'}
for x in m['checks']:
 if x['id']=='ARC_SWEEP20':x['tier']=None;x['analytic_signature_ineligible']=True
save('MENU_SELECTION.json',m);pr=read(D/'PROTOCOL.json');pr['epoch3']=dict(pilot_base=777600000,main_base=777700000,eligible=m['selected'],analytic_exclusion='ARC_SWEEP20 odd-gap contradiction; model recipe unchanged, comparison eligibility corrected');save('PROTOCOL.json',pr)
rehearse();s=state();s['controls_done']=True;seal(s);save('LOGIC_REPAIR2_RETIREMENT.json',dict(passed=True,retired=arch,decision_credit=0,reason='analytic signature contradiction',fresh_redraws_required=True,old_campaign_hash=sha(D/'campaign777_before_signature_repair.py'),new_campaign_hash=sha(D/'campaign777.py')));save('EPOCH3_PRE_STAGE5_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cpp','.cjs']},ledger=sha(D/'CONTROL_LEDGER.json'),checklist=sha(D/'CONTROL_CHECKLIST.json'),signature=sha(D/'SIGNATURE_AUDIT_CORRECTION.json'),before_fresh_stage5=True));checkpoint('logic_repair2',passed=True,eligible=m['selected'],retired_credit=0)
