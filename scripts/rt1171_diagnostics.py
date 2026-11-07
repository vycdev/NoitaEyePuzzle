"""Report-only root and supplied-remainder diagnostics on exposed puzzle plants."""
from rt1171_model import *
from rt1171_run import call

def main():
 clock('branch_diagnostics_start')
 rows=[]
 for i in range(2):
  req=read(G/f'inputs/development{i}.json');ans=read(G/f'answers/development{i}.json');ts=ans['key']['tapes']
  res,rec=call('CENSUS',f'CENSUS_root{i}',req,60);assert not res['capped'];rows.append(dict(plant=1168100000+i,mode='initial_action',result=res))
  counts=collections.Counter(x for row in ans['plaintext']for x in row if x);x=counts.most_common(1)[0][0]
  fixed={str(y):s for y,s in enumerate(ts)if y!=x};rq=dict(req,fixed_tapes=fixed)
  res,rec=call('CENSUS',f'CENSUS_remainder{i}',rq,60);assert not res['capped'] and res['surviving_actions']>=1;rows.append(dict(plant=1168100000+i,mode='all_but_most_frequent_action_supplied',unknown_letter=x,occurrences=counts[x],result=res))
  res,rec=call('Y',f'Y_oneunknown{i}',rq,30);rows.append(dict(plant=1168100000+i,mode='Y_all_but_most_frequent_supplied',unknown_letter=x,status=res['status'],seconds=res['seconds'],best_score=res['best_score'],certificates=len(res['keys'])))
 write(R/'BRANCH_DIAGNOSTICS1171.json',dict(status='REPORT_ONLY',rows=rows,warning='Root horizons describe the supplied naming and known text. Search max horizons can come from different branches; they are not one full-packet witness. Supplied-remainder cases are not unknown-key recovery or gate credit.'))
 clock('branch_diagnostics_complete')
if __name__=='__main__':main()
