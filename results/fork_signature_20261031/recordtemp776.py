print('776_TEMP_RECEIPT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
save('COMPILER_TEMP_DEVIATION.json',dict(status='DISCLOSED',observed_shell_TMPDIR='/var/folders/hm/mnf_m3g51_d_r70bwck_8pl40000gn/T/',scope='The task C++ compiler commands did not override shell TMPDIR. Clang may have used its inherited system directory for transient object intermediates; no unrelated temporary files were searched, read or removed.',retained_artifacts='Every retained task source/receipt/bulk output is under this repository. Python/Node stages set task-local TMPDIR and caches through common776.',correction='Any further compiler invocation uses env TMPDIR=$PWD/results/fork_signature_20261031/generated/tmp CLANG_MODULE_CACHE_PATH=$PWD/results/fork_signature_20261031/generated/cache. No persistent system setting is changed.',scientific_values_changed=False))
repair('bookkeeping','Compiler temporary-path hygiene deviation disclosed; shell inherited systemTMPDIR for transient compiler intermediates. Retained task outputs are repository-local, and Python/Node storage is task-local. No outside temporary audit/removal and no scientific value change.',receipt='COMPILER_TEMP_DEVIATION.json')
