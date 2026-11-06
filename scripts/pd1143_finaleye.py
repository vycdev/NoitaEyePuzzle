"""Consolidated freeze and one Eye import for earned1143 puzzle routes."""
from pd1143_common import *
import pd1143_eye as old
import pd1143_drive_campaign as drive
import pd1143_drive_models as dm
import pd1143_drive_core as dc
from pd1143_power_solver import solve_power,shortest_death_power

def design(route):
    module=old if route['family']=='DEFERRED' else dm
    return module,next(d for d in module.DESIGNS if d['id']==route['design'])

def freeze():
    clock('stage5_FREEZE1143_before');routes=[];cal=[]
    for family,pfile,gfile in [('DEFERRED','POWER1143.json','OWNER_GATE1143.json'),('DRIVE','POWER_DRIVE1143.json','OWNER_GATE_DRIVE1143.json')]:
        power=read(R/pfile)['rows'];gates={r['design']:r for r in read(R/gfile)['rows']}
        for p in power:
            gate=gates.get(p['design']);decoded=gate is not None and gate['verdict']=='GATE_PASS'
            exclusion=all(x['status']=='SAT' for x in p['plants']) and sum(x['status']=='UNSAT' for x in p['nulls'])>=2 and p['Hstar'] is not None
            if not decoded and not exclusion:continue
            H=1027 if decoded else p['Hstar'];assert 0<H<=1027
            route=dict(family=family,design=p['design'],route='GATED_DECODE' if decoded else 'EXACT_HORIZON_LEGALITY',Hstar=H,pilot_verdict=p['verdict'],owner_gate=gate['verdict'] if gate else 'NOT_FULL_POWERED',gate_failed_fallback=bool(gate and not decoded),exclusion_predicate=exclusion)
            module,d=design(route);iid=[];conditioned=[];seeds=[]
            clock('stage5_calibration_before',design=d['id'],Hstar=H)
            for i in range(64):
                seed=1143280000+1000*d['index']+i;seeds.append(seed)
                for cond,dest in [(False,iid),(True,conditioned)]:
                    ct=old.prefix(old.random_packet(seed,cond),H);tick=time.monotonic();o=(module.solve(d,ct) if family=='DEFERRED' else solve_power(d,ct,seconds=1));dest.append(dict(status=o['status'],seconds=time.monotonic()-tick))
            def counts(rows):return dict(collections.Counter(x['status'] for x in rows))
            def bounds(rows):
                c=counts(rows);return [c.get('SAT',0)/64,(c.get('SAT',0)+sum(v for k,v in c.items() if k not in ['SAT','UNSAT']))/64]
            cal.append(dict(design=d['id'],family=family,Hstar=H,seeds=seeds,iid_counts=counts(iid),conditioned_counts=counts(conditioned),iid_SAT_rate_bounds=bounds(iid),conditioned_SAT_rate_bounds=bounds(conditioned),iid=iid,conditioned=conditioned,conditional_law='Sequential known fork prefixes and E1/W1first49mask only; no claim of uniform conditional sampling. WALL is separate from SAT/UNSAT.'))
            routes.append(route)
    write(R/'HORIZON_CALIBRATION1143.json',dict(rows=cal,status='FROZEN_SYNTHETIC_BEFORE_EYE',trials_per_law=64,new_P_calibration_solver_cap_seconds=1,unknown_means_unresolved_truth_not_SAT_or_UNSAT=True,Eye_reads=0))
    write(R/'FREEZE1143.json',dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',routes=routes,power=[pin(R/x) for x in ['POWER1143.json','POWER_DRIVE1143.json']],gates=[pin(R/x) for x in ['OWNER_GATE1143.json','OWNER_GATE_DRIVE1143.json']],calibration=pin(R/'HORIZON_CALIBRATION1143.json'),source='Exactly data/derived/messages.json once, drop published opener per933;9bodies1027cells',framed_packet_sha256=old.PACKET_SHA,Eye_null_seeds=list(range(1143300000,1143300004)),Eye_compute_cap_seconds=2400,call_cap_seconds=10,core_call_cap_seconds=10,new_P_random_calibration_cap_seconds=1,runtime=[pin(ROOT/'scripts'/n) for n in ['pd1143_common.py','pd1143_models.py','pd1143_source.py','pd1143_nulls.py','pd1143_consumer.py','pd1143_campaign.py','pd1143_readability.py','pd1143_drive_models.py','pd1143_drive_source.py','pd1143_drive_nulls.py','pd1143_drive_consumer.py','pd1143_drive_campaign.py','pd1143_drive_core.py','pd1143_power_solver.py','pd1143_finaleye.py']],owner_rule_sha256=read(R/'PINS1143.json')['owner_rule_sha256'],prediction='Unexamined legal-key existence at earned frozen horizons/fullpacket. No Eye payload has been read or reconstructed in this step. Published933framing, forks, mask, shifted copies, flatness and nodoubles already exposed; no heldout Eye claim.',routes_rule='A passed fresh owner gate earns one1027decode; otherwise only a previously settled exclusion-power horizon. Failed gates remain failed, WALLs not queried. SAT on an exclusion route is only a lead with its synthetic rates.',certificates='Deferred: exhaustive83offset sparse domain core and literal deletion witnesses. Drive: sparse exact physical CP model, omitted glyphs/source existential; deletionminimal core and literal complete-key witnesses. Any unresolved certificate earns no checked exclusion.',no_fit='No changes to bank, key prior, phase, source, horizon, score, solver, budget or route after this push. A27v3 report only on gated legal text.'))
    checkpoint('stage5 FREEZE1143 consolidated routes and synthetic rates before one Eye import')

def import_once():
    old.import_once()
    clock('stage5_Eye_null_seed_replay_before')
    seal=read(R/'EYE_INPUT_SEAL1143.json');parent=read(ROOT/seal['packet']['path'])['ciphertext'];rows=[]
    for r in seal['nulls']:
        child,cert=old.strict_null(old.DESIGNS[0],parent,r['seed'])
        p=G/f'outputs/Eye_null_seed_replay_{r["case"]}.json';c=G/f'outputs/Eye_null_seed_replay_cert_{r["case"]}.json';write(p,dict(ciphertext=child));write(c,cert)
        assert pin(p)['sha256']==r['input']['sha256'] and pin(c)['sha256']==r['certificate']['sha256']
        rows.append(dict(case=r['case'],seed=r['seed'],input=pin(p),certificate=pin(c)))
    write(R/'EYE_NULL_SEED_REPLAY1143.json',dict(status='PASS',rows=rows,original_raw_reads_added=0,stage='Stage5 only, beforeStage6'))
    checkpoint('stage5 strict Eye-parent null seed replay within the allowed Eye stage')

def run():
    clock('stage5_frozen_calls_before');old.frozen(R/'FREEZE1143.json');old.frozen(R/'EYE_INPUT_SEAL1143.json');inp=read(R/'EYE_INPUT_SEAL1143.json');tick=time.monotonic();rows=[];remaining=[];minimal=[]
    for route in read(R/'FREEZE1143.json')['routes']:
        module,d=design(route);calls=[]
        for kind,case,path in [('Eye',None,ROOT/inp['packet']['path'])]+[('null',n['case'],ROOT/n['input']['path']) for n in inp['nulls']]:
            if time.monotonic()-tick>=2400:remaining.append(dict(**route,kind=kind,case=case));continue
            ct=old.prefix(read(path)['ciphertext'],route['Hstar']);ip=G/f'inputs/final_{d["id"]}_{kind}{case}.json';op=G/f'outputs/final_{d["id"]}_{kind}{case}.json';write(ip,dict(ciphertext=ct))
            c=(old.call if route['family']=='DEFERRED' else drive.call)(d,ip,op);o=read(op);rec=dict(kind=kind,case=case,call=c)
            if o['status']=='UNSAT':
                cert=module.core(d,ct) if route['family']=='DEFERRED' else dc.core(d,ct,deadline=tick+2400)
                cp=G/f'outputs/final_{d["id"]}_{kind}{case}_core.json';write(cp,cert)
                if cert['status']=='CHECKED_DELETION_MINIMAL':
                    check=old.check_core(d,ct,cert) if route['family']=='DEFERRED' or cert.get('direct_opening_core') else dict(core_size=cert['core_size'],all_deletion_keys_literal_checked=True,sparse_omissions_existential=True)
                    rec.update(core=pin(cp),core_check=check,first_death=(module.shortest_death(d,ct) if route['family']=='DEFERRED' else shortest_death_power(d,ct)),certified=True)
                    rec['core_prefix_upper_bound']=max(sum(map(len,ct[:a['body']]))+a['clock']+1 for a in cert['atoms'])
                    minimal.append(dict(design=d['id'],kind=kind,case=case,family=route['family'],atoms=cert['atoms'],check=check,certificate=pin(cp)))
                else:rec.update(core=pin(cp),certified=False,certificate_status=cert['status']);remaining.append(dict(**route,kind=kind,case=case,reason='UNSAT certificate wall; no checked-exclusion credit'))
            elif o['status']=='SAT':
                assert module.literal(d,o['key'],o['plaintext'])==ct;rec.update(literal_reencrypts=True,key_count=o.get('key_count'))
            else:remaining.append(dict(**route,kind=kind,case=case,reason='Frozen solver wall; no negative credit'))
            calls.append(rec);print('PHASEDRIVE_EYE',d['id'],kind,case,c['status'],flush=True)
        rows.append(dict(**route,calls=calls))
    write(R/'MINIMAL_CORES1143.json',dict(rows=minimal))
    write(R/'EYE_OUTPUT_SEAL1143.json',dict(rows=rows,seconds=time.monotonic()-tick,all_outputs_sealed_before_readout=True,parent_calls=sum(c['kind']=='Eye' for r in rows for c in r['calls']),null_calls=sum(c['kind']=='null' for r in rows for c in r['calls'])))
    if remaining:write(R/'REQUEST_DRAFT_1143_READY.json',dict(remaining=remaining,no_negative_credit=True,reason='Named frozen call/certificate wall or2400secondStage5cap'))
    checkpoint('stage5 seal frozen Eye outputs and checked whole-key-space minimal cores')

def grade():
    from pd1143_readability import features,independent_features
    clock('stage5_readout_before');old.frozen(R/'EYE_OUTPUT_SEAL1143.json');rates={r['design']:r for r in read(R/'HORIZON_CALIBRATION1143.json')['rows']};rows=[];readable=[]
    for r in read(R/'EYE_OUTPUT_SEAL1143.json')['rows']:
        parents=[c for c in r['calls'] if c['kind']=='Eye']
        if not parents:continue
        p=parents[0];status=p['call']['status'];verdict='EXACT_EXCLUSION' if status=='UNSAT' and p.get('certified') else 'UNSAT_CERTIFICATE_WALL' if status=='UNSAT' else 'SAT_LEAD_ONLY' if status=='SAT' and r['route']!='GATED_DECODE' else 'LEGAL_GATED_TEXT' if status=='SAT' else 'WALL'
        row=dict(design=r['design'],family=r['family'],route=r['route'],Hstar=r['Hstar'],pilot_verdict=r['pilot_verdict'],owner_gate=r['owner_gate'],status=status,verdict=verdict,core=p.get('core'),core_check=p.get('core_check'),first_death=p.get('first_death'),core_prefix_upper_bound=p.get('core_prefix_upper_bound'),iid_random_counts=rates[r['design']]['iid_counts'],conditioned_random_counts=rates[r['design']]['conditioned_counts'],iid_SAT_rate_bounds=rates[r['design']]['iid_SAT_rate_bounds'],conditioned_SAT_rate_bounds=rates[r['design']]['conditioned_SAT_rate_bounds'],random_trials=64,null_statuses=[c['call']['status'] for c in r['calls'] if c['kind']=='null'],readable=False)
        if status=='SAT' and r['route']=='GATED_DECODE':
            o=read(ROOT/p['call']['output']['path']);a=features(o['plaintext']);b=independent_features(o['plaintext']);assert all(abs(a[k]-b[k])<1e-7 for k in a)
            text=[''.join(ABC[v] for v in x) for x in o['plaintext']];row.update(A27_v3=a,readable=a['accepted_v3'],plaintext=text);print('FROZEN_GATED_TEXT',r['design'],text,flush=True)
            if row['readable']:readable.append(row)
        rows.append(row)
    write(R/'EYE_VERDICTS1143.json',dict(rows=rows,readable_text=bool(readable),original_imports=1,gated_routes=sum(r['route']=='GATED_DECODE' for r in rows),exclusion_routes=sum(r['route']=='EXACT_HORIZON_LEGALITY' for r in rows),scope='Frozen complete named puzzle rules only. No new independent cipher SIGNAL, no Tier2 promotion from emptiness, no general mechanism exclusion. Strict parent nulls preserve exposed facts and are not independent falsepositive calibration.'))
    if readable:
        (ROOT/'notes/PHASEDRIVE_20261106.md').write_text('READABLE TEXT APPEARED under '+readable[0]['design']+'\n\n'+'\n\n'.join(readable[0]['plaintext'])+'\n')
    clock('stage5_complete',verdicts=dict(collections.Counter(r['verdict'] for r in rows)),readable=bool(readable))
    checkpoint('stage5 final earned Eye verdicts and report-only gated readout')

if __name__=='__main__':globals()[sys.argv[1]]()
