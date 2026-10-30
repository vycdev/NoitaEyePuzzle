"""Eight independent nine-body groups per arm/source; all rules in FREEZE.json."""
from model490 import *
import csv, math
from scipy.stats import binom
def rates(rows):
    occ=np.array([r['counts']['occ'] for r in rows]);risk=np.array([r['counts']['risk'] for r in rows]);first=np.array([r['counts']['first'] for r in rows]);pred=np.array([r['expected_occ'] for r in rows])
    rr={}
    for name,sl in [('early',slice(0,4)),('late',slice(4,8))]:
        den=risk[:,sl].sum();h=float(first[:,sl].sum()/den) if den else None
        rr[name]=dict(occupancy=float(occ[:,sl].sum()/(len(rows)*144)),expected=float(pred[:,sl].sum()/(len(rows)*144)),hits=int(occ[:,sl].sum()),opportunities=len(rows)*144,first_events=int(first[:,sl].sum()),risk=int(den),hazard=h)
    eh=rr['early']['hazard'];lh=rr['late']['hazard'];rr['H']=lh/eh if eh and lh is not None else None
    s2=occ[:,:32].sum(axis=1);rr['S2']=dict(rows=s2.tolist(),median=float(np.median(s2)),all_in_band=bool(np.all((s2>=45)&(s2<=95))),median_in_band=bool(45<=np.median(s2)<=95))
    return rr
def bootstrap(rows,B=20000):
    r=np.random.default_rng(490400000);en=[i for i,x in enumerate(rows) if x['language']=='en'];fi=[i for i,x in enumerate(rows) if x['language']=='fi'];assert len(en)==len(fi)==4
    idx=np.concatenate((r.choice(en,(B,4)),r.choice(fi,(B,4))),axis=1)
    occ=np.array([x['counts']['occ'] for x in rows]);risk=np.array([x['counts']['risk'] for x in rows]);first=np.array([x['counts']['first'] for x in rows]);o=occ[idx].sum(axis=1);rsk=risk[idx].sum(axis=1);fst=first[idx].sum(axis=1)
    def h(sl):
        n=fst[:,sl].sum(axis=1);d=rsk[:,sl].sum(axis=1);return np.divide(n,d,out=np.full(B,np.nan),where=d>0)
    e=h(slice(0,4));l=h(slice(4,8));H=np.divide(l,e,out=np.full(B,np.nan),where=e>0)
    def interval(x):
        valid=x[np.isfinite(x)];return dict(central975=np.quantile(valid,[.0125,.9875]).tolist() if len(valid) else None,undefined=int(B-len(valid)))
    return dict(replicates=B,method='Whole nine-body group resampling, independently within4EN/4FI strata; empirical central97.5 intervals',early_occupancy=interval(o[:,:4].sum(axis=1)/(8*144)),late_occupancy=interval(o[:,4:8].sum(axis=1)/(8*144)),H=interval(H))
