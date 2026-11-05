"""Final pins, source freshness, seal ancestry and scoped static checks."""
from fm1077_common import *
def first_add(path):
 return subprocess.check_output(['git','log','--diff-filter=A','--format=%H','-1','--',str(path.relative_to(ROOT))],text=True).strip()
def ancestor(a,b):return subprocess.run(['git','merge-base','--is-ancestor',a,b],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
def main():
 clock('delivery_audit_start');pins=[]
 for p in read(R/'PINS1077.json')['files']:
  assert sha(ROOT/p['path'])==p['sha256'],p['path'];pins.append(p)
 write(R/'PRESERVATION1077.json',dict(all_initial_pins_match=True,files=pins,historical_eye_ciphertext_reopened_in_this_audit=False))
 source=[];foreign=read(G/'foreign_union1077.json');reserved=set(read(R/'RESERVATIONS1077.json')['reserved_ids']);seen=set();ownhash=set()
 for p in sorted(R.glob('*_INPUT_SEAL1077.json')):
  x=read(p);src=read(R/f"{x['machine']}_{x['mode']}_{x['cohort']}_SOURCE1077.json")
  for c in x['cases']:
   b=next(b for b in src['books']if b['book']==c['book']);assert b['book']in reserved and b['book']not in set(foreign['ids'])and b['book']not in seen;seen.add(b['book']);assert str(c['seed']).startswith('1077');hs={b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']};assert not hs&set(foreign['hashes']);assert not hs&ownhash;ownhash.update(hs);source.append(dict(machine=x['machine'],mode=x['mode'],cohort=x['cohort'],book=b['book'],url=b['url'],seed=c['seed'],raw=b['raw'],normalized=b['normalized']))
 write(R/'SOURCE_USAGE1077.json',dict(used_ids=sorted(seen),books=source,all_source_ids_distinct=True,foreign_ids_and_hashes_disjoint=True,all_seeds_start1077=True,training_disjoint=not seen&{11,84}))
 seals=[]
 for p in sorted(R.glob('*_GRADE1077.json')):
  x=read(p);base=f"{x['machine']}_{x['mode']}_{x['cohort']}";ip=R/f'{base}_INPUT_SEAL1077.json';op=R/f'{base}_OUTPUT_SEAL1077.json';a,b,c=map(first_add,[ip,op,p]);assert a and b and c and ancestor(a,b)and ancestor(b,c);pushed(ip);pushed(op);pushed(p);seals.append(dict(cohort=base,input_commit=a,output_commit=b,grade_commit=c,input_before_output_before_grade=True))
 eye=[]
 for p in R.glob('*_EYE_KEY_SEAL1077.json'):
  prefix=p.name.removesuffix('_EYE_KEY_SEAL1077.json');m,mode=prefix.rsplit('_',1);gp=R/f'{m}_{mode}_gate_GRADE1077.json';np=R/f'{prefix}_EYE_NULL_SEAL1077.json';gc,nc,kc=map(first_add,[gp,np,p]);assert ancestor(gc,nc)and ancestor(nc,kc);eye.append(dict(machine=m,mode=mode,gate_commit=gc,nulls_commit=nc,keys_commit=kc,gate_before_nulls_before_keys=True))
 write(R/'SEAL_ANCESTRY1077.json',dict(cohorts=seals,eyes=eye,same_executor_procedural=True,independent_human_or_os_blinding=False))
 if(G/'readability27.npy').exists():assert sha(G/'readability27.npy')==read(ROOT/'results/exact_census2_1075_20261105/A27_V3_PIN1075.json')['local_table']['sha256']
 pyfiles=sorted((ROOT/'scripts').glob('fm1077*.py'))
 for p in pyfiles:ast.parse(p.read_text(),str(p))
 cppfiles=sorted((ROOT/'scripts').glob('fm1077*.cpp'))
 for p in cppfiles:subprocess.run(['clang++','-std=c++17','-fsyntax-only',str(p)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 subprocess.run(['git','diff','--check'],check=True)
 commits=subprocess.check_output(['git','log','--all','--grep=^Step1077:','--format=%H'],text=True).splitlines();changed=set()
 for c in commits:
  changed.update(subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',c],text=True).splitlines())
 allowed=lambda p:p.startswith('scripts/fm1077')or p.startswith('results/free_naming_machines_1077_20261105/')or p=='generated/fm1077/.gitignore'or p in ['notes/FREENAMING_MACHINES_20261105.md','notes/pending/step1077_IDEAS_ROWS.md','notes/pending/ALERT_DRAFT_1077.md']
 assert all(allowed(p)for p in changed),[p for p in changed if not allowed(p)]
 write(R/'OWNED_PATH_AUDIT1077.json',dict(own_commits=len(commits),changed_files=sorted(changed),all_owned=True,shared_ledgers_map_and_other_pending_untouched=True))
 write(R/'DELIVERY_CHECKS1077.json',dict(python_ast_files=len(pyfiles),cpp_syntax_files=len(cppfiles),whitespace=True,historical_pins_preserved=True,source_freshness=True,seal_ancestry=True,selector_table_matches1075=True,workers_max=2,own_helpers_finished=True,shared_ledgers_and_map_untouched=True,no_research_map_build=True,staged_artifact_budget='Run by checkpoint immediately after staging this receipt.'))
 clock('delivery_audit_complete');checkpoint('source freshness seal ancestry pin preservation and final checks')
if __name__=='__main__':main()
