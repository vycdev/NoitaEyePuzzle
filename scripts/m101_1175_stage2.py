from m101_1175_pipeline import *
from m101_1175_stage1 import control

def main():
 clock('stage2_start');p=G/'outputs/global_controls.json';m=control('scripts/m101_1175_controls.py',['global',p],'global_controls');assert m['reason']=='EXIT';assert read(p)['status']=='PASS';write(R/'GLOBAL_CONTROLS1175.json',read(p))
 admitted=read(R/'KILL_TABLE1175.json')['admitted'];proposals=read(R/'PROPOSALS1175.json')['proposals'];ranked=sorted(admitted,key=lambda n:(next(p['bits_to_deduce'] for p in proposals if p['id']==n)*{'BEATTY17':1,'COSTAS19':1.05,'STERN17':1.1,'PROUHET13':1.2}[n],list(DESIGNS).index(n)))[:4];rows=[]
 write(R/'PROBE_PROTOCOL1175.json',dict(ranked=ranked,ranking='Paid bits times preregistered plausibility costs1,1.05,1.1,1.2; all four-bitmechanics plus83!naming. At most4admitted designs.',caps=dict(control=120,control_rerun=600,probe=300),NH24='First24plaintextcharacters of each of9bodies,216cells. Naming completely hidden; no copy equality or corpus constraints in decoder.',decoder='Complete finite mechanical enumeration plus exact Hall matching. No score-guided search, so the60secondscore pilot and uniform-LM test are inapplicable. Graded finite domain/matching diagnostics are available but never select results.',admission='Only NH24owner-success can enter the ladder; exact re-encryption alone is not recovery power.'))
 for i,name in enumerate(ranked):
  op=G/f'outputs/controls_{name}.json';m=control('scripts/m101_1175_controls.py',[name,op],'controls_'+name);assert m['reason']=='EXIT' and read(op)['status']=='PASS';write(R/f'CONTROLS_{name}_1175.json',read(op))
  seed=1175200000+i;book=read(R/'SOURCES1175.json')['books'][i]['book'];sp=G/f'inputs/build_probe_{name}.json';po=G/f'outputs/build_probe_{name}.json';write(sp,dict(name=name,seed=seed,book=book,tag='probe_'+name))
  m=control('scripts/m101_1175_pipeline.py',['plant',sp,po],'source_probe_'+name);packet=read(po) if po.exists() and m['reason']=='EXIT' else dict(status='SOURCE_CAP',monitor=m)
  if packet['status']!='PASS':rows.append(dict(id=name,status='DECODE_WALLED',source=packet,reason='SOURCE_CAP',K='UNRUN_SOURCE',N='UNRUN_SOURCE',NH24='UNRUN_SOURCE'));continue
  a=read(ROOT/packet['answer']['path']);out=dict(id=name,source=packet)
  for rung in ('K','N','NH24'):
   spec=dict(name=name,ct=a['ciphertext'])
   if rung in ('K','N'):spec['sigma']=a['sigma']
   if rung=='K':spec['supplied']=a['key']
   if rung=='NH24':spec['crib']=crib_for('NH24',a)
   r=call(spec,300,'probe_'+name+'_'+rung);o=read(ROOT/r['output']['path']) if r['output'] and r['status']=='SAT' else dict(status=r['status']);r['grade']=grade(o,a);out[rung]=r
  out['status']='NH24_POWERED' if out['NH24']['grade']['success'] else 'DECODE_WALLED';rows.append(out)
  write(R/'DECODE_PROBES1175.json',dict(rows=rows,selected=ranked,survivors=[r['id'] for r in rows if r['status']=='NH24_POWERED'],beam=dict(status='NOT_NEEDED_EXACT_PROPAGATOR',positive_mass_evaluations=None,uniform_LM_margin=None)))
 write(R/'DECODE_PROBES1175.json',dict(rows=rows,selected=ranked,survivors=[r['id'] for r in rows if r['status']=='NH24_POWERED'],beam=dict(status='NOT_NEEDED_EXACT_PROPAGATOR',positive_mass_evaluations=None,uniform_LM_margin=None)))
 with (ROOT/'notes/MARATHON101_20261107.md').open('a') as f:f.write('\nStage2: complete reduced key-set controls, two exact faults, a naming-injectivity mutant and full1027letterphysicalcontrols precede every exposed K/N/NH24probe. NH24gives216openingletters. Beam/LMcomparison is not used by this exact decoder; no language score selects keys. Full probe counts and horizons are in DECODE_PROBES1175.\n')
 clock('stage2_complete');checkpoint('stage2 exact naming-hidden controls and full-size probes')
if __name__=='__main__':main()
