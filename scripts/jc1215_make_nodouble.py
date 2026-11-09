"""Preserve prior freezes; make a separate next-feature construction adapter."""
from jc1215_common import *
def main():
    worker=(ROOT/'scripts/jc1215_map_cp.py').read_text()
    worker=worker.replace("    tree=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');", "    if req.get('no_doubles'):\n        initial=encode(cfg,key,sigma,base)\n        for b,row in enumerate(initial):\n            for t in range(1,len(row)):\n                if row[t]==row[t-1]:free.update([(b,t-1),(b,t)])\n    tree=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');")
    worker=worker.replace('    for a,b,n in forks:\n        for t in range(n):model.add', "    if req.get('no_doubles'):\n        for b,n in enumerate(L):\n            for t in range(1,n):model.add(gv[flat[b]+t]!=gv[flat[b]+t-1])\n    for a,b,n in forks:\n        for t in range(n):model.add")
    (ROOT/'scripts/jc1215_nodouble_cp.py').write_text(worker)
    driver=(ROOT/'scripts/jc1215_features.py').read_text().replace('jc1215_map_cp.py','jc1215_nodouble_cp.py')
    driver=driver.replace("label=f'MAP{count}'+('_MASK' if mask else '')", "label=f'MAP{count}'+('_MASK' if mask else '')+'_NODOUBLE'")
    driver=driver.replace('tau_fixed=1,construction=', 'tau_fixed=1,no_doubles=True,construction=')
    driver=driver.replace('cap=60,provenance=prov', 'cap=60,provenance=prov,no_doubles=True')
    driver=driver.replace("assert all(rich) and (not mask or ff['E1_W1_mask_matches']==49)", "assert all(rich) and (not mask or ff['E1_W1_mask_matches']==49) and ff['ciphertext_adjacent_doubles']==0")
    driver=driver.replace("        tag=r['tag'];clock('before_feature_'+tag);watch();publication()", "        tag=r['tag'];clock('before_feature_'+tag);watch();publication()\n        state=read(job_path()/'PROGRESS.json')\n        if 'eye_M1_STERN17' in state['completed'] and not (R/'EYE_CONTRAST1215_M1_STERN17.json').exists():\n            r['status']='PENDING_STERN_PRIORITY';rows.append(r);dump('FEATURE1215_'+label,dict(utc=utc(),rows=rows,pending_stern_priority=True));checkpoint('defer next BEATTY feature call for STERN17 priority');return")
    (ROOT/'scripts/jc1215_nodouble_features.py').write_text(driver)
    dump('NODOUBLE_ADAPTER1215',dict(utc=utc(),new_sources=[pin(ROOT/'scripts/jc1215_nodouble_cp.py'),pin(ROOT/'scripts/jc1215_nodouble_features.py')],preserved_sources=[pin(ROOT/'scripts/jc1215_map_cp.py'),pin(ROOT/'scripts/jc1215_features.py')],change='One additional public Eye structural feature: forbid within-body adjacent ciphertext equalities. Same coupled source/key seeds and constant tau1; additionally free initially doubled positions and opening-equivalent source cells. STERN17 takes priority as soon as its Eye verdict exists.'))
if __name__=='__main__':main()
