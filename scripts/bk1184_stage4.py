"""Frozen Eye legality comparisons; crib gates never authorize a guessed crib."""
from bk1184_common import *
from bk1184_stage1 import make_null
def fd_bounds(r):
 if r['status']=='SAT':return [1028,None]
 v=r.get('first_death_cell')
 return [v,v] if v is not None else r.get('first_death_bracket',[1,None])
def compare(eye,controls):
 e=fd_bounds(eye);cc=[fd_bounds(r['result']) for r in controls];rank=dict(less=sum(c[1] is not None and c[1]<e[0] for c in cc),equal=sum(c[0]==c[1]==e[0]==e[1] for c in cc),greater=sum(e[1] is not None and c[0]>e[1] for c in cc),total=12);rank['unresolved']=12-rank['less']-rank['equal']-rank['greater']
 label='SURVIVAL_EXCESS' if all(c[1] is not None for c in cc) and e[0]>=max(c[1] for c in cc)+20 else 'NO_EXCESS' if e[1] is not None and any(e[1]<c[0]+20 for c in cc) else 'INDETERMINATE'
 return dict(rank=rank,label=label,eye_first_death_interval=e,control_intervals=cc,point_rank=rank['unresolved']==0)
def score_sat(r,name,tag,ct):
 if r['status']!='SAT':return None
 o=read(ROOT/r['output']['path']);m=host(name);assert replay(m,o['plaintext'],o['sigma'],o['h'])==ct
 op=G/f'outputs/readability_{tag}.json';mon=child('scripts/bk1184_readability.py',[ROOT/r['output']['path'],op],60,'readability_'+tag);assert mon['reason']=='EXIT';sc=read(op);text=[''.join(ABC[a] for a in row) for row in o['plaintext']]
 if sc['accepted_v3']:
  alert=dict(host=name,exact_text=text,model=m,sigma=o['sigma'],h=o['h'],readability=sc,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),exact_reencryption=True,scope='Report-only legality witness; owner recovery status separately recorded.');write(R/f'ALERT_{name}1184.json',alert);print('ALERT_READABLE_EYE',json.dumps(alert),flush=True)
 return dict(A27v3_report_only=sc,readable=sc['accepted_v3'],fulltext=text,exact_reencryption=True)
