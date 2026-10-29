from rebuild import TH

def old_lag(r):
 return {'S2':r['S2'],'E8':r['E8'],'lag_counts':r['lag_counts'],'opportunities':r['lag_opportunities'],'bins':r['counts'],'bin_opportunities':r['opportunities'],**{k:r[k] for k in ('D66','F_early','F_late','log_rate_slope','R_early_over_R_flat','Lmax','N4','N8','RF','run13','returns64')}}

def project(r):
 keys=['flatness','b','bc','T_b','T_bc','EW_b','doubles','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','id','trial','language','book','C6']
 z={k:r[k] for k in keys};z.update(old_lag(r));z.update(control=False,stage='pilot',dropped=old_lag(r['dropped']))
 hits={k:(None if k=='closures' and r['closure_status']=='UNKNOWN' and r[k]<v else r[k]>=v) for k,v in TH.items()};hits['triangle_agreements']=hits['triangle_agreements'] and r['triangle_failures']==0
 z['hits']=hits;z['joint']=False if False in hits.values() else None if None in hits.values() else True
 z['corner']=r['b']>=110.904 and r['S2']<=66;z['triple']=z['corner'] and r['C6']>=32.5091324;z['onset_corner']=z['triple'] and r['S2']>0 and sum(r['counts'][:2])*1000<=227*r['S2'];z['onset_exact']=z['triple'] and r['E8'] is not None and r['E8']<=15/66
 return z
