from common872 import *
from reduce872 import *

def readrows(stage,kind):return [json.loads(x)for x in(G/(stage+'_'+kind)/'rows.jsonl').open()]
def build(stage='main',control_override=None):
 C=readrows(stage,'C');S=readrows(stage,'S');selection=read(D/'SELECTION.json');power=read(D/'POWER.json');j,k=selection['C2'],selection['S2'];pilot=readrows('pilot','C');ct=tables(C);st=tables(S)
 if stage=='main':
  wantC={'SB3L_I_ARC':1024,'SB3L_K0P':1024,f'C{j}_I_ARC':1024,f'C{j}_K0P':1024,f'C{j}_I_ARC_NULL':512};wantS={f'S{k}':1024,f'S{k}_REF':1024,f'S{k}_NULL':512}
 else:wantC={'SB3L_I_ARC':128,'SB3L_K0P':128,**{f'C{x}_'+m:128 for x in range(6)for m in ['I_ARC','K0P','I_ARC_NULL']}};wantS={f'S{x}'+s:128 for x in range(6)for s in ['','_REF','_NULL']}
 actualC=dict(collections.Counter(r['arm']for r in C));actualS=dict(collections.Counter(r['arm']for r in S));complete=actualC==wantC and actualS==wantS
 controls=read(D/'CONTROLS.json')['status']=='PASS'and read(D/'CONTROLS.json')['protocol_sha256']==sha(D/'PROTOCOL.json')
 if control_override is not None:controls=control_override
 source=source_label(C,j,selection['eligible'],read(D/'STAGE1.json'),pilot=pilot,controls=controls,complete=complete,powered=power['pass_power']);walk=walk_label(S,k)if complete else'INCOMPLETE'
 out=dict(stage=stage,source_label=source,walk_label=walk,selected_C2=j,selected_S2=k,eligible_strengths=selection['eligible'],expected_C=wantC,actual_C=actualC,expected_S=wantS,actual_S=actualS,complete=complete,controls=controls,powered=power['pass_power'],comparisons={},groups_C=ct['groups'],groups_S=st['groups'])
 for rs,a,b in [(C,f'C{j}_I_ARC','SB3L_I_ARC'),(C,f'C{j}_K0P','SB3L_K0P'),(C,f'C{j}_I_ARC',f'C{j}_I_ARC_NULL'),(S,f'S{k}',f'S{k}_REF'),(S,f'S{k}',f'S{k}_NULL')]:
  for lang in ['all','en','fi']:
   aa=[dict(r,g2=r['gap_counts'][0],g4=r['gap_counts'][2])for r in rs if r['arm']==a and(lang=='all'or r.get('language')==lang)];bb=[dict(r,g2=r['gap_counts'][0],g4=r['gap_counts'][2])for r in rs if r['arm']==b and(lang=='all'or r.get('language')==lang)]
   if aa and bb:out['comparisons'][a+':'+b+'/'+lang]={f:paired(aa,bb,f)for f in EVENTS+['W']}|dict(gap2_lower=paired(aa,bb,'g2',-1),gap4_higher=paired(aa,bb,'g4'))
 base=[r for r in C if r['arm']=='SB3L_I_ARC'];out['report_only_W19']={}
 for lang in ['all','en','fi']:
  rr=[r for r in base if lang=='all'or r['language']==lang];less=sum(r['W']<19 for r in rr);equal=sum(r['W']==19 for r in rr);out['report_only_W19'][lang]=dict(n=len(rr),less=less,equal=equal,mid_percentile=100*(less+.5*equal)/len(rr),post_hoc=True)
 out['closure_audit']={a:dict(n=len(rr),sum=sum(r['closures']for r in rr),minimum=min(r['closures']for r in rr),maximum=max(r['closures']for r in rr),inexact=sum(not r['closures_exact']for r in rr))for a in sorted({r['arm']for r in C+S})for rr in [[r for r in C+S if r['arm']==a]]}
 out['walk_graph_audit']={a:dict(n=len(rr),attempts=sum(r.get('graph_attempts',1)for r in rr),rejected_codes=dict(collections.Counter(c for r in rr for c in r.get('graph_reject_codes',[]))),mean_squares=float(np.mean([r['squares']for r in rr])),mean_restart_fraction=float(np.mean([r['restart_fraction']for r in rr])))for a in [f'S{k}',f'S{k}_REF']for rr in [[r for r in S if r['arm']==a]]}
 out['scoreboard']='Planner review only. No executor scoreboard change. SOURCE_CANNOT is scoped to the tested FIFO3 source/menu/book prior; inherited iid theorem FIFO>=3, depths0..2 open.'
 return out

def save(stage):
 clock(stage+'_verdict_before');z=build(stage);target='FINAL_VERDICT.json'if stage=='main'else'PILOT_VERDICT.json';write(D/target,z)
 lines=report(dict(groups=z['groups_C']),dict(source=z['source_label']))+'\n'+report(dict(groups=z['groups_S']),dict(walk=z['walk_label']))
 (D/('FINAL_TABLES.md'if stage=='main'else'PILOT_TABLES.md')).write_text(lines)
 # The same merged reducer, first-match source finalizer and report renderer
 # consume the failed-control state before the main run.
 if stage=='pilot':
  failed=build(stage,False);assert failed['source_label']=='FAILED_CONTROL';assert'FAILED_CONTROL'in report(dict(groups=failed['groups_C']),dict(source=failed['source_label']));write(D/'FINAL_PATH_CONTROL.json',dict(status='PASS',clean_source=z['source_label'],fault_source=failed['source_label'],rows=sum(z['actual_C'].values())+sum(z['actual_S'].values()),report_rendered=True))
 checkpoint(stage+'_verdict_complete',source=z['source_label'],walk=z['walk_label'],complete=z['complete']);return z

if __name__=='__main__':save(sys.argv[1]if len(sys.argv)>1 else'main')
