import json,pathlib,sys
R=pathlib.Path('results/two_factor_action_menus_20261029');old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/supplied_sr_action_ambiguity_20261029/SUMMARY.json')
if not old.exists():out={'status':'blocked','reason':'historical summary absent'}
else:
 oldrows=json.loads(old.read_text());dif=[]
 for i in range(8):
  for j in range(4):
   new=json.loads((R/f'menu_{i}_{j}.json').read_text())['slice1'];o=oldrows[i*4+j];counts=o['counts'];expected={'legal':o['legal'],'train':counts['train'],'all_R':counts['all'],'full_C':counts['C']}
   if new!=expected:dif.append({'menu':[i,j],'new':new,'old':expected})
 out={'status':'match' if not dif else 'mismatch','menus':32,'discrepancies':dif}
(R/'COMPARISON.json').write_text(json.dumps(out,indent=2)+'\n')
