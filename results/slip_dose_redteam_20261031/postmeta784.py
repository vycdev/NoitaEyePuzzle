print('784_POSTMETA_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables784 import *
def main():
    power=read(D/'POWER.json');points=[]
    for key in ['A/0.045','A/0.009','B/0.009','B/0.03','B/0.045']:
        x=power['planning'][key];order=ALABELS if key.startswith('A') else BLABELS
        points.append({'point':key,'reps':x['reps'],'branches':[{'label':lab,'count':x['labels_in_rule_order'][lab],'share':x['labels_in_rule_order'][lab]/x['reps']} for lab in order],'success':x['success']})
    write(D/'POWER_RULE_ORDER.json',{'status':'LATE_DESCRIPTIVE_FROM_FROZEN_PLANNING_COUNTS','points':points,'actual_control_preemption_power':0})
    rs=readrows('main')+readrows('forms');groups={};eye=[5,9,26,11,12,12,11,18,11,10,7]
    for a in sorted({r['id'] for r in rs}):
        for langcode in ['all','en','fi']:
            rr=[r for r in rs if r['id']==a and (langcode=='all' or r['language']==langcode)];cc=[r for r in rr if r['CMm5']];key=a+'/'+langcode
            if not cc:groups[key]={'n':0,'status':'NO_OBSERVED_CORNERS','no_zero_population_rate_claim':True};continue
            mat=np.asarray([r['gap_counts'] for r in cc]);allmean=np.asarray([r['gap_counts'] for r in rr]).mean(axis=0);cm=mat.mean(axis=0);stat={}
            for name,mean in [('all_cell_mean',allmean),('corner_mean',cm)]:
                chi=((mat-mean)**2/np.maximum(mean,.5)).sum(axis=1);target=float(((np.asarray(eye)-mean)**2/np.maximum(mean,.5)).sum());stat[name]={'Eye_value':target,'one_sided_upper':float((chi>=target).mean()),'midrank':mid(list(chi),target),'distribution':T.desc(list(map(float,chi)))}
            groups[key]={'n':len(cc),'raw_bins':[{'desc':T.desc([r['bins'][j] for r in cc]),'Eye_midrank':mid([r['bins'][j] for r in cc],v)} for j,v in enumerate([4,11,17,34,17])],'gaps':[{'gap':g,'desc':T.desc([r['gap_counts'][g-2] for r in cc]),'Eye_midrank':mid([r['gap_counts'][g-2] for r in cc],eye[g-2])} for g in range(2,13)],'Omega':{'desc':T.desc([r['Omega'] for r in cc]),'Eye_midrank':mid([r['Omega'] for r in cc],60/132),'two_sided':place([r['Omega'] for r in cc],60/132)},'GAPCHI':stat,'all_target_scalar_midranks':{f:mid([r[f] for r in cc if r.get(f) is not None],v) for f,v in (T.TARGET|T.FLOORS).items() if f in cc[0]},'B15':event(r['B15'] for r in cc),'whole_histogram_counts':dict(Counter(canonical(r['class_histogram']) for r in cc))}
    write(D/'WITHIN_CORNER_SUPPLEMENT.json',{'utc':utc(),'status':'LATE_DESCRIPTIVE','groups':groups,'closure_rank_caveat':'Closure scalars retain the frozen production cap/status; these are ranks of the recorded observer values, not uncensored cycle counts.'})
    ks=[read(D/f'KERNEL_PART{s}.json') for s in [0,1]];out={}
    for a in QS:
        blocksum=sum(k['blocks_per_q'][a] for k in ks);assert blocksum==256;c=Counter()
        for k in ks:c.update(k['cells'][a])
        cases=[]
        for mode in ['total','recent8']:
            nsum=0
            for buck in ['0','1-4','5-12','13+']:
                for tie in [0,1]:
                    base=mode+'/'+buck+'/'+str(tie)+'/';n=c[base+'n'];ret=c[base+'returns'];nsum+=n;cases.append({'mode':mode,'d':buck,'plaintext_tied':bool(tie),'opportunities':n,'returns':ret,'rate':ret/n if n else None,'status':'OBSERVED' if n else 'EMPTY_STRATUM'})
            assert nsum==256*36*16,(a,mode,nsum)
        out[a]={'balanced_blocks':blocksum,'opportunities_per_mode':256*36*16,'cases':cases}
    write(D/'TIED_BIN4_KERNEL.json',{'utc':utc(),'status':'LATE_DESCRIPTIVE','cells':out,'scope':'Lag17..32 inclusive, total differing plaintext clocks from fork through preceding clock, and preceding8 clocks. Pairwise counts are descriptive; no independent-pair uncertainty claim.'})
    source=ROOT/'notes/SLIP_DOSE_REDTEAM_20261031.md';text=source.read_text();addition='\nAdditional complete descriptive receipts: [within-corner gap/bin/Omega/GAPCHI and all target ranks](../results/slip_dose_redteam_20261031/WITHIN_CORNER_SUPPLEMENT.json), [every planning branch share in frozen rule order](../results/slip_dose_redteam_20261031/POWER_RULE_ORDER.json), and [balanced256-block bin4 tied-return kernels for all q](../results/slip_dose_redteam_20261031/TIED_BIN4_KERNEL.json). These late tables select nothing and change no formal label.\n'
    anchor='## Unbuilt ideas, ranked by cheapness × subjective plausibility'
    if 'Additional complete descriptive receipts:' not in text:text=text.replace(anchor,addition+'\n'+anchor)
    source.write_text(text);checkpoint('postmeta',corner_groups=len(groups),kernels=len(out))
if __name__=='__main__':main()
