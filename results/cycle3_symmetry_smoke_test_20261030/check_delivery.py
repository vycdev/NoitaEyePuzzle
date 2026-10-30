#!/usr/bin/env python3
"""Validate the actual note's numerical block against sealed physical outputs."""
import sys
sys.dont_write_bytecode=True
import experiment as E
import verify_completion as V

BEGIN='<!-- BEGIN VERIFIED NUMERICAL REPORT -->\n'
END='<!-- END VERIFIED NUMERICAL REPORT -->'


def check(text,expected):
    if text.count(BEGIN)!=1 or text.count(END)!=1:
        raise ValueError('missing/duplicate numerical report block')
    block=text.split(BEGIN,1)[1].split(END,1)[0]
    if block!=expected:
        raise ValueError('semantic numerical report mismatch')


def main():
    E.clock('before actual report semantic check')
    folder=E.G/'main';seal=E.read(E.R/'OUTPUT_SEAL.json')
    audits=E.validate_rows(folder,E.MAIN,seal)
    comp=E.paired(folder,E.MAIN,seal,audits)
    E.semantic_compare(comp,E.read(E.R/'PAIRED.json'))
    completion=E.read(E.R/'COMPLETION_AUDIT.json')
    for row in completion['cnfs']:
        for arm,h in row['hashes'].items():
            assert h==E.digest(folder/'solver'/f"output_{row['seed']}_{arm}.cnf")
        assert row['same_dimacs']==(row['hashes']['baseline']==row['hashes']['variant'])
    expected=V.numerical_text(comp,audits,completion['cnfs'])
    note=E.R.parent.parent/'notes'/'CYCLE3_SYMMETRY_SMOKE_TEST_20261030.md'
    text=note.read_text();check(text,expected)
    assert expected==(E.R/'NUMERICAL_REPORT.md').read_text()
    mutation=text.replace(BEGIN+expected,BEGIN+expected.replace('Baseline physically solved 8/8','Baseline physically solved 7/8',1))
    assert mutation!=text
    rejected=E.expect_reject(lambda:check(mutation,expected))
    E.dump(E.R/'REPORT_CHECK.json',{'sealed_outputs_to_note_numeric_block':'PASS',
            'rehashed_actual_report_count_tamper_rejected':rejected,
            'report':E.digest(note),'script':E.digest(E.R/'check_delivery.py')})
    E.clock('actual report semantic check checkpoint');E.manifest()


if __name__=='__main__':main()
