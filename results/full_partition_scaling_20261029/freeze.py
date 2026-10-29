"""Seal owned code plus only the historical scientific modules actually used."""
from common import ROOT, REPO, clock, digest, save
FILES=['PROTOCOL.json','common.py','regression.py','confidence.py','prefix.cpp',
       'prefix.py','source_bounds.py','main.py','validate.py','forecast.py','freeze.py']
OLD=['results/differential_crib_solver_20261029/model.py',
     'results/full_partition_information_bound_20261029/census.py',
     'results/full_partition_information_bound_20261029/SUMMARY.json']
if __name__=='__main__':
    save('FREEZE.json',dict(owned={x:digest(ROOT/x) for x in FILES},
        historical={x:digest(REPO/x) for x in OLD},checkpoint=clock('freeze_before_first_random_draw'),
        notes='Exact regressions/prefix coefficient census are deterministic. No random confidence draw or main case preceded this seal. Pre-seal implementation fixes were JSON key normalization and generator-to-tuple conversion; historical code unchanged.'))
