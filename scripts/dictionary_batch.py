"""Sequential bounded jobs; each family checks its own calibration before input."""
import sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
main=['fixed_insertion','chaocipher83','solitaire83','gromark','lc4','mirdek','class_xgak','inverse_pull','faro_out_hold','faro_in_hold','gilbreath_hold','keyword_xgak']
extra=['shared_swap30','shared_swap82','pure_prefix_flip','rc4_hold','rank_mask_insertion','hutton1','hutton2','signed_cyclic','isotope','columnar_steps','reserved_chaocipher','compact_ring','plaintext_autokey','multiplicative_autokey','swap_or_not','sparse_faro']
mode=sys.argv[1]
for family in main if mode=='main' else extra:
 if (ROOT/'results/dictionary_key_sweep_20261023'/('RESULT_'+family+'.json')).exists():continue
 print('FAMILY '+family,flush=True)
 script='dictionary_run_menu.py' if mode=='main' else 'dictionary_extra_families.py'
 args=['--family',family] if mode=='main' else ['run','--family',family]
 subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts'/script),*args],cwd=ROOT,check=True)
