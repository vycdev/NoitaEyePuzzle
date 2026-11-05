from pd1086_common import *
def main():
 clock('diagnosis_before');from pd1086_action_controls import main as qualify
 qualify();from pd1086_action_oracle import main as action_main;action_main()
 from pd1086_cp_solver import solve
 p=G/'controls/full_H27.json';saved=read(p);o,c=solve(saved['recipe'],saved['ciphertext'],'cp_names_only_H27_diagnostic',cap=60,supplied=saved['naming']);truth=saved['plaintext'];matches=[sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s))for w in o['witnesses']];write(R/'NAMES_ORACLE1086.json',dict(status=o['status'],classes=len(o['witnesses']),true_class_present=any(w['text']==truth for w in o['witnesses']),correct_range=[min(matches),max(matches)]if matches else None,call=c,scope='Exposed development diagnostic: initial names supplied, H27map stillunknown. No ciphertext-only, pilot, owner-gate or Eye credit. Comparison to the original60secondnames-onlyDFSdiagnostic is descriptive, not a fresh recovery result.'))

 rows=[]
 for r in read(R/'POWER_CP1086.json')['rows']:
  for c in r['calls']:
   if c['kind']!='plant':continue
   saved=read(ROOT/c['development']['path']);out=read(ROOT/c['call']['output']['path']);truth=saved['plaintext'];vals=[]
   for w in out['witnesses']:
    correct=sum(a==b for x,y in zip(truth,w['text'])for a,b in zip(x,y));vals.append(dict(correct=correct,total=1027,exact=correct==1027,selected_reencrypts=__import__('pd1086_models').encode(saved['recipe'],w['text'],w['naming'],w['classmap'])==saved['ciphertext']))
   rows.append(dict(recipe=r['recipe'],case=c['case'],status=out['status'],emitted=len(vals),total_classes=len(vals)if out['status']=='COMPLETE'else None,witnesses=vals,no_gate_credit=True))
 write(R/'DEVELOPMENT_WITNESSES1086.json',dict(rows=rows,scope='Alreadyexposeddevelopmentanswersopenedonlyafterallcircuitscreenoutputsclosed. No pilot or freshgatecredit. Cappedwitnesslistsarelowerbounds.'))
 clock('diagnosis_complete');checkpoint('record component oracles without recovery gate credit')
if __name__=='__main__':main()
