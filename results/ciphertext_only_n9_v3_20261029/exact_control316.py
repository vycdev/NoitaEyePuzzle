"""Prove that the N7 diagnostic tally equals197's complete coefficient census."""
import json,math
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,history

def main():
    history();from prefix import coefficient
    path=REPO/'results/full_partition_scaling_20261029/generated/posterior/case197450000.tsv'
    mass=Q(0)
    for line in path.read_text().splitlines():
        state,encoded,count,*_=line.split('\t')
        mass+=coefficient(7,int(state))*int(count)*54/math.comb(7,3)*Q(7,3)
    control=json.loads((ROOT/'N7_SEED_CONTROL.json').read_text())
    assert all(Q(r['exact_consistency_mass'])==mass for r in control['rows'])
    save('KNOWN_EXACT_CONTROL.json',dict(status='PASS',tag=197450000,exact_conditional_consistency_mass=str(mass),complete_census_sha256=digest(path),all_four_discovered_tallies_equal_complete_census=True,checkpoint=clock('known_exact_control_checkpoint')))
    print(json.dumps(dict(status='PASS',exact_conditional_consistency_mass=float(mass))),flush=True)

if __name__=='__main__':main()
