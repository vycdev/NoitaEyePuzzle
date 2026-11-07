"""Synthetic-only phase pilot and prospectively sealed ROTALG ladder inputs."""
from ra1156_solver import *
from ra1156_admin import before,bounded
from ra1156_sources import packet,provenance,TREE
from ra1156_phase import phase,copies

def make(case):
 case=int(case);book=read(R/'SOURCES1156.json')['books'][2+case];seed=1156100000+case;src=packet('A27',book['book'],seed);pt=src['plaintext'];key=draw_key(CL,seed);ct=independent(CL,key,pt);assert ct==literal(CL,key,pt)
 write(G/f'inputs/plant_{case}.json',dict(ciphertext=ct,seed=seed));write(G/f'answers/plant_{case}.json',dict(plaintext=pt,key=key,source=src));assert provenance(src)==1027
 from ra1156_nulls import make as nullmake
 nc,cert=nullmake(ct,1156150000+case);assert nc is not None,cert;write(G/f'inputs/null_{case}.json',dict(ciphertext=nc,seed=1156150000+case))
 write(G/f'inputs/seal_{case}.json',dict(plant=pin(G/f'inputs/plant_{case}.json'),answer=pin(G/f'answers/plant_{case}.json'),null=pin(G/f'inputs/null_{case}.json'),null_certificate=cert,source_book=book['book'],plaintext_opening_tree=all(lcp(pt[i],pt[j])==f for i,j,f in TREE)))

def evaluate():
 rows=[];copyrows=[]
 for case in range(2):
  ans=read(G/f'answers/plant_{case}.json');true=sum(ans['key']['initials'],[])
  for kind in ['plant','null']:
   ct=read(G/f'inputs/{kind}_{case}.json')['ciphertext'];r=phase(ct);write(G/f'outputs/phase_{kind}_{case}.json',r)
   row=dict(kind=kind,case=case,max_z=r['max_z'],above_threshold=r['above_threshold'],connected=r['connected'],consistent=r['consistent'],dials=r['dials'],true_dials=true if kind=='plant' else None,true_dials_recovered=kind=='plant' and r['dial_inference_accepted'] and r['dials']==true,pair_best_correct=sum(p['best_delta']==(true[p['j']]-true[p['i']])%83 for p in r['pairs']) if kind=='plant' else None,below_threshold=r['max_z']<6,output=pin(G/f'outputs/phase_{kind}_{case}.json'));rows.append(row)
  cr=copies(read(G/f'inputs/plant_{case}.json')['ciphertext'],ans['source'],true);copyrows.append(dict(case=case,rows=cr,total_repeated_pairs=sum(r['repeated_pairs_first'] for r in cr),transported_pairs=sum(r['transported_pairs'] for r in cr),isomorph_windows=sum(r['isomorph'] for r in cr),different_phase_windows=sum(r['phase_difference']!=0 for r in cr)))
 powered=all(r['true_dials_recovered'] if r['kind']=='plant' else r['below_threshold'] for r in rows)
 write(R/'PHASE_PILOT1156.json',dict(status='PHASE_POWERED' if powered else 'PHASE_WEAK',used_for_dials=powered,rows=rows,threshold=6.0,copy_diagnostics=copyrows,qualification='Pilot answers are used only for grading phase estimates after phase outputs are written. Unknown-key ladder workers never read planted key/dials. Nulls preserve parent first49 and detected spans; they are matched controls, not iid.'))

def run():
 before('stage1_pilot_freeze')
 write(R/'PHASE_FREEZE1156.json',dict(status='FROZEN_BEFORE_PILOT',implementation=pin(ROOT/'scripts/ra1156_phase.py'),statistic='For each body pair and each delta=dj-di, compare all cells t-u==delta mod83. Pick maximum glyph-coincidence rate, tie smallest delta. Contrast selected rate with pooled other82rates using fixed iid83Bernoulli variance. Threshold z>=6, strict unique maximum. Infer dials on graph of above-threshold pairs, require connected and all edges consistent.',power_rule='Both plant dials exactly recovered and both matched null packet maxima below6. Otherwise PHASE_WEAK and never use estimated dials in exact solving.',threshold=6.0,threshold_is_not_a_calibrated_pvalue=True,plant_seeds=[1156100000,1156100001],null_seeds=[1156150000,1156150001]))
 checkpoint('stage1 freeze phase coincidence pilot before fresh plants')
 for script,args,cap in [('ra1156_nulls.py',[],60),('ra1156_language.py',[],60),('ra1156_readability.py',[],60),('ra1156_count.py',[],60)]:
  c=bounded(script,args,seconds=cap);assert c['status']=='DONE',c
 for case in range(2):
  c=bounded('ra1156_pilot.py',['make',str(case)]);assert c['status']=='DONE',c
 write(R/'PILOT_INPUT_SEAL1156.json',dict(status='SEALED',rows=[read(G/f'inputs/seal_{i}.json') for i in range(2)]))
 c=bounded('ra1156_pilot.py',['evaluate']);assert c['status']=='DONE',c
 before('stage1_complete');checkpoint('stage1 algebra exhaustive controls counts and frozen phase pilot')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
