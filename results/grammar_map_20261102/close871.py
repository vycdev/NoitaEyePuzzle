from common871 import *
import platform,subprocess
def run():
 clock('close_before');valid=read(D/'VALIDATION.json');assert valid['status']=='PASS'
 if(D/'MAIN_RULE_FREEZE.json').exists():
  for f,h in read(D/'MAIN_RULE_FREEZE.json')['code'].items():assert sha(D/f)==h,('main scientific code changed',f)
 allowed=['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json']
 assert sha(BOOKPATH)==read(D/'DEPENDENCY_PINS.json')['public_books']['sha256'],'pinned public book bundle changed'
 write(D/'INPUTS.json',dict(Eye_receipts=[dict(path=p,sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in allowed],public_books=dict(path=str(BOOKPATH),sha256=sha(BOOKPATH)),raw_Eye_read=0,raw_Eye_hash=0,private_fixture_access=0,fitted_Eye_run=0,other_clones='Only exact named public books and pinned constructor dependencies in lane1, read-only',owned_paths=['results/grammar_map_20261102/','notes/GRAMMAR_MAP_20261102.md','notes/pending/step871_IDEAS_ROWS.md']))
 write(D/'REPAIRS.json',dict(repairs=[dict(kind='startup-no-value',detail='boot754 does not add the new task directory. First import failed before numerical values. Added task-local absolute-Python -I-S-B entry.'),dict(kind='bookkeeping-no-value',detail='Whitespace typo in stage limit corrected before first rehearsal.'),dict(kind='metadata-no-value',detail='Sorted grammar serialization and complete body-root ASTs added. Separate regenerated source replay proves no source letter or draw changed.'),dict(kind='wrong-value-fresh-draws',detail='Structural null originally shuffled private filler letters. All49152 null draws replaced using independent whole-phrase-v2 seed. All initial null rows retained as invalid generated epoch1. Source values/selection unchanged; controls rerun before pilot/main.'),dict(kind='pre-pilot-adapter-value',detail='extras corrected from pair/offset surplus to pinned non-base passage count. Only control ciphertext existed; fresh control sources rerun before any study ciphertext.')],scientific_main_values_reused_after_wrong_value=False,no_dropped_bad_source_unaccounted=True))
 import numpy,scipy
 write(D/'ENVIRONMENT.json',dict(python=platform.python_version(),python_executable=sys.executable,numpy=numpy.__version__,scipy=scipy.__version__,node=subprocess.check_output(['node','--version'],text=True).strip(),platform=platform.platform(),single_thread_variables={k:os.environ[k]for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE')}))
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(D/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(p['bytes']for p in manifest)))
 write(D/'FINAL_CODE_PINS.json',{p.name:sha(p)for p in sorted(D.iterdir())if p.suffix in ('.py','.cjs','.cpp')})
 checkpoint('science_closed',label=read(D/'FINAL_LABEL.json')['label'],bulk_files=len(manifest),bulk_bytes=sum(p['bytes']for p in manifest),owned_helpers='all Bridge.close calls waited successfully; no surviving owned helper')
if __name__=='__main__':run()
