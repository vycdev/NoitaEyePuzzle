"""Prospective raw-count comparison; one frozen detector-only Eye import."""
from cm1164_common import *
FAMILIES=['C1','C2','N1','N2']
STATS=['S_full','S_sq','S_core']
def freeze():
    clock('stage1_freeze_before')
    out=child('scripts/cm1164_measure.py',[],120,'detector_build');assert out['reason']=='EXIT'
    write(R/'FREEZE_A1164.json',dict(status='FROZEN',before_cohort=True,before_eye_import=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),families=dict(C1='Z83 letter-dependent translations; fixed3a readers; each shift uniformly from56values proving no-double;seeded arbitrary common reset',C2='1163COSET17:17phasekeys;rawphase t before49,t-ALIGN after;bodychart x+7b after49',N1='1071leadingA4/A27:two recipefields,arbitrarycommonreset',N2='1071RAIL3 on even case,SD_SWAP on odd;frozen1061actions,arbitrarycommonreset'),source='Unchanged1065plaintext(seed,corpus):lengths,36forks,18joined34-character copyspans;8freshbooks indexed0..7in each family. No detector/source or key redraw;C2doubles reported, not filtered.',pilot='First2perfamily. PASS iff some raw failure-count statistic has min(N1+N2)>max(C1+C2). Pilot uses same first2 as final8.',cohort='8each,seed1164200000+8*family_index+index,keyseed+100000',statistics=dict(S_full='rt1065commutation legacy=True:C5extra-map definition,119Eye reference;rawfailures',S_sq='tp1057_commute.count total failures,defined denominator reported;128/182Eye reference',S_core='Same square count on unchanged CERTRULE1071trimmedcores;rawfailures plus defined;fewerthan10Eye squares=>UNCLEAR'),diagnostics=['passages','merged_windows','closures','offsets','passage-count14to24subset'],verdict='PerstatHOLDS iff Eye>max16C;REOPENED iff Eye<=linear75thpercentile16C;elseUNCLEAR;S_core<10defined=>UNCLEAR. OverallHOLDS iff(S_coreorS_sqHOLDS)andnoneREOPENED;REOPENED iffS_fullandS_sqREOPENED;elseUNCLEAR. FailedpilotforcesUNCLEAR/branchA.',eye_prior='119C5,128/182squares,18passages,4trimmedcoresalreadyknown;no novel discovery claim',files=[pin(p) for p in [ROOT/'scripts/cm1164_measure.py',ROOT/'scripts/cm1164_cohort.py',ROOT/'scripts/cm1164_stage1.py',R/'SOURCES1164.json',ROOT/'results/copy_cores_1071_20261105/CERTRULE1071.json']]))
    checkpoint('FREEZE_A raw counts commuting null cohort before generation and Eye read')
    write(G/'freeze_a_push.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
def run():
    clock('stage1_cohort_before');assert (G/'freeze_a_push.json').exists();rows=[]
    for j in range(8):
        for family in FAMILIES:
            tag=f'cohort_{family}_{j}';p=G/f'cohort/{family}_{j}_row.json';out=child('scripts/cm1164_cohort.py',[family,j],120,tag)
            if out['reason'] in ('TIME','MEMORY'):out=child('scripts/cm1164_cohort.py',[family,j],600,tag+'_rerun')
            assert out['reason']=='EXIT',(family,j,out)
            rows.append(read(p))
        if j==1:
            pilot={s:min(r['metrics'][s] for r in rows if r['family'].startswith('N'))>max(r['metrics'][s] for r in rows if r['family'].startswith('C')) for s in STATS}
            write(R/'PILOT1164.json',dict(passed=any(pilot.values()),separation=pilot,rows=rows.copy(),fallback='BranchAifnone'))
    write(R/'COMMUTENULL1164.json',dict(rows=rows,distributions={f:{s:[r['metrics'][s] for r in rows if r['family']==f] for s in STATS+['S_sq_defined','S_core_defined','passages']} for f in FAMILIES},passage_matched={f:[r for r in rows if r['family']==f and 14<=r['metrics']['passages']<=24] for f in FAMILIES},pilot=read(R/'PILOT1164.json')))
    out=child('scripts/cm1164_stage1.py',['eye'],120,'eye_detector_only');assert out['reason']=='EXIT'
    x=read(R/'EYE_STATS1164.json');write(R/'STAGE1_VERDICT1164.json',x['verdict'])
    with (ROOT/'notes/COMMUTE_20261107.md').open('a') as f:f.write('\nStage 1: '+x['verdict']['overall']+'; branch '+x['verdict']['branch']+'. Raw Eye counts '+str(x['metrics'])+'. All32syntheticpackets and their full distributions are retained. No key or language fit touched the Eyes.\n')
    clock('stage1_complete',**x['verdict']);checkpoint('stage1 commuting-null raw counts and detector-only Eye diagnostic')
def eye():
    from cm1164_measure import eye_import,measure
    assert not (R/'EYE_STATS1164.json').exists(),'singleStage1Eyeimport'
    ct,source=eye_import();ms,detail=measure(ct);assert (ms['S_full'],ms['S_sq'],ms['S_sq_defined'],ms['passages'])==(119,128,182,18)
    rows=read(R/'COMMUTENULL1164.json')['rows'];vs={};ranges={}
    for s in STATS:
        c=sorted(r['metrics'][s] for r in rows if r['family'].startswith('C'));n=sorted(r['metrics'][s] for r in rows if r['family'].startswith('N'));q=c[11]+.25*(c[12]-c[11])
        vs[s]='UNCLEAR' if s=='S_core' and ms['S_core_defined']<10 else 'HOLDS' if ms[s]>max(c) else 'REOPENED' if ms[s]<=q else 'UNCLEAR'
        ranges[s]=dict(commuting=[min(c),max(c)],noncommuting=[min(n),max(n)],commuting75=q,eye=ms[s])
    pilot=read(R/'PILOT1164.json')['passed'];overall='UNCLEAR' if not pilot else 'HOLDS' if any(vs[s]=='HOLDS' for s in ('S_core','S_sq')) and 'REOPENED' not in vs.values() else 'REOPENED' if all(vs[s]=='REOPENED' for s in ('S_full','S_sq')) else 'UNCLEAR'
    verdict=dict(overall=overall,branch='B' if overall=='HOLDS' else 'A',per_statistic=vs,ranges=ranges,pilot_passed=pilot)
    write(R/'EYE_STATS1164.json',dict(metrics=ms,source=source,detector=detail,verdict=verdict,freeze_push=read(G/'freeze_a_push.json'),key_fit=False,language_score=False,detector_only=True))
if __name__=='__main__':dict(freeze=freeze,run=run,eye=eye)[sys.argv[1]]()
