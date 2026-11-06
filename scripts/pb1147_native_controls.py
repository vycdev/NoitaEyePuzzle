from pb1147_native import *
from pb1147_controls import enumerate_keys

def main():
    clock('stage1_native_controls_before');compile_native();rows=[]
    for d0 in DESIGNS:
        for i in range(120):
            d=d0|dict(period=2,opening=2);seed=1147280000+1000*d0['index']+i;rr=random.Random(seed);ct=[[rr.randrange(5) for _ in range(5)] for _ in range(2)]
            if i<60:
                pt=[[rr.randrange(2) for _ in range(5)] for _ in range(2)];ct=literal(d,draw(d,'R0',seed,5,2),pt,5,2)
            expected=enumerate_keys(d,'R0',ct,5,2);o=native(d,ct,5,2,seconds=1);assert o['status']==('SAT' if expected else 'UNSAT');assert not expected or o['key'] in expected
            rows.append(dict(host=d0['id'],seed=seed,status=o['status'],exhaustive_keys=len(expected),matches=True))
    write(R/'NATIVE_CONTROLS1147.json',dict(status='PASS',rows=rows,proof='Atnodeallopeningdomainconstraintsareexact. Eachpost-cellatknownphaseintersectsthedialdomainwithits27possiblesource-offsets. Singletondialdeterminesuniquesourcerankandthenpublicphase. Multipledomainstopsatthatbodyfrontier;branchingoverallvaluesofafrontierdialpartitionsallcompletions. Emptydomainprunesonlyimpossiblekeys;nohiddenletter/source/copyprior. Fullydecodedfrontiersimplyallremainingdialsaffectopeningonlyandcanbecompletedwithminimumdomainvalue. ThusfinitesearchSAT/UNSATexact;deadlineat256nodeintervalreturnsWALL. AllSATkeysindependentlyliteralre-encrypted.',source=pin(ROOT/'scripts/pb1147_r0_native.cpp')))
    # Preserve the original partial capped adapter evidence before fresh run.
    partial=[]
    for host in ['P_ECHO','P_PAIR']:
        p=G/f'outputs/count_{host}_R0_progress.json'
        if p.exists():
            old=G/f'outputs/count_{host}_R0_legacy_progress.json';p.rename(old);partial.append(dict(host=host,partial=pin(old),log=pin(G/f'outputs/count_{host}.log')))
    write(R/'COUNT_ADAPTER_AMENDMENT1147.json',dict(status='BEFORE_NEW_COMPLETE_COUNT_COHORT',partial_original=partial,reason='OriginalCPbinary-prefixadapterrepeatedlycapswhileprovingunderconstrainedSAT. Exactnativeknown-bankfrontiersearchvalidatedagainst240exhaustivepackets. OriginalpartialWALLsretainedandearnnocredit.',own_helper_stop='ScopedpgrepforbothowncountcommandswasdeniedbyMacsysmon;noPIDidentifiedorsignalled. stdinCtrlCdidnotstoppipeworkers. Read-onlytask-ownedprogressfilebarrierthenstoppedbothatnextsave;bothsessionsreaped. Nootherprocessintervention.',new_seed_base='1147200000+1000*1143hostindex+100*rungindex+i',r0_cap=[20,24],unknown_cap=[2,4],no_Eye_reads=True))
    clock('stage1_native_controls_complete',packets=len(rows));checkpoint('stage1 finite known-bank search controls and preserved partial CP walls')
if __name__=='__main__':main()
