import pathlib,itertools,sys,math,json
from physical import toy
from pipeline import export,lines,dump

def jobs(pilot=False):
 for N,A in [(6,2)] if pilot else [(6,2),(7,3),(8,4),(9,4)]:
  k=toy(N,A);s=[(t*t+t//3+t)%A for t in range(32)]
  for mode in ['LF4','K0']:
   for guard in [False,True]:
    for p in itertools.product(range(A),repeat=2):
     for q in itertools.product(range(A),repeat=2):
      j={'id':f'template:{N}:{mode}:{int(guard)}:{p}:{q}','key':k,'mode':mode,'guard':guard,'left':list(p),'right':list(q),'suffix':s,'N':N,'A':A,'control':'ordinary','language':'toy','pair':-1};yield j
      z={**j,'id':j['id']+':relative_relabel','control':'relative_face_check','right_relabel_existing':[(c+1)%N for c in range(N)]};yield z

def run(dest,pilot=False):
 out=export(dest,jobs(pilot));rs={};groups={};checks=0;local_cells=0
 for x in lines(dest/'traces.jsonl'):
  r=x['record'];j=r['job'];rid=j['id']
  if j['control']=='ordinary':rs[rid]=r
  else:
   old=rs.pop(rid.replace(':relative_relabel',''));checks+=1
   sigma=j['right_relabel_existing']
   for u,v in zip(old['suffix_trace_right'],r['suffix_trace_right']):
    assert [sigma[c] for c in u['bank']]==v['bank']
    assert [sigma[c] for c in u['before']['D']]==v['before']['D']
    assert (sigma[u['before']['last']] if u['before']['last']>=0 else -1)==v['before']['last']
    local_cells+=len(u['bank'])
   for b in ['0','3']:
    for f in ['raw_bank_failure','effective_bank_failure','all_letter_conflict','previous_raw_compatible','histories_equal','guard_activations','selected_changes','doubles']:assert old['measure'][b][f]==r['measure'][b][f]
   for b in ['0','3']:
    v=old['measure'][b]['visited'];w=r['measure'][b]['visited']
    for f in ['first_conflict','survival','censored','positions']:assert v[f]==w[f]
    assert [[x,j['right_relabel_existing'][y]] for x,y in v['arrows']]==w['arrows']
   continue
  for b in ['0','3']:
   m=r['measure'][b];key=(j['N'],j['A'],j['mode'],int(j['guard']),int(b));g=groups.setdefault(key,{'unique_paths':0,'visited_conflicts':0,'raw_bank_failures':0,'effective_bank_failures':0,'all_letter_conflicts':0,'guard_activations':0,'selected_changes':0});g['unique_paths']+=1;g['visited_conflicts']+=not m['visited']['censored'];g['raw_bank_failures']+=m['raw_bank_failure'] is not None;g['effective_bank_failures']+=m['effective_bank_failure'] is not None;g['all_letter_conflicts']+=m['all_letter_conflict'] is not None;g['guard_activations']+=sum(m['guard_activations']);g['selected_changes']+=sum(m['selected_changes'])
 assert not rs
 table=[]
 for (N,A,mode,guard,burn),g in sorted(groups.items()):table.append({'N':N,'A':A,'mode':mode,'guard':guard,'burn':burn,**g,'relative_face_weight':math.factorial(N),'weighted_paths':g['unique_paths']*math.factorial(N),'weighted_visited_conflicts':g['visited_conflicts']*math.factorial(N)})
 dump(dest/'TEMPLATES.json',{'tables':table,'physical_nonidentity_relative_relabel_checks':checks,'all_letter_local_symmetry_cells':local_cells,'local_symmetry_mismatches':0,'orbit_invariance':'Independent complete-state face relabelling preserves both equality kernels and all recorded site events; N! weight, not independent simulation count.'});return table
if __name__=='__main__':run(pathlib.Path(sys.argv[1]),len(sys.argv)>2 and sys.argv[2]=='pilot')
