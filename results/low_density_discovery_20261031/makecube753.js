const fs=require('fs'),R=__dirname;
let s=fs.readFileSync(R+'/child753.py','utf8');
function rep(a,b){if(!s.includes(a))throw Error(a);s=s.replace(a,b)}
rep("from source_probability import probability","from source_probability import probability");
rep("try:\n  while time.monotonic()-BOOT_W<cap:",`from cubes753 import plan
 cubes,total_cubes=plan(norm,mode=='sample');cube_index=0;cube_started=time.monotonic();cube_conflicts=C.solver.accum_stats()['conflicts'];cube_rows=[]
 def end_cube(exhausted):
  nonlocal cube_index,cube_started,cube_conflicts
  stats=C.solver.accum_stats();cube_rows.append(dict(rank=cubes[cube_index]['rank'],complete=exhausted,seconds=time.monotonic()-cube_started,conflicts=stats['conflicts']-cube_conflicts,classes=len(classes)))
  cube_index+=1;cube_started=time.monotonic();cube_conflicts=stats['conflicts']
  save(f'generated/solver/{stem}.cubes.json',dict(rows=cube_rows,total_cubes=total_cubes,sampled=mode=='sample'))
 try:
  while time.monotonic()-BOOT_W<cap:
   root_ok,_=C.solver.propagate(assumptions=[])
   if not root_ok:complete=True;stop_reason='GLOBAL_ROOT_UNSAT';break
   if cube_index>=cubes.count:
    complete=mode!='sample' and all(r['complete'] for r in cube_rows);stop_reason='CUBES_ENDED';break
   if time.monotonic()-cube_started>=30:end_cube(False);continue
   assumptions=[]
   for name,value in cubes[cube_index]['assign']:
    ix=next(i for i,v in enumerate(M.proto.variables) if v.name==name);assumptions.append(C.lit(ix,value))`);
rep("if status is False:complete=True;stop_reason='UNSAT';break","if status is False:end_cube(True);continue");
rep("out=snapshot();out.update(stop_reason=stop_reason", "out=snapshot();out['cubes']=cube_rows;out['total_cubes']=total_cubes;out.update(stop_reason=stop_reason");
fs.writeFileSync(R+'/cubechild753.py',s);
