#!/usr/bin/env python3
"""Reconstruct DIMACS, physical audits and report tables after the output seal."""
import sys
sys.dont_write_bytecode=True
import hashlib, json, math
from pathlib import Path
import experiment as E


def cnf_digest(build):
    h=hashlib.sha256();size=0
    def add(s):
        nonlocal size
        b=s.encode();h.update(b);size+=len(b)
    add('p cnf %d %d\n'%(build['pool'].top,len(build['clauses'])))
    for clause in build['clauses']:
        add(' '.join(map(str,clause))+' 0\n')
    return {'sha256':h.hexdigest(),'bytes':size}


def numerical_text(comp, audits, cnfs):
    s=comp['summary'];arms=s['arms'];ticks=sum(x.get('physical',{}).get('ticks',0) for x in audits)
    checks=sum(x.get('physical',{}).get('ejection_checks',0) for x in audits)
    text=E.table_text(comp)+'\n'
    text+=(f"The baseline total end-to-end time was {arms['baseline']['total_end_to_end_s']:.6f} s; "
           f"the variant total was {arms['variant']['total_end_to_end_s']:.6f} s. "
           f"The all-case capped baseline/variant ratio was {s['all_case_capped_ratio']:.6f}; "
           f"the geometric mean solved-pair ratio was {s['geometric_mean_solved_pair_ratio']:.6f} "
           f"over {s['both_solved']}/{s['cases']} pairs.\n\n")
    text+=(f"Independent main audits checked {ticks} emissions and decoded tokens and {checks} "
           f"universal legality inequalities with zero residuals. Exact original-key matches were "
           f"{arms['baseline']['exact_original_keys']}/{s['cases']} baseline and "
           f"{arms['variant']['exact_original_keys']}/{s['cases']} variant; this is not a uniqueness claim.\n\n")
    text+=(f"The added symmetry clauses were active on {s['active_reduction_cases']}/{s['cases']} main cases. "
           f"The two DIMACS files were byte-identical on {sum(x['same_dimacs'] for x in cnfs)}/{len(cnfs)} pairs. "
           "Observed timing differences cannot demonstrate a reduction benefit on identical CNFs.\n\n")
    text+='| Seed | Arm | Build s | Write s | Load s | Solve s | Audit s | Variables | Clauses | Conflicts | Decisions |\n'
    text+='| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |\n'
    def sec(v):return 'unavailable' if v is None else f'{v:.6f}'
    for row in comp['rows']:
        for arm,x in row['arms'].items():
            stats=x.get('stats') or {}
            text+=(f"| {row['seed']} | {arm} | {sec(x['build_s'])} | {sec(x['serialization_s'])} | "
                   f"{sec(x['load_s'])} | {sec(x['solver_s'])} | {sec(x['audit_s'])} | "
                   f"{x['variables']} | {x['clauses']} | {stats.get('conflicts','unavailable')} | {stats.get('decisions','unavailable')} |\n")
    text+='\nTimes include a separate DIMACS write column. End-to-end caps cover packet read, build, DIMACS serialization, solver load, search, witness extraction and physical audit. Parent supervision and JSON delivery add small observed overhead; every unsuccessful status is charged the full 300 seconds in the capped comparison.\n'
    return text


def main():
    E.verify_freeze();E.clock('before exact DIMACS and numerical report reconstruction')
    folder=E.G/'main';seal=E.read(E.R/'OUTPUT_SEAL.json')
    audits=E.validate_rows(folder,E.MAIN,seal)
    comp=E.paired(folder,E.MAIN,seal,audits)
    E.semantic_compare(comp,E.read(E.R/'PAIRED.json'))
    cnfs=[]
    for seed in E.MAIN:
        p=E.read(folder/'solver'/f'packet_{seed}.json');hashes={}
        for arm in E.ARMS:
            b=E.engine(p,arm,build_only=True)
            hashes[arm]=cnf_digest(b)
            assert hashes[arm]==E.digest(folder/'solver'/f'output_{seed}_{arm}.cnf')
        row=next(r for r in comp['rows'] if r['seed']==seed)
        same=hashes['baseline']==hashes['variant']
        if len(row['unknown_labels'])<2:
            assert same
            a=row['arms']['baseline'];b=row['arms']['variant']
            if a['status']==b['status']=='SAT':
                assert a['stats']==b['stats']
        cnfs.append({'seed':seed,'hashes':hashes,'same_dimacs':same})
    text=numerical_text(comp,audits,cnfs)
    path=E.R/'NUMERICAL_REPORT.md';path.write_text(text)
    empty=E.G/'empty_numerical_report';assert not empty.exists();empty.mkdir()
    # Source artifacts reconstructed in a distinct empty folder; original timings
    # are sealed measurements rather than repeated-search expectations.
    E.dump(empty/'PAIRED.json',comp);E.dump(empty/'CNFS.json',cnfs)
    (empty/'NUMERICAL_REPORT.md').write_text(numerical_text(E.read(empty/'PAIRED.json'),audits,E.read(empty/'CNFS.json')))
    assert E.digest(path)==E.digest(empty/'NUMERICAL_REPORT.md')
    E.expect_reject(lambda:E.check_table(text,text.replace('end-to-end time was','end-to-end time WAS',1)))
    E.dump(E.R/'COMPLETION_AUDIT.json',{
        'cnfs':cnfs,'all_dimacs_reconstructed_exactly':True,
        'independent_main_ticks':sum(a.get('physical',{}).get('ticks',0) for a in audits),
        'independent_main_ejection_checks':sum(a.get('physical',{}).get('ejection_checks',0) for a in audits),
        'zero_residuals':True,'all_case_paired_summary_rebuilt':True,
        'empty_numerical_report_rebuild_exact':True,'report_semantic_tamper_rejected':True,
        'no_replacement_search_needed':True,'numerical_report':E.digest(path),
        'script':E.digest(E.R/'verify_completion.py')})
    E.clock('exact DIMACS and numerical report reconstruction checkpoint');E.manifest()


if __name__=='__main__':main()
