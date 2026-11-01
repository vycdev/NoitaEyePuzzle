"""Preparation only: static arithmetic, exact allowlisted source/code pins."""
import json,time
from runtime import ROOT,START,entry,clock,write,sha,now
from accounting_check import check

def main():
    entry();assert time.time()-START<2700,'paper45min'
    clock('paper_and_preparation')
    write(ROOT/'STATIC_PREOUTCOME.json',check())
    repo=ROOT.parents[1]
    paths=['AGENTS.md','notes/FANO_DUAL_DECK_CHARACTERS_20261101.md',
       'results/fano_dual_deck_characters_20261101/PROOF.md',
       'results/fano_dual_deck_characters_20261101/boot754.py','notes/IDEAS.md','data/research-map.json']
    pins={p:{'bytes':len((repo/p).read_bytes()),'sha256':sha((repo/p).read_bytes())} for p in paths}
    assert (ROOT/'boot754.py').read_bytes()==(repo/paths[3]).read_bytes()
    write(ROOT/'SOURCE_PINS.json',{'utc':now(),'rawGit':'3ceefb7b55fa5ffddac5118113261833c43517f2',
        'source_pins':pins,'discovery':'exact named sources and focused371/496/754/851/857/859/861 ledger/map queries only',
        'antecedents':'371 orientation;496 observable-register limits;861 equal characters with failed boundary controls',
        'historical_kernel_policy':'only unchanged754bootstrap copied; no old861 scientific kernels',
        'no_dependencies':['863','865']})
    files=['PROOF.md','PROTOCOL.md','boot754.py','runtime.py','catalog.py','route_a.py','route_b.py','check_c.py','worker.py','controls.py','compare.py','pilot.py','supervise.py','accounting_check.py','prepare.py']
    write(ROOT/'FROZEN_FILES.json',{'utc':now(),'files':{p:sha((ROOT/p).read_bytes()) for p in files},
        'no_outcomes_yet':True,'seal':'the next Git protocol/code/budget commit; no later scientific edits allowed'})
    clock('paper_and_preparation',True)
if __name__=='__main__':main()
