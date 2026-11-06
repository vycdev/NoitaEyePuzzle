"""Freeze a deterministic priced subset, independently audited before Eye access."""
from kt1110_power import families
from kt1110_synthetic import *
from kt1110_catalogue import geometric

def pushed(p):
    data=subprocess.check_output(['git','show','origin/main:'+str(Path(p).relative_to(ROOT))]);assert hashlib.sha256(data).hexdigest()==sha(p)
def main():
    clock('stage3_freeze_before')
    assert read(R/'CONTROLS1110.json')['status']=='PASS' and read(R/'CORE_REPLAY1110.json')['status']=='PASS'
    assert read(R/'PRE_EYE1110.json')['status']=='PASS'
    power=read(R/'POWER1110.json');price=read(R/'PRICE_FINAL1110.json' if (R/'PRICE_FINAL1110.json').exists() else R/'PRICE1110.json');ff=families();pmap={v['name']:v for v in power['subfamilies']};cost={v['name']:v for v in price['rows']}
    # Price the mandatory independent fixed-point audits on already exposed synthetic controls.
    py_times=[]
    for K in [2,3]:
        x=read(G/f'controls/full_K{K}_0.json');before=time.perf_counter();z=Domains(x['model'],x['ciphertext']).solve();elapsed=time.perf_counter()-before;assert z['status']=='OPEN';py_times.append(elapsed)
    independent_unit=max(py_times)*1.5
    # Native price alone does not cover the mandated every-OPEN independent audit.
    # The subset rule uses timing only, no legality output, names, words or Eye cells.
    powered=[];draft=[];selected=[];uid=0;budget=2400.0
    qualified=[f for f in ff if f['name'] in cost and cost[f['name']]['complete'] and any(pmap[f['name']]['arms'][a]['powered'] for a in ['P','U'])]
    big=[f for f in qualified if f['kind']=='B'];share=budget/max(1,len(big))
    for f in ff:
        if f['name'] not in cost or not cost[f['name']]['complete']:
            draft.append(dict(name=f['name'],reason='Incomplete frozen1%price sample; no Eye permission',members=f['count']));continue
        arms=[a for a in ['P','U'] if pmap[f['name']]['arms'][a]['powered']]
        if not arms:continue
        if f['kind']=='A':chosen=[0];count=1;forecast=cost[f['name']]['unit_seconds']*5*len(arms)*1.5+5*len(arms)*independent_unit
        else:
            per=5*len(arms)*(cost[f['name']]['unit_seconds']*1.5+independent_unit)
            count=min(f['count'],max(1,int(share/per)))
            # Catalogue-wide systematic positions; deterministic bank/edge coverage.
            # This is the r=0fallback of the earlier equal-bank-stratum rule:
            # when one bank per every edge cannot fit, spread the edge strata too.
            chosen=[(j*f['count'])//count for j in range(count)];forecast=count*per
        for idx in chosen:
            M=copy.deepcopy(f['models'][0]) if f['kind']=='A' else geometric(idx,f['catalogue'])
            for arm in arms:
                M['arm']=arm;selected.append(dict(uid=uid,subfamily=f['name'],geometry_id=idx,model=copy.deepcopy(M)));uid+=1
        powered.append(dict(name=f['name'],arms=arms,full_members=f['count'],selected_geometries=count,selected_arm_calls=count*len(arms),forecast_seconds=forecast))
        if count<f['count']:draft.append(dict(name=f['name'],reason='Full native+independent-audit forecast exceeds60minutes on1worker',remaining_geometries=f['count']-count,selected_rule='floor(j*N/count), j=0..count-1; all members of the selected powered arms, fixed before Eye input.',full_forecast_seconds=f['count']*(forecast/count)))
    assert selected,'No priced powered member; Eye access stays closed'
    write(G/'sweep_members.json',selected);(G/'sweep_members.txt').write_text(''.join(member_line(v['uid'],v['model']) for v in selected))
    write(R/'REQUEST_DRAFT_1110_LEGALITY.json',dict(status='DRAFT_ONLY_NOT_SUBMITTED',remainders=draft,scope='Remaining exact necessary-legality calls; no gate or decoding permission.'))
    write(R/'FREEZE1110.json',dict(status='FROZEN_BEFORE_RAW_EYE_ACCESS',powered_subfamilies=powered,members=pin(G/'sweep_members.json'),native_member_file=pin(G/'sweep_members.txt'),arm_calls=len(selected),subset_rule='Timing-only sample. Reserve2400sfor allEye+4nullcalls plus every-OPEN independent fullfixedpoint audits. Equal budget per qualified broad topology. Per-call cost=5*powered_arm_count*(1.5native_sample_mean+1.5max_independent_fullplant_time). Count=floor(share/cost). If a complete bank stratum per edge cannot fit, uniformly spread countedge/bankranks by floor(j*N/count). No legality results or Eye values choose the subset.',independent_fullplant_seconds=py_times,independent_unit_seconds=independent_unit,forecast_seconds=sum(v['forecast_seconds'] for v in powered),native=[pin(G/'native'),pin(G/'native.dylib'),pin(ROOT/'scripts/kt1110_native.cpp')],independent=pin(ROOT/'scripts/kt1110_independent.py'),adapter=pin(ROOT/'scripts/kt1110_sweep.py'),null_adapter=pin(ROOT/'scripts/kt1110_synthetic.py'),null_rule=pin(ROOT/'scripts/m86_1084_nulls.py'),raw_source='data/derived/messages.json',raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',packet_sha256=read(R/'PINS_CORRECTION1110.json')['effective_value'],prediction='All selected powered members are tested for exact necessary legality; DEAD/OPEN/UNKNOWN reported. Prior all-nine information includes933forks/mask/no-doubles,1104/1107cores and family comparisons. This is not a held-out ninth-message test.',null_policy='All4parentnulls run on every selected member, enabling direct whole-subset comparisons. Independently check every OPEN on every packet, not only EyeOPEN.',null_seeds=[1110300000+i for i in range(4)],certificate_seed=1110301000,certificate_sample=1000,certificate_policy='Sample up to1000 distinctEye-deathcertificates; if fewer exist supplement distinctmember/nullpacketdeaths to reach1000whereavailable. AllOPEN independentlychecked.',OPEN_rule='Every OPEN independently checked on Eye and all4parentnulls. OnlyOPENwith>=3nullDEADmayreach60scensusprice andfreshmember-hiddenowner gate; at most2.',owner_gate=read(R/'PINS1110.json')['owner_gate_sha256'],permission='This committed and pushed freeze plus completed controls/power/price permits exactly one fresh raw legality packet read; no Eye recovery selection yet.'))
    clock('stage3_freeze_complete',selected_arm_calls=len(selected),forecast=sum(v['forecast_seconds'] for v in powered));checkpoint('stage3 committed powered subset and Eye legality freeze')
if __name__=='__main__':main()
