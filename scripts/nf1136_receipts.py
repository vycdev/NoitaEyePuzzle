"""Finalize immutable diagnostic links and describe the measured search wall."""
from nf1136_common import *

def main():
    clock('diagnostic_receipts_before');ladder=read(R/'LADDER1136.json');rows=ladder['rows'];assert len(rows)==7
    old=pin(R/'FORECAST1136.json');snapshot=G/'ladder_diagnostics.json';write(snapshot,dict(status='COMPLETE_DIAGNOSTICS',rows=rows))
    forecast=read(R/'FORECAST1136.json');forecast['measured_diagnostics']=pin(snapshot);write(R/'FORECAST1136.json',forecast)
    ladder['forecast']=pin(R/'FORECAST1136.json');write(R/'LADDER1136.json',ladder)
    selected=[]
    for r in rows:
        if r['bodies']!=9:continue
        s=next(s for s in r['settings']if s['mechanical']==0)
        selected.append(dict(clocks=r['clocks'],status=s['status'],seconds=s['seconds'],build_seconds=s['build_seconds'],conflicts=s['conflicts'],branches=s['branches'],trie_nodes=s['trie_nodes'],variables=s['variables']))
    witnesses=[s['clocks']for s in selected if s['status']=='WITNESS'];caps=[s['clocks']for s in selected if s['status']=='CAPPED']
    exact_tree_nodes=4*sum(math.factorial(83)//math.factorial(83-d)for d in range(84))
    write(R/'WALL1136.json',dict(status='DESCRIPTIVE_DIAGNOSTIC_NOT_A_TIME_BOUND',true_mechanical0=selected,largest_witness_horizon=max(witnesses,default=None),first_capped_horizon=min(caps,default=None),unpruned_naming_assignment_tree_nodes=exact_tree_nodes,unpruned_tree_log10=math.log10(exact_tree_nodes),forecast_explanation='Exact unpruned partial-bijection tree has4*sum_d83!/(83-d)!nodes, including roots. Conflict counts, first-witness costs and caps show the measured wall, but do not bound the pruned full-packet tree. No justified <=40hour forecast.',immutable_snapshot=pin(snapshot),forecast=pin(R/'FORECAST1136.json')))
    write(R/'RECEIPT_LINKS1136.json',dict(status='PASS',old_forecast_version=old,old_forecast_git_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),new_forecast=pin(R/'FORECAST1136.json'),final_ladder=pin(R/'LADDER1136.json'),immutable_rows=pin(snapshot),correction='The running ladder had linked forecast to its transient RUNNING receipt, then replaced that receipt at completion. Final links now use an immutable ignored rows snapshot and form an acyclic chain. Source fixed for regeneration; numerical constraints, inputs, outputs and rows unchanged.',no_numerical_regrading=True))
    clock('diagnostic_receipts_complete')
if __name__=='__main__':main()
