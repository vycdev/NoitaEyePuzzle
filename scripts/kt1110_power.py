"""Frozen synthetic power controls and1%price sample. Never opens Eye input."""
from kt1110_synthetic import *
from kt1110_catalogue import recipe,sample_ids,geometric

def families():
    cats=read(G/'edge_catalogue.json');out=[dict(name='A_'+name,models=[recipe(name)],count=1,kind='A') for name in ['TOPDECK','PORT7','PORT10','BANK1','BANK2']]
    for kind in ['shared','disjoint']:
        sub=[edges for edges in cats if (len(set(sum(edges,[])))==3)==(kind=='shared')]
        path=G/f'{kind}_edges.txt';path.write_text(''.join(' '.join(str(v) for edge in edges for v in edge)+'\n' for edges in sub))
        out.append(dict(name='B_'+kind,catalogue=sub,count=len(sub)*6806,kind='B',edge_file=pin(path)))
    return out

def main():
    clock('stage2_before');assert read(R/'CONTROLS1110.json')['status']=='PASS';init_null();native=Native();ff=families()
    plan=[]
    for fi,f in enumerate(ff):
        N=f['count'];S=math.ceil(N*.01);phase=random.Random(1110209000+fi).randrange(N)
        plan.append(dict(name=f['name'],members=N,sample_count=S,sample_phase=phase,sample_seed=1110209000+fi,arms=['P','U'],plant_seeds=[1110200000+fi*100+arm*10+i for arm in range(2) for i in range(2)],null_seeds=[1110210000+fi*100+arm*10+i for arm in range(2) for i in range(4)],geometry_seed=1110220000+fi))
    write(R/'PILOT_FREEZE1110.json',dict(before_any_pilot_plant=True,subfamilies=plan,rule='Every subfamily has exactlyceil(1%)systematic sample with frozen random phase. Price Uonly using common firstA_TOPDECK_Uplant. P is a specialization; forecast charges a factor2for both arms,5for Eye plus all4nulls,and1.5contingency. Per-arm power uses2freshmemberplants and4strict1084nulls from the two corresponding synthetic parents. No target input.',per_topology_price_cap_seconds=1800,subfamily_power='All2plants survive and >=3of4nulls die, independently per arm. No plant or null redraw based on checker output.',k4='Only activate if full a+b forecast<1800s, as frozen in KTIER1110.'))
    checkpoint('stage2 freeze power inputs and systematic one-percent price sample')
    records=[];parent_for_price=None
    for fi,(f,pl) in enumerate(zip(ff,plan)):
        rng=random.Random(pl['geometry_seed']);choices=[0,0] if f['kind']=='A' else [rng.randrange(f['count']) for _ in range(2)]
        byarm={}
        for ar,arm in enumerate(['P','U']):
            plants=[];nulls=[]
            for i in range(2):
                M=copy.deepcopy(f['models'][0]) if f['kind']=='A' else geometric(choices[i],f['catalogue'])
                M['arm']=arm;seed=1110200000+fi*100+ar*10+i;x=synthetic(M,seed);path=G/f'pilot/{f["name"]}_{arm}_plant{i}.json';write(path,x)
                a=native.check(M,x['ciphertext'],1);b=native.check(M,x['ciphertext']);ind=Domains(M,x['ciphertext']);ib=ind.solve()
                assert a['tier']==b['tier']==0 and ib['status']=='OPEN',(f['name'],arm,i,a,b,ib)
                plants.append(dict(seed=seed,geometry_id=choices[i],model=M,input=pin(path),tierA=a,tierB=b,independent=ib))
                if fi==0 and arm=='U' and i==0:parent_for_price=x['ciphertext'];write(G/'pilot/price_parent.json',dict(ciphertext=parent_for_price));(G/'pilot/price_parent.txt').write_text(packet_text(parent_for_price))
                for ni in range(2):
                    j=2*i+ni;ns=1110210000+fi*100+ar*10+j;null,cert=strict_null(x['ciphertext'],ns);npth=G/f'pilot/{f["name"]}_{arm}_null{j}.json';write(npth,dict(ciphertext=null,certificate=cert))
                    na=native.check(M,null,1);nb=native.check(M,null);ia=tier_a(M,null)
                    if not nb['tier']:
                        # Every OPEN claim receives an independent full fixed point.
                        ib=Domains(M,null).solve();assert ib['status']=='OPEN'
                    else:
                        ib=dict(status='DEAD',tier=na['tier'] or nb['tier'])
                        if na['tier']:assert ia['status']=='DEAD'
                        elif nb['tier']==4:
                            ua=tier_a(M,null);h=hall(ua['domains']) if ua['status']=='OPEN' else None
                            if h:ib['certificate']=h
                            else:assert Domains(M,null).solve()['status']=='DEAD'
                        else:assert Domains(M,null).solve()['status']=='DEAD'
                    nulls.append(dict(seed=ns,parent_index=i,input=pin(npth),tierA=na,tierB=nb,independent=ib,changes=cert['changes']))
            deaths=sum(bool(v['tierB']['tier']) for v in nulls);powered=all(v['tierB']['tier']==0 for v in plants) and deaths>=3
            byarm[arm]=dict(plants=plants,nulls=nulls,null_deaths=deaths,powered=powered)
        records.append(dict(name=f['name'],members=f['count'],arms=byarm))
        clock('stage2_power_subfamily',family=f['name'],power={a:dict(plants=2,null_deaths=byarm[a]['null_deaths'],powered=byarm[a]['powered']) for a in ['P','U']})
    write(R/'POWER1110.json',dict(status='COMPLETE',subfamilies=records,plant_count=28,null_count=56,Eye_read=False,interpretation='POWERED is rejection power conditional on the frozen synthetic source/key draws, not a significance claim or exact physical SAT of OPEN.'))
    checkpoint('stage2 synthetic power controls sealed and independently checked')
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/kt1110_pilot.cpp'),'-o',str(G/'pilot_native')],check=True)
    prices=[]
    for fi,(f,pl) in enumerate(zip(ff,plan)):
        clock('stage2_price_before',family=f['name'],sample=pl['sample_count'])
        out=G/f'pilot/price_{f["name"]}'
        if f['kind']=='A':
            M=f['models'][0];M['arm']='U';z=native.check(M,parent_for_price);x=dict(N=1,S=1,completed_to=1,seconds=z['seconds'],complete=True,counts=[int(z['tier']==t) for t in range(5)])
            write(out.with_suffix('.json'),x)
        else:
            subprocess.run([str(G/'pilot_native'),str(G/'pilot/price_parent.txt'),str(ROOT/f['edge_file']['path']),str(pl['sample_phase']),str(out.with_suffix('.bin')),str(out.with_suffix('.json')),'1800',str(pl['sample_count']),'0'],check=True)
            x=read(out.with_suffix('.json'))
        unit=x['seconds']/x['completed_to'];forecast=unit*f['count']*2*5*1.5
        row=dict(name=f['name'],**x,forecast_all_arms_and_four_nulls_seconds=forecast,unit_seconds=unit,artifact=pin(out.with_suffix('.json')))
        if f['kind']=='B':row['binary_results']=pin(out.with_suffix('.bin'))
        prices.append(row);write(R/'PRICE1110.json',dict(status='IN_PROGRESS' if fi<len(ff)-1 else 'COMPLETE',rows=prices,full_forecast_seconds=sum(v['forecast_all_arms_and_four_nulls_seconds'] for v in prices),workers=1,seconds_limit=3600,contingency=1.5,Eye_read=False))
        clock('stage2_price_after',family=f['name'],completed=x['completed_to'],sample=x['S'],seconds=x['seconds'],forecast=forecast)
        if not x['complete']:break
    full=sum(v['forecast_all_arms_and_four_nulls_seconds'] for v in prices)
    write(R/'K4_ACTIVATION1110.json',dict(activated=len(prices)==len(ff) and all(v['complete'] for v in prices) and full<1800,forecast_a_plus_b_seconds=full,threshold=1800,control_K4_pass=True,reason='Fulla+bprice exceeds30minutes' if full>=1800 else 'Price condition satisfied; Stage2K4pilot still required before Eye',Eye_read=False))
    if not all(v['complete'] for v in prices):
        write(R/'KTIER_POWER_VERDICT1110.json',dict(verdict='KTIER_PRICE_WALL',blocker='Frozen1%sample exceeded its1800second per-topology time cap; incomplete sample cannot qualify a whole subfamily for Eye access.',Eye_calls=0))
    clock('stage2_complete',full_forecast_seconds=full,all_samples_complete=all(v['complete'] for v in prices))
    checkpoint('stage2 complete synthetic power and one-worker price pilot')
if __name__=='__main__':main()
