"""Prespecified KL crib ladder, retaining the frozen1088 latent SMT backend."""
from bf1092_common import *
from bf1092_calls import call
from bf1092_pilot import grade,ANATOMY
from bf1092_run import verify
def main():
    clock('stage3_before');full=read(R/'FULLTEXT1092.json');assert full['passed']
    freeze=read(R/'BANKFIRST1092.json');plants=read(R/'FRESH_PLANTS1092.json')['plants'];selected=full['recovered_plants'];rows=[];reached=[]
    write(R/'LADDER_PLAN1092.json',dict(before_any_latent_call=True,freeze=pin(R/'BANKFIRST1092.json'),plants=selected,rungs=freeze['ladder'],
      backend='The frozen1088 architecture uses native graph propagation for full supplied text and guarded-transport SMT for latent text. BANKFIRST changes the native full-text order. The already-frozen owned SMT copy retains its original search; no unvalidated partial-text native model is substituted.',
      wrong_crib='Plant with lowest recovered index uses same-rung literal prefix from the next fresh book; all target ciphertext, passages, origin and affine prior retained.',no_language_prior=True))
    for rung in freeze['ladder']['rungs']:
        reached.append(rung);rungrows=[]
        for i in selected:
            assert clock('stage3_before_call',rung=rung,plant=i)<185*60-480
            row=plants[i];base=read(ROOT/row['input']['path']);true=base['crib'];p=copy.deepcopy(base)
            p['affine_prior']=True;p['cube']=dict(origin=row['true_origin'],path=[],depth=0);p['crib']=[[-1]*n for n in L]
            for b,n in enumerate(freeze['ladder']['lengths'][rung]):p['crib'][b][:n]=true[b][:n]
            name=f'{rung}_plant{i}';z,s=call(p,name,450,'ladder');r=grade(p,z,s,ROOT/row['answer']['path']);r.update(rung=rung,plant=i,wrong_crib=False);rows.append(r);rungrows.append(r)
            write(R/'LADDER_CHECKPOINT1092.json',dict(rows=rows));clock('stage3_call_checkpoint',name=name,status=r['status'],seconds=r['seconds'])
        i=selected[0];row=plants[i];other=plants[(i+1)%4];p=read(ROOT/row['input']['path']);false=read(ROOT/other['input']['path'])['crib']
        p['affine_prior']=True;p['cube']=dict(origin=row['true_origin'],path=[],depth=0);p['crib']=[[-1]*n for n in L]
        for b,n in enumerate(freeze['ladder']['lengths'][rung]):p['crib'][b][:n]=false[b][:n]
        assert clock('stage3_before_wrong_crib',rung=rung)<185*60-480
        name=f'{rung}_wrong_crib';z,s=call(p,name,450,'ladder');r=dict(name=name,rung=rung,plant=i,wrong_crib=True,status=z['status'],seconds=s['seconds'],call=s,reencryption=False,anatomy={k:z[k] for k in ANATOMY if k in z})
        if z['status']=='SAT':verify(p,z['key'],z['plaintext']);r['reencryption']=True;r['status']='WRONG_CRIB_VALID_KEY'
        rows.append(r);write(R/'LADDER_CHECKPOINT1092.json',dict(rows=rows));clock('stage3_rung_checkpoint',rung=rung,recoveries=sum(r['status']=='RECOVERED' for r in rungrows),wrong_crib=r['status'])
        assert z['status']!='SAT','WRONG_CRIB_RETURNED_VALID_KEY'
        if not any(r['status']=='RECOVERED' for r in rungrows):break
    recoveries={rung:sum(r['rung']==rung and not r['wrong_crib'] and r['status']=='RECOVERED' for r in rows) for rung in reached}
    write(R/'LADDER1092.json',dict(rows=rows,reached=reached,recoveries=recoveries,lowest_recovering_rung=next((r for r in reversed(reached) if recoveries[r]),'FULLTEXT'),
       owner_gate_credit=0,opening_only_authorized=recoveries.get('P1',0)>=3))
    clock('stage3_checkpoint',recoveries=recoveries)
if __name__=='__main__':main()