def main():
 clock('stage4_start');gate=read(R/'OWNER_GATE1184.json');look=read(R/'LOOKAHEAD_FREEZE1184.json')['L'];route='ONE_GATED_R_DECODE' if gate['status']=='PASS' and gate['rung']=='R' else 'CRIB_MENU_DRAFT_PLUS_LEGALITY' if gate['status']=='PASS' else 'UNGATED_LEGALITY_ONLY'
 for name in ('DECODER_FREEZE1184','GATE_FREEZE1184'):
  p=R/(name+'.json')
  if p.exists():
   frozen=read(p)
   for ent in frozen.get('code',[]):assert pin(ent['path'])==ent
   assert pin(frozen['binary']['path'])==frozen['binary']
 if not (R/'READABILITY1184.json').exists():
  op=G/'outputs/readability_prepare.json';m=child('scripts/bk1184_readability.py',['prepare',op],90,'readability_prepare');assert m['reason']=='EXIT';write(R/'READABILITY1184.json',read(op))
 if gate['status']=='PASS' and gate['rung']!='R':write(R/'CRIB_MENU_REQUEST_DRAFT1184.json',dict(host=gate['host'],rung=gate['rung'],draft='For a later owner-directed task, choose a concrete plaintext opening menu with the first12/24letters in each body. No guessed Eye crib or crib-assisted Eye recovery run in this task. The explicitly required hidden-h/hidden-naming legality comparison remains separate.',requested_format='A frozen list of complete nine-body crib packets; each entry gives an explicit lower-case A27 string of the qualified length for every body. Record provenance and exact normalization for each candidate; cap the finite menu and test it with fresh planted/parent-null controls before an Eye crib search.',current_action='Written draft only; no question, external message or request is sent.'))
 f=dict(route=route,hosts=['LP','TOPDECK'],L=look,gate=pin(R/'OWNER_GATE1184.json'),packet_sha256=SHA,code=[pin(p) for p in sorted((ROOT/'scripts').glob('bk1184_*'))],binary=pin(active_binary()),null_detector=pin(G/'independent.dylib'),readability=read(R/'READABILITY1184.json'),always_run='Both hosts, h and naming hidden, no crib or score; all13initialcalls60s, capped/nonexactfirstdeath rerun180s from scratch. Exact row-major prefix bisection. All initial calls precede all retries so no host/control is omitted merely for an earlier cap.',controls=dict(iid=list(range(1184600400,1184600404)),opening_conditioned=list(range(1184600500,1184600504)),parent=list(range(1184300000,1184300004))),gated_R='If qualified, one selected full900s decode plus exact firstdeath, reused as thathost Eye comparison.',label='SURVIVAL_EXCESS iff certified Eye firstdeath lowerbound>=all12control upperbounds+20. NO_EXCESS only if a certified bound rules this out; otherwise INDETERMINATE. Full-lengthSAT is reported as survival through1027 (death>=1028), not unboundedsurvival.',known='Allnine lengths, opening/copy/mask/no-double/83glyph facts are public prior. No ninth-message holdout or broad cipher exclusion.',stage_deadline=(START+dt.timedelta(seconds=11100)).isoformat());write(R/'FREEZE1184.json',f);checkpoint('FREEZE1184 before Eye bytes and fixed twelvecontrol comparisons')
 raw=(ROOT/'generated/m101_1175/inputs/eye_once.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;ip=G/'inputs/eye1184.json';write(ip,dict(ct=ct));controls=[]
 for kind,base in [('iid',1184600400),('opening_conditioned',1184600500),('parent',1184300000)]:
  for i in range(4):
   if kind=='parent':p=make_null(ct,base+i,f'eye_parent_{i}');cc=read(ROOT/p['path'])['ciphertext']
   else:cc=random_packet(base+i,kind=='opening_conditioned');p=G/f'inputs/eye_control_{kind}_{i}.json';write(p,dict(ct=cc));p=pin(p)
   controls.append(dict(kind=kind,case=i,seed=base+i,packet=p,ct=cc))
 write(R/'EYE_CONTROL_INPUT_SEAL1184.json',dict(eye=pin(ip),controls=[{k:v for k,v in p.items() if k!='ct'} for p in controls]));results={};deadline=START+dt.timedelta(seconds=11100)
 for name in ('LP','TOPDECK'):
  cap=900 if route=='ONE_GATED_R_DECODE' and gate['host']==name else 60
  r=call(dict(model=host(name),ct=ct,lookahead=look,first_death=True),cap,f'eye_{name}_initial');results[name]=dict(eye=r,controls=[],route=route,eye_fulltext=score_sat(r,name,'eye_'+name,ct));write(R/'EYE1184.json',results)
  for p in controls:
   rr=call(dict(model=host(name),ct=p['ct'],lookahead=look,first_death=True),60,f'eye_{name}_{p["kind"]}_{p["case"]}_initial');results[name]['controls'].append({k:v for k,v in p.items() if k!='ct'}|dict(result=rr));write(R/'EYE1184.json',results)
 for name in ('LP','TOPDECK'):
  tasks=[('eye',None,results[name]['eye'],ct)]+[(p['kind'],p['case'],results[name]['controls'][i]['result'],p['ct']) for i,p in enumerate(controls)]
  for kind,i,r,cc in tasks:
   if r['status']=='SAT' or r.get('first_death_cell') is not None:continue
   # Always-run retries use3x the60s legality cap; the distinct gated900s
   # decode, if capped, is retained and the180s legality retry is also exposed.
   if (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<200:
    r['retry']=dict(status='NOT_RUN_TIME_LIMIT',reason='Stage4deadline leaves no full180s retry plus closeout reserve.');continue
   rr=call(dict(model=host(name),ct=cc,lookahead=look,first_death=True),180,f'eye_{name}_{kind}_{i}_retry');rr['initial_attempt']=r
   if kind=='eye':results[name]['eye']=rr;results[name]['eye_fulltext']=score_sat(rr,name,'eye_retry_'+name,ct)
   else:
    k=next(k for k,p in enumerate(controls) if p['kind']==kind and p['case']==i);results[name]['controls'][k]['result']=rr
   write(R/'EYE1184.json',results)
  results[name].update(compare(results[name]['eye'],results[name]['controls']));write(R/'EYE1184.json',results)
 clock('stage4_complete',verdicts={name:dict(status=x['eye']['status'],label=x['label'],rank=x['rank']) for name,x in results.items()});checkpoint('stage4 bothhosts Eye legality and12fixedcontrols each')
if __name__=='__main__':main()
