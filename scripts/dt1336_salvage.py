"""Report the last retained checkpoint when a timed call cannot write its end.

This never resumes or alters search. Selection is by latest proposal count,
before answers are evaluated. Capped sampling counters remain unavailable.
"""
from dt1336_run import *
def salvage():
    assert not active();f=read(R/'FREEZE.json');actions=[];(G/'audit').mkdir(exist_ok=True)
    for plant in('en25','fi25'):
        for arm in('A','B','C'):
            gp=R/f'GRADE_{plant}_{arm}.json';old=read(gp)if gp.exists()else dict(rows=[]);seen={r['tag']for r in old['rows']}
            additions=[];seal=R/f'SEAL_{plant}_{arm}.json';receipts=read(seal)['receipts']if seal.exists()else[]
            for seed in f['seeds']:
                tag=f'{plant}_{seed}'
                if tag in seen:continue
                op=G/'outputs'/(tag+'_'+arm);cps=sorted(G.glob('outputs/'+tag+'_'+arm+'.cp*'),key=lambda p:int(p.name.split('.cp')[-1]))
                if not op.exists()and not cps:continue
                basis=op if op.exists()else cps[-1];basis_pin=pin(basis)
                if basis!=op:shutil.copyfile(basis,op)
                # Explicitly seal the count-selected candidate before grading.
                selected=dict(tag=tag,arm=arm,basis=basis_pin,selected=pin(op),rule='Latest emitted retained-best checkpoint; no answer-based selection; no search resumed.')
                dump('CAP_SEAL_'+tag+'_'+arm,selected)
                if arm!='C'and not Path(str(op)+'.stats').exists():write(str(op)+'.stats',dict(proposals=parse(op)['proposals'],first_certificate_proposal=None,levels=[],capped_counts_unavailable=True))
                receipt=next((r for r in receipts if r['tag']==tag+'_'+arm),dict(seconds=0,capped=True))
                receipt=dict(receipt,capped=True);row=grade(tag,arm,receipt)
                row.update(selected_from_checkpoint=basis_pin,actual_proposal_interval=[row['proposals'],f['proposals_per_call']],sampling_counters_available=arm=='C'or not row['exchange'].get('capped_counts_unavailable',False))
                additions.append(row);actions.append(selected)
            if additions:
                if gp.exists():shutil.copyfile(gp,G/'audit'/(gp.name+'.before_cap_reporting'))
                write(gp,dict(rows=old['rows']+additions,cap_reporting=True))
    dump('CAP_REPORTING',dict(actions=actions,search_unchanged=True));return actions
if __name__=='__main__':salvage()
