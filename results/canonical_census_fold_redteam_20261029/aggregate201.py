import math
from independent import rank
REF={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293,'S2':66,'E8_primary':.227,'E8_exact':15/66}
MREF=[.06060606060606061,.5151515151515151,.010473108393564188,.4958886780518659]
STRUCT=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']
def aggregate(rows,step):
 n=len(rows);out={'n':n,'intervals':{},'structure':{},'counts':{}}
 for name,ref in REF.items():
  key='E8' if name.startswith('E8_') else name
  out['intervals'][name]=rank([r[key] for r in rows],ref)
 for i,ref in enumerate(MREF):out['intervals']['marginal_'+str(i)]=rank([r['marginals'][i] for r in rows],ref)
 for name in STRUCT:
  hits=sum(r['hits'][name] is True for r in rows); unknown=sum(r['hits'][name] is None for r in rows)
  out['structure'][name]={'hits':hits,'unknown':unknown,'required':math.ceil(.1*n),'pass':hits>=math.ceil(.1*n)}
 out['zero_doubles']=all(r['doubles']==0 for r in rows)
 J=all(out['intervals'][name]['contains'] for name in list(REF)[:6]+['S2']) and all(z['pass'] for z in out['structure'].values()) and out['zero_doubles']
 primary=J and out['intervals']['E8_primary']['contains']; v3=J and out['intervals']['E8_exact']['contains'];v5=primary and all(out['intervals']['marginal_'+str(i)]['contains'] for i in range(4))
 out.update(J=J,current_primary=primary,v3=v3,v5=v5)
 for r in rows:
  corner=r['b']>=110.904 and r['S2']<=66; triple=corner and r['C6']>=32.5091324
  current=triple and r['E8'] is not None and r['E8']<=.227
  old=(corner and r['E8'] is not None and r['E8']<=15/66) if step==134 else current
  shape=r['S2']>0 and r['D66']<=7.814727903251179
  for name,flag in [('corner',corner),('triple',triple),('current_onset',current),('old_onset',old),('shape',shape),('old_onset_shape',old and shape)]:out['counts'][name]=out['counts'].get(name,0)+bool(flag)
 return out
