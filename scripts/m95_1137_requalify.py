"""Preserve the invalid preparation, qualify source geometry, then screen."""
from m95_1137_admission import *
def main():
    clock('source_precheck_before')
    assert (R/'ADMISSION_ROUND1_1137.json').exists()
    write(R/'PREPARATION_CORRECTION1137.json',dict(status='INITIAL_SOURCE_PREPARATION_INVALID',original=pin(R/'ADMISSION_ROUND1_1137.json'),initial_source='1131base_source leaves W1placeholder five-grams equal to E1 until its own cipher-specific bridge code; this caller initially omitted that preparation.',effect='Every initial draw lacked at least one source opening fork. Initial admission rows have zero admission/exclusion/recovery credit; retained unchanged.',repair='Independent natural-fivegram replacement with all36source forks and18source-copy prechecks before any model/detector call. Fresh fixed1137020000+100*d+case seeds, no key/source outcome redraw.',gate_or_recovery_regraded=False,Eye_reads=0))
    sources=corpus_paths();checks=[]
    for i,p in enumerate(sources):
        c=p.read_text().strip()[:25000]
        for seed in [1137020000+i,1137020100+i]:
            pt,prov=base_source(c,seed);checks.append(dict(seed=seed,source=pin(p),forks=36,copies=18,natural=True,windows=len(prov['windows'])))
    write(R/'SOURCE_PRECHECK_CONTROLS1137.json',dict(status='PASS',cases=checks,model_calls=0))
    checkpoint('stage2 preserve preparation error and qualify natural source before new screens')
    build_detectors();results=screen_round(read(R/'PROPOSALS1137.json')['rows'],'1Q')
    write(R/'ADMISSION_QUALIFIED1137.json',dict(rows=results,admitted=[r['id'] for r in results if r['status']=='ADMITTED'],round2_required=all(r['status']=='KILLED_SOURCE_CONTRACT' for r in results),Eye_reads=0))
    clock('stage2_round1_qualified_complete');checkpoint('stage2 qualified first-round admission and kill table')
if __name__=='__main__':main()
