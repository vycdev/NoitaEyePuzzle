"""Predeclared spare-time synthetic controls; no further Eye recovery calls."""
from pw1176_common import *
def main():
 clock('stage4_extended_controls_start');cfg=read(R/'W_MODEL1176.json');end=START+dt.timedelta(seconds=10800);rows=[];stop='DECLARED_MENU_COMPLETE'
 for i in range(192):
  if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<320:stop='FROZEN_3H_EXTENSION_BOUNDARY_LEAVES_CLOSEOUT';break
  kind='iid' if i%3!=2 else 'opening_conditioned';j=2*(i//3)+i%3 if kind=='iid' else i//3;seed=(1176601000 if kind=='iid' else 1176602000)+j;ct=random_packet(seed,kind=='opening_conditioned');rr=call(dict(config=cfg,name=cfg['base'],ct=ct,first_death=True),300,f'w_extra_{i:03d}_{kind}',True);rows.append(dict(case=i,kind=kind,seed=seed,result=rr));write(R/'W_EXTENDED1176.json',dict(rows=rows,stop='RUNNING',predeclared_maximum=192,no_new_Eye_calls=True))
 summary={}
 for kind in ('iid','opening_conditioned'):
  vals=sorted(r['result']['first_death_cell'] for r in rows if r['kind']==kind and r['result']['first_death_cell'] is not None);n=len(vals);summary[kind]=dict(exact=n,attempted=sum(r['kind']==kind for r in rows),min=vals[0] if n else None,median=(vals[(n-1)//2]+vals[n//2])/2 if n else None,max=vals[-1] if n else None,survive_250=sum(v>250 for v in vals))
 write(R/'W_EXTENDED1176.json',dict(rows=rows,stop=stop,predeclared_maximum=192,no_new_Eye_calls=True,summary=summary,scope='Synthetic same-final-family diagnostics only; fixed24/12control labels and Eye ranks are not reselected or regraded.'));clock('stage4_extended_controls_complete',summary=summary,stop=stop);checkpoint('stage4 extended frozen synthetic survival controls')
if __name__=='__main__':main()
