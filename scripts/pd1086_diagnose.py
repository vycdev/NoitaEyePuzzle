from pd1086_common import *
def main():
 clock('diagnosis_before');from pd1086_action_oracle import main as action_main;action_main()
 from pd1086_cp_solver import solve
 p=G/'controls/full_H27.json';saved=read(p);o,c=solve(saved['recipe'],saved['ciphertext'],'cp_names_only_H27_diagnostic',cap=60,supplied=saved['naming']);truth=saved['plaintext'];matches=[sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s))for w in o['witnesses']];write(R/'NAMES_ORACLE1086.json',dict(status=o['status'],classes=len(o['witnesses']),true_class_present=any(w['text']==truth for w in o['witnesses']),correct_range=[min(matches),max(matches)]if matches else None,call=c,scope='Exposed development diagnostic: initial names supplied, H27map stillunknown. No ciphertext-only, pilot, owner-gate or Eye credit. Comparison to the original60secondnames-onlyDFSdiagnostic is descriptive, not a fresh recovery result.'))
 clock('diagnosis_complete');checkpoint('record component oracles without recovery gate credit')
if __name__=='__main__':main()
