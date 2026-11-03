"""Resume only ungenerated additional cohorts; frozen search methods unchanged."""
from dnam961_t2_more import *
def main():
 phase=sys.argv[1];ident='H3_O1'if phase=='H3O1'else'L1_CP';c=next(c for c in read(R/'SECOND_TIER.json')['cells']if c['cell']==ident);old=next(c for c in read(R/'T2_RESULTS.json')['cells']if c['cell']==ident);cap=old['case_cap_seconds'];output=R/('T2_RESUMED_H3_RESULTS.json'if phase=='H3O1'else'T2_OWNER_RULE_RESULTS.json')
 assert not output.exists()and not(R/f'GATE_CONFIG961_T2_MORE_{ident}.json').exists(),'NO_REPEATED_COHORT'
 assert not any(read(p).get('stopped_on_candidate')for p in R.glob('T2*EYE_RESULTS.json')),'STOP_ON_CANDIDATE'
 if used()+13*cap+240<=12000:
  row=gate(c,cap,phase=='OWNER')
 else:row={**old,'label':'DEFERRED_TO_SLOT','reason':'Released reservations still do not cover frozen13search budget plus240s closeout; no new packet generated'}
 write(output,dict(cells=[row],original_results_unchanged=True,reason='Continue already-declared remaining queue / fresh owner-rule correction, no prior Eye repeat'))
if __name__=='__main__':main()
