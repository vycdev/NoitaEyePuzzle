"""Integrate this stopped study into lane1's shared ledger and existing map node."""
from common import *
from finish import NEXT
clock('Housekeeping before own ledger and map edits')
ledger=read(ROOT/'notes/IDEAS.md').decode()
assert '## Return anatomy — October 29, 2026' not in ledger
summary='\n'.join([
    'On October 29, 2026, we checked whether repeated symbols after two messages separate explain the shared imbalance in their symbol counts.',
    'The saved-data count checks passed for 512 artificial message sets.',
    'The planned comparison could not be completed because three of 64 deck samples had too few non-return positions for matched controls.',
    'An earlier Eye check also stopped on a tiny floating-point arithmetic difference, so no Eye return-share estimate or model classification was released.',
    'No readable Eye text appeared, and the next step is to validate a comparison whose controls match the positions actually removed.'
])
section='''## Return anatomy — October 29, 2026

Owner/orchestrator step108, lane1, Tier1. **TOO WEAK** under the frozen pilot stop; no Eye return-carried/off-return/mixed or flatness conclusion. [Report](RETURN_ANATOMY_20261029.md), [protocol](../results/return_anatomy_20261029/PROTOCOL.json), [stage status](../results/return_anatomy_20261029/STAGE_STATUS.json). No readable Eye text, fitted key, new cipher SIGNAL, Tier2 promotion or recovery-gate credit.

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
|2026-10-29 / Tier1 / RA108-freeze|Return-position removal might distinguish carried-state C6 from background label bias.|Freeze R/N,200masks,signed rho/rho_b,OLS5–64,sustained windows and readings before Eye access.|UNCLEAR / frozen13:23:29UTC,SHA684e3826906d8c7dc29a649754ea6967ed5d50bbb9907bee60660097732e5ad8.|All-nine historical b/C6/S2/bins informed design;no held-out claim.|
|2026-10-29 / Tier1 / RA108-oracle|Independent return code must reproduce saved106 profiles.|256saved92m8+256saved98m16;all64counts/opportunities,bins,S2;centered-count C6.|NOTHING / PASS512/512;counts exact,C6 within1e-10. [oracles](../results/return_anatomy_20261029/SAVED_ORACLES.json).|No new masked scores on full512;all named packet manifests authenticate.|
|2026-10-29 / Tier1 / RA108-eye|Authorized deterministic Eye calculation must first reproduce exact b110.9041095890411.|One raw read,baseline identity before masked C6/shares.|UNCLEAR / STOP:b110.90410958904113,~2.84e-14arithmetic-order error;no rho/rho_b/control spread. [failure](../results/return_anatomy_20261029/FAILURE.json).|Position classes/hazard evaluated before failedassert,unsealed/lost;no rerun or cached-data rescue;intended stageorder incomplete.|
|2026-10-29 / Tier1 / RA108-pilot|rho must separate64UR from64m8 and64m8 from64R-resampled controls at two-sidedMWp<.01.|First64saved92m8 and101screenUR;200exact raw-R-cardinality masks without replacement fromN.|UNCLEAR / TOO WEAK;3/64m8 haveR>N,so both64case p-values unavailable. [pilot](../results/return_anatomy_20261029/PILOT.json).|No replacement packets,complete-case test,threshold change or main run.|
|2026-10-29 / Tier1 / RA108-control|Resampling originalR labels should move fixed-location rho towards0.|64derived interventions;originalR/N and pairedmask seed fixed.|UNCLEAR / available61medians:m8=1.183335447,resampled=.174459316;UR64=.216940125;no qualifying p. [missing](../results/return_anatomy_20261029/PILOT_MISSING.json).|Histogram perturbations,not legal-key plants;ratios unstable nearC6=0;rawRincludes alreadyexcluded openings,so effective deletion counts differ.|
|2026-10-29 / Tier1 / RA108-main|Eye rho and slope may distinguish deck/non-deck laws.|19separate namedcohorts authenticated,atmost256percohort;mainonlyafterpilotPASS.|UNCLEAR / NOT_RUN;allEye cohortranks,anatomy/FLATreading and numericStage3table withheld. [status](../results/return_anatomy_20261029/STAGE_STATUS.json).|No model exclusion;conditional theoryp~fix(Delta)/83 and66/popportunities only;64derivedcontrols,0newencoders/fullplants.|

NEXT: '''+NEXT+'\n'
# Replace the current five-sentence summary, preserving every older experiment row.
remainder=ledger.split('\n\n',1)[1]
(ROOT/'notes/IDEAS.md').write_text(summary+'\n\n'+section+'\n\n'+remainder)
m=obj(ROOT/'data/research-map.json');n=next(x for x in m['nodes']if x['id']=='fingerprint-catalogue')
n['description']+=' Step108 freezes return-position attribution of b/C6 and a descriptive per-lag hazard, then stops on exact-control infeasibility.'
n['entryCondition']+=' Step108 authorizes one frozen deterministic Eye calculation and read-only saved-cohort rescoring;no unknown-key recovery.'
n['rule']+=' Step108 requires64UR-vs-m8 and64m8-vs-R-resampled two-sidedMWp<.01,both;exact200matched masks withoutreplacement;otherwiseSTOP TOO WEAK.Main RETURN-CARRIED/OFF-RETURN/MIXED and all-deck slope rule onlyafterpilotPASS.'
n['observed']+=' Step108:512saved106identitychecksPASS;soleEyeattempt fails exactb float assertion110.90410958904113vs110.9041095890411 beforemaskedvalues. Pilot3/64m8 haveinsufficientN;both64casepvaluesunavailable,TOO WEAK. Available61m8/resampled mediansrho1.183335447/.174459316;UR64.216940125. 19inputcohorts authenticated;mainandnumericStage3NOT_RUN;0Eye returnshareranks,0newencoders,64derivedcontrols.'
n['limits']+=' Step108 has no completedEye rho/rho_b,controlspread or hazardclassification;initialunsealedhazard evaluatedbeforefailedassert,no rerun. RawR includes openingpositions alreadymasked by93,so control/effective deletion counts differ. Missingcontrols notsilentlydropped;no completecase rescue,model exclusion or gatecredit.'
n['next']=NEXT
for label,path in [('Return anatomy stopped report','notes/RETURN_ANATOMY_20261029.md'),('Return anatomy binding pilot','results/return_anatomy_20261029/PILOT.json'),('Return anatomy stage status','results/return_anatomy_20261029/STAGE_STATUS.json')]:
    n['evidence'].append(dict(label=label,path=path))
(ROOT/'data/research-map.json').write_text(json.dumps(m,indent=2,ensure_ascii=True)+'\n')
save('CHECKS.json',dict(status='PENDING',required=['build_research_map.py','tests/test_research_map.cjs','check_artifact_budget.py staged']))
clock('Housekeeping own ledger/map checkpoint')
