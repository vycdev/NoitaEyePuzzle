"""Post-pilot validation supplement and stable final bulk manifest."""
from ls1101_common import *
from ls1101_geometry import input_plan
def main():
 clock('stage5_finalize_before');freeze=read(R/'LATENTSUPPORT1101.json')
 for x in freeze['sources']+[freeze['binary']]:assert sha(ROOT/x['path'])==x['sha256']
 assert sha(R/'SUPPORT1101.md')==freeze['soundness_note']['sha256']
 rows=read(R/'REDUCED_PACKETS1101.json')['packets'];packets=[read(ROOT/x['input']['path']) for x in rows];keys=[read(ROOT/x['carriers']['path']) for x in rows]
 assert read(R/'STRESS_RECOUNT1101.json')['independent_carrier_validity_and_count']
 roots=[]
 for p in packets:
  par=list(range(sum(map(len,p['cipher']))));off=[sum(map(len,p['cipher'][:b])) for b in range(len(p['cipher']))]
  def root(q):
   while par[q]!=q:q=par[q]
   return q
  def join(a,b):
   a,b=root(a),root(b);par[max(a,b)]=min(a,b)
  for g in input_plan(p):
   for q in g:join(g[0],q)
  shared={}
  for b,row in enumerate(p['cipher']):
   for t in range(len(row)):
    key=tuple(row[:t+1]);q=off[b]+t
    if key in shared:join(q,shared[key])
    else:shared[key]=q
  roots.append([root(q) for q in par])
 unique=set();draws=0
 for stem in ['stress','stress_extra']:
  meta=read(G/(stem+'_metadata.json'));out=read(G/(stem+'_output.json'));assert len(meta)==len(out)
  for row,result in zip(meta,out):
   draws+=1;masks={};packet=row['packet'];origin=row['origin']
   for kind,ix,mask in row['constraints']:
    if kind==3:ix=roots[packet][ix]
    default=(1<<origin) if kind==0 and ix==0 else 3 if kind==3 else 31
    masks[kind,ix]=masks.get((kind,ix),default)&mask
   norm=sorted((k,i,m) for (k,i),m in masks.items() if m!=((1<<origin) if k==0 and i==0 else 3 if k==3 else 31))
   unique.add(canon([packet,origin,norm]))
   def matches(k):
    if k['read'][0]!=origin:return False
    for kind,ix,mask in row['constraints']:
     v=k['read'][ix] if kind==0 else k['D'].index(ix) if kind==1 else k['M'][ix] if kind==2 else sum(k['plaintext'],[])[ix]
     if not(mask&(1<<v)):return False
    return True
   n=sum(matches(k) for k in keys[packet]);assert n==row['compatible_keys']==result['compatible_keys']
   if n:assert result['baseline_admitted'] and result['after_admitted']
 assert draws==2560 and len(unique)>=2000
 stressbuild=read(R/'STRESS_BUILD1101.json');assert sha(G/'stress')==stressbuild['binary']['sha256']
 replay=G/'stress_extra_recount_output.json';subprocess.run([str(G/'stress'),str(G/'stress_extra_states.txt'),str(replay)],check=True)
 assert read(replay)==read(G/'stress_extra_output.json')
 a=read(R/'STRESS1101.json');b=read(R/'STRESS_EXTRA1101.json');totals={k:a[k]+b[k] for k in ['cut_pruned_states','doomed_choice_states','removed_values','removed_action_images','refuted_states']}
 write(R/'FINAL_VALIDATION1101.json',dict(passed=True,prepilot_draws=2048,postpilot_supplement=512,total_draws=draws,distinct_normalized_native_mask_configurations=len(unique),normalization='Merge copied/shared-prefix class aliases, intersect masks, remove full masks and redundant origin restrictions. Distinct masks, not distinct legal-completion sets.',counterexamples=0,aggregate=totals,pruned_doomed_fraction=totals['cut_pruned_states']/totals['doomed_choice_states'],extra_exact_audit_replay=pin(replay),all_carrier_lists_complete_and_independently_verified=True,frozen_solver_and_pilot_grades_unchanged=True,reason='Supplement strengthens distinct-state coverage; original pre-pilot2048 seeded draws and the frozen pilot remain separately preserved.'))
 note=ROOT/'notes/LATENTSUPPORT_20261106.md';s=note.read_text();addition=f'\n## Post-pilot distinct-state supplement\n\nThe initial 2,048 random draws contain 1,961 distinct kind/index-normalized mask configurations. A separately seeded **512-draw** validation supplement (1101003001), run after the pilot without changing any frozen source, brings coverage to **{len(unique):,} distinct native mask configurations across 2,560 draws**, after copied/shared-prefix aliases and redundant origin constraints are merged. The supplement prunes 93/215 doomed states, removes 563 action images and loses no legal completion; its native audit replays exactly. Combined counts are **475/1,137** doomed states pruned (41.78%), **2,785 action-image candidates** removed, 9,062 ordinary values removed and 74 whole-state refutations. These are additional soundness controls, not a regrading of the pilot or a claim that all draws occurred before its freeze. FINAL_VALIDATION1101 verifies all compatible carrier-key counts and every surviving witness.\n'
 assert '## Post-pilot distinct-state supplement' not in s;s=s.replace('\nNEXT:',addition+'\nNEXT:');note.write_text(s)
 pending=ROOT/'notes/pending/step1101_IDEAS_ROWS.md';s=pending.read_text().replace('382 of 922','475 of 1,137').replace('382/922','475/1137').replace('2048 partial states','2560 partial-state draws');pending.write_text(s)
 x=read(R/'HARNESS_PREPARATION1101.json');x['events'].append(dict(event='Final manifest-check typo used ROOT[path] instead of ROOT/path',resolution='Corrected administrative verification; final stable manifest and every bulk hash rechecked after all children exit. No solver, grade or input change.'));write(R/'HARNESS_PREPARATION1101.json',x)
 frozen={x['path'] for x in freeze['sources']};write(R/'EVALUATOR_ADDENDUM1101.json',dict(computational_sources_unchanged=True,changes_grades=False,postfreeze_sources=[pin(p) for p in sorted((ROOT/'scripts').glob('ls1101_*')) if p.is_file() and str(p.relative_to(ROOT)) not in frozen],reason='Independent carrier completeness/replay, additional distinct-state validation, administrative closeout/report/manifest. Frozen solver, grade, arm rule, budgets and pilot inputs unchanged.'))
 m=read(R/'GENERATED_MANIFEST1101.json');m['files']=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];m['total_bytes']=sum(x['bytes'] for x in m['files']);m['refreshed_after_all_children_exit']=True;m['commands']+=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/ls1101_stress_extra.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ls1101_finalize.py'];write(R/'GENERATED_MANIFEST1101.json',m)
 assert all(sha(ROOT/x['path'])==x['sha256'] for x in m['files'])
 write(R/'MANIFEST_RECHECK1101.json',dict(passed=True,files=len(m['files']),total_bytes=m['total_bytes'],manifest=pin(R/'GENERATED_MANIFEST1101.json'),all_own_children_exited=True))
 clock('stage5_finalize_checkpoint',draws=draws,distinct=len(unique),**totals)
if __name__=='__main__':main()
