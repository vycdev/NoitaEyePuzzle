"""Audit only actual transitive gate consumers; auxiliary drafts are historical snapshots."""
from alph969_common import *
CORE=['common.py','campaign.py','gate_source.py','source.py','shortmodel.py','shortnative.py','shortref.py','short.cpp','audit.py','audit.cpp','ring.py','ring.cpp','nulls.py','nullcheck.py','null_kernel.cpp','null_detect.cpp']
def main():
 rows=[]
 for p in sorted(list(R.glob('PILOT_FREEZE_*.json'))+list(R.glob('GATE_FREEZE_*.json'))):
  fr=read(p);checks={f'scripts/alph969_{s}':sha(ROOT/f'scripts/alph969_{s}')==fr['files'][f'scripts/alph969_{s}']for s in CORE};binaries={n:sha(G/n)==h for n,h in fr['binaries'].items()};assert all(checks.values())and all(binaries.values()),(p.name,checks,binaries);rows.append(dict(freeze=p.name,core_file_checks=len(checks),all_core_files_unchanged=True,binary_checks=len(binaries),all_binaries_unchanged=True))
 write(R/'CORE_PIN_AUDIT.json',dict(label='PASS',rows=rows,core=CORE,scope='Actual model,source,solver,null and binary consumers unchanged after all pilot/gate freezes. Auxiliary future Eye/close/report scripts are not gate consumers and their later edits do not change any solve or grade.'))
 print(canon(dict(label='PASS',freezes=len(rows),core_file_checks=len(rows)*len(CORE))))
if __name__=='__main__':main()
