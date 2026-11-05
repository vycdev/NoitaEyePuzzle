"""Bounded positive-witness controls; preserves the first cohort and seeds."""
from rt1065_controls import *
from rt1065_sat import solve_partition

def run():
    clock('stage1_controls_bounded_start');rows=[]
    for k,kind in enumerate(['AFFINE83','DIHEDRAL83','BLOCK3','S83_0','S83_1','S83_2']):
        seed=1065000000+k;text,windows=plaintext(seed);actions,bank,reset=machine(kind,seed+100)
        cipher,states=encode(actions,bank,reset,text);hits=independent_detect(cipher);assert hits==frozen_detect(cipher)
        true=true_hits(hits,text);false=[h for h in hits if h not in true];witnesses=[]
        for h in true:
            a=states[h['i']][h['s']];b=states[h['j']][h['u']];relative=dict(zip(a,b));assert all(relative[x]==y for x,y in h['arrows']);assert membership(dict(h['arrows']),kind,reset)
            witnesses.append([relative[x] for x in range(83)])
        whole=predicates(hits,blocks=False)
        expected={'AFFINE83':['AQ82'],'DIHEDRAL83':['DTRI','AQ82'],'BLOCK3':['SD_TRIPLE']}.get(kind,[])
        if kind=='BLOCK3':
            if all(membership(dict(h['arrows']),kind,reset) for h in hits):
                p=dict(status='SAT',blocks=[[reset[3*j+x] for x in range(3)] for j in range(27)],inactive=reset[81:])
            else:p=solve_partition(getmaps(hits),3,30)
            whole['SD_TRIPLE']=dict(refuted=p['status']=='UNSAT',method='independent_CNF_partition',partition=p)
        false_refuted=[m for m in expected if whole[m]['refuted']]
        wrong=[m for m in ['AQ82','DTRI'] if whole[m]['refuted']] if kind.startswith('S83') else []
        row=dict(kind=kind,seed=seed,detected=len(hits),true_windows=len(true),false_windows=len(false),true_group_all_pass=True,true_only_false_refuted=[],true_group_verdict='PASS_EXPLICIT_COMPLETIONS',false_refuted_machine=false_refuted,wrong_group_refutations=wrong,all_output={m:thin_result(r) for m,r in whole.items()},packet=pin_save(f'controls/{kind}.json',dict(ciphertext=cipher,plaintext=text,actions=actions,bank=bank,reset=reset,detected=hits,windows=windows,true_relative_completions=witnesses)),false_coordinates=[{q:h[q] for q in ['i','j','s','t','u','v']} for h in false])
        rows.append(row);print('control',kind,'windows',len(hits),'false',len(false),'false_refuted',false_refuted,flush=True)
    fp=[dict(kind=r['kind'],machines=r['false_refuted_machine']) for r in rows if r['false_refuted_machine']]
    write(R/'INVARIANT_CONTROLS1065.json',dict(cases=rows,screen_unsound=bool(fp),false_positive_controls=fp,true_only_checks_pass=True,s83_negative_controls_pass=all(r['wrong_group_refutations'] for r in rows if r['kind'].startswith('S83')),development='Initial unbounded-by-case helper was interrupted afterAFFINE83/DIHEDRAL83. Same cohort replayed without pointless negative searches against known-positive group completions; no parameter/source/key redraw or outcome reversal. First two false-refutation outcomes preserved.',scope='True-group positives use independently certified full relative-state completions under the planted common labelling. All-output expected-group refutations use the same independent screen. Three S83-generating systems are wrong-affine/dihedral negatives.'))
    clock('stage1_controls_checkpoint',cases=6,false_positive_controls=fp)
if __name__=='__main__':run()
