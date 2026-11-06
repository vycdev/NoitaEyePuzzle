"""Authenticate generation dependencies against the pre-existing1088 pins."""
from bf1092_common import *
def main():
    prior=ROOT/'results/joint_passage_1088_20261106/PIN_SUPPLEMENT1088.json';old=read(prior);wanted=['results/crib_rung_20261102/FORM.json','results/crib_rung_20261102/pins/sampler867.py']
    rows=[]
    for name in wanted:
        expected=next(p for p in old['files'] if p['path']==name);assert sha(ROOT/name)==expected['sha256'];rows.append(dict(**pin(ROOT/name),expected_from1088=expected['sha256']))
    write(R/'DEPENDENCY_SUPPLEMENT1092.json',dict(passed=True,prior=pin(prior),files=rows,method='Historical expected SHA values were frozen before1092; current bytes authenticate the exact geometry and key sampler consumed by1092. This supplements the initial direct pin set without changing code, settings or plants.'))
if __name__=='__main__':main()