def main():
    clock('stage3_pilot_start');freeze=read('FREEZE.json');assert read('EXACT_SUMMARY.json')['status']=='PASS'
    for p in freeze['code_pins']:assert pin(p['path'])==p,'Post-freeze code change'
    natur=read('NATURAL_K.json');keys=read('KEYS.json')['keys'];rows=[];audits=[]
    for law in ('k1','natural'):
        for g in range(8):
            lang='en' if g<4 else 'fi';A=27 if lang=='en' else 30;trial=490200000+(100 if law=='natural' else 0)+g;r=np.random.default_rng(trial)
            prob=np.array(natur['languages'][lang]['equal_book_mixture'])
            ks={d:(1 if law=='k1' else int(r.choice(np.arange(129),p=prob))) for d in SPLITS}
            pt,events=make_source(A,ks,trial+10000)
            source_file=GEN/f'{law}_{g}_source.json';source_file.write_text(json.dumps(dict(pt=pt,K=ks,events=sorted(events)))+'\n')
            for family in ('K0','WF11','COR38'):
                key=next(k for k in keys if k['language']==lang and k['family']==family)
                clock(f'pilot_{law}_{g}_{family}')
                expected=moment_joint(key,events).tolist();forecast=conditional_forecast(key,pt)
                forecast_file=GEN/f'{law}_{g}_{family}_forecast.json';forecast_file.write_text(json.dumps(dict(expected_occ=expected,conditional=forecast))+'\n');seal=pin(forecast_file)
                S,audit=encode_and_audit(key,pt);counts=measure(S)
                for name in ('occ','risk','first'):assert counts[name]==forecast[name],f'Exact conditional theory mismatch: {name}'
                assert counts['opportunities']==[36]*64
                packet_file=GEN/f'{law}_{g}_{family}_packet.json';packet_file.write_text(json.dumps(dict(S=S,pt=pt,key=key))+'\n')
                rows.append(dict(trial=trial,group=g,law=law,language=lang,family=family,K={str(d):k for d,k in ks.items()},events=sorted(events),counts=counts,expected_occ=expected,forecast_seal=seal,packet_pin=pin(packet_file)))
                audits.append(dict(trial=trial,law=law,family=family,**audit))
                save('PILOT_CHECKPOINT.json',dict(groups=len(rows),rows=rows))
    save('PILOT_ROWS.json',rows);save('PHYSICAL_AUDIT.json',dict(status='PASS',rows=audits,total_roundtrip_characters=sum(a['roundtrip_characters'] for a in audits),total_covariant_common_ticks=sum(a['covariant_common_ticks'] for a in audits),forecast_before_physical_generation=True))
    # All groups and exact conditional checks sealed before aggregate decisions.
    save('PILOT_SEAL.json',dict(rows=pin(OUT/'PILOT_ROWS.json'),physical=pin(OUT/'PHYSICAL_AUDIT.json'),source_laws=pin(OUT/'NATURAL_K.json'),freeze=pin(OUT/'FREEZE.json')))
    cells={};failures=[];m=66;alpha=.01;tol=math.sqrt(math.log(2*m/alpha)/(2*8))
    for family in ('K0','WF11','COR38'):
        for law in ('k1','natural'):
            rs=[x for x in rows if x['family']==family and x['law']==law];name=family+'_'+law;cell=rates(rs);cell['bootstrap']=bootstrap(rs)
            obs=np.array([x['counts']['occ'] for x in rs]);pre=np.array([x['expected_occ'] for x in rs]);diff=(obs[:,:8]/36-pre[:,:8]/36).mean(axis=0).tolist()
            diff+=[cell['early']['occupancy']-cell['early']['expected'],cell['late']['occupancy']-cell['late']['expected'],float((obs[:,:32]/1152-pre/1152).sum(axis=1).mean())]
            cell['moment_deviations']=diff;cell['moment_tolerance']=tol;cell['moment_pass']=all(abs(d)<=tol+1e-12 for d in diff)
            if not cell['moment_pass']:failures.append(name)
            cells[name]=cell
    save('PILOT_AGGREGATE.json',dict(cells=cells,probabilistic_theory_check=dict(status='PASS' if not failures else 'THEORY_WRONG',alpha_familywise=alpha,cells=m,independent_units=8,Hoeffding_two_sided_union_bound=tol,tests='Each of lags1..8, both4-lag bins, and32-lag occupancy in6 arm/source cells. Group dependence retained. Very conservative; exact conditional forecasts supply the sharp physical verification.',failed_cells=failures)))
    # Kill branches in the declared order; do not infer universal exclusions.
    powers={}
    for law in ('k1','natural'):
        c=cells['K0_'+law];p=float(binom.cdf(4,144,c['early']['expected']));ci=c['bootstrap']['early_occupancy']['central975']
        powers[law]=dict(predicted=c['early']['expected'],eye=4/144,binomial_proxy_lower_tail=p,binomial_pass=p<.025,whole_group_interval975=ci,bootstrap_pass=ci is not None and ci[0]>4/144,pass_gate=p<.025 and ci is not None and ci[0]>4/144)
    save('POWER.json',dict(primary='natural',cells=powers,warning='Exact binomial is a declared iid tick proxy, not an exact test of the dependent Eye group. Bootstrap quantifies the synthetic fixed-key source ensemble only; the Eye has one group and no population interval.'))
    candidate=cells['COR38_natural'];can=candidate['early']['occupancy']<=4/144 and candidate['late']['occupancy']<=11/144 and candidate['S2']['all_in_band']
    if failures:verdict='THEORY_WRONG'
    elif not powers['natural']['pass_gate']:verdict='UNPOWERED'
    elif can:verdict='MECHANISM_CAN'
    else:verdict='NO_FAMILY_VERDICT'
    save('VERDICT.json',dict(verdict=verdict,T1='PROVED',T2='PROVED criterion; COUNTEREXAMPLE to universal non-increasing hazard',T3='COUNTEREXAMPLE to positive mechanism-only floor; OPEN for natural-K/S2 universal question',k_star=None,k_star_reason='No identifiable universal k*: K=1 admits zero shared-return mechanisms. The natural-K/S2 universal optimization remains open.',candidate_criteria=dict(early=candidate['early']['occupancy']<=4/144,late=candidate['late']['occupancy']<=11/144,all8_S2=candidate['S2']['all_in_band'],median_S2=candidate['S2']['median_in_band']),source_required=False,impossible=False,universal_exclusion=False,readable_unknown_text=False,scope='Fresh48-group duration-only synthetic pilot; one fixed key per family/language, all9 bodies share that key. No Eye arrays, fit, unknown plaintext, recovery-gate credit, source-language inference or corner claim. If no positive witness qualifies, the finite experiment cannot authorize SOURCE_REQUIRED or IMPOSSIBLE.'))
    with (OUT/'PILOT_TABLE.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['family','law','group','language','lag1_4_hits','lag5_8_hits','S2','expected1_4','expected5_8'])
        for x in rows:w.writerow([x['family'],x['law'],x['group'],x['language'],sum(x['counts']['occ'][:4]),sum(x['counts']['occ'][4:8]),sum(x['counts']['occ'][:32]),sum(x['expected_occ'][:4]),sum(x['expected_occ'][4:8])])
    clock('stage3_checkpoint_'+verdict)
if __name__=='__main__':
    main()
