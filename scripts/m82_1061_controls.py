"""Complete reduced forward sets, three semantic faults, full truths and costs."""
from m82_1061_source import *
import m82_1061_oracle as oracle
def two_worker_price(model,cipher,label,expected):
    packet=str(len(cipher))+'\n'+'\n'.join(str(len(row))+' '+' '.join(map(str,row)) for row in cipher)+'\n'
    jobs=[];tick=time.monotonic()
    for shard in range(2):
        cmd=[str(G/'engine'),str(DECKS.index(model)),'83','27','0',str(shard),'2']
        jobs.append((cmd,subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)))
    # Both own children run concurrently; communicate supplies only small packets.
    for _,job in jobs:job.stdin.write(packet);job.stdin.close();job.stdin=None
    outputs=[]
    for shard,(cmd,job) in enumerate(jobs):
        stdout,stderr=job.communicate(timeout=60);assert job.returncode==0,stderr
        out=G/f'outputs/price_{label}_{shard}.json';out.write_text(stdout)
        outputs.append(dict(command=cmd,output=pin(out),data=json.loads(stdout)))
    elapsed=time.monotonic()-tick;merged=sorted(k for o in outputs for k in o['data']['keys'])
    assert merged==expected and sum(o['data']['starts'] for o in outputs)==canonical_domain(model)
    with (R/'EXTRA_MACHINE1061.jsonl').open('a') as f:f.write(json.dumps(dict(label=label,seconds=elapsed,reason='Second simultaneous numerical worker; elapsed already charged once by wall time.'))+'\n')
    return dict(two_worker_wall_seconds=elapsed,charged_machine_seconds=2*elapsed,whole_domain=canonical_domain(model),
      keys=len(merged),shards=[{k:v for k,v in o.items() if k!='data'} for o in outputs],
      forecast_parent_plus4nulls_seconds=10*elapsed+5,forecast_rule='Twice measured five-call time plus5seconds setup; heuristic forecast,not a worst-case bound.')
def main():
    clock('stage2_controls_start')
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/m82_1061_engine.cpp'),'-o',str(G/'engine')],check=True)
    reduced=[];faults=[];truths=[];prices=[];development=[]
    for m,model in enumerate(read(R/'SELECTION1061.json')['kept']):
        clock('stage2_before_model_controls',model=model)
        fixtures=[]
        small=list(canonical_keys(model,17,5))
        for i in range(12):
            rng=random.Random(1061200000+100*m+i);key=list(rng.choice(small))
            plain=[[rng.randrange(5) for _ in range(length)] for length in (3,2)]
            cipher=oracle.replay(model,key,plain,17,5)
            if i%3==2:cipher[-1][-1]=(cipher[-1][-1]+1)%17
            expected,witnesses=oracle.forward_set(model,cipher)
            tag='tiny2' if model=='FOLD4' else 'tiny'
            out,call=solve(model,cipher,f'{tag}_{model}_{i}',17,5)
            assert out['keys']==expected and out['witnesses']==witnesses,('REDUCED_COMPLETE_SET_MISMATCH',model,i)
            fixtures.append((cipher,expected,witnesses));reduced.append(dict(model=model,case=i,whole_keys=len(small),keys=len(expected),call=call))
        for fault,name in [(1,'wrong order of turn and letter move'),(2,'missing body reset'),(3,'ignored final observed label')]:
            caught=None
            for i,(cipher,expected,witnesses) in enumerate(fixtures):
                tag='fault2' if model=='FOLD4' else 'fault'
                out,call=solve(model,cipher,f'{tag}_{model}_{fault}_{i}',17,5,fault)
                if out['keys']!=expected or out['witnesses']!=witnesses:
                    caught=dict(model=model,fault=fault,name=name,case=i,expected_keys=len(expected),mutant_keys=len(out['keys']),caught=True,call=call);break
            assert caught,('UNCAUGHT_FAULT',model,fault)
            faults.append(caught)
        whole=list(canonical_keys(model));sample_cipher=None
        for i in range(4):
            rng=random.Random(1061210000+100*m+i);key=list(rng.choice(whole))
            text,source=plant([60001,60010][i%2],1061220000+100*m+i)
            cipher=encode(model,key,text);assert cipher==oracle.replay(model,key,text)
            out,call=solve(model,cipher,f'truth_{model}_{i}',key=key)
            assert out['keys']==[key] and out['plaintext']==text and oracle.replay(model,key,out['plaintext'])==cipher
            f=facts(cipher);assert f['doubles']==0 and f['copies']==18 and f['forks']==36 and f['lengths']==L
            truths.append(dict(model=model,case=i,characters=1027,reencrypted=1027,facts=f,call=call))
            if i==0:sample_cipher=cipher
        out,call=solve(model,sample_cipher,f'development_{model}')
        assert out['keys'];development.append(dict(model=model,call=call))
        prices.append(dict(model=model,one_worker_seconds=call['wall_seconds'],**two_worker_price(model,sample_cipher,model,out['keys'])))
    statuses=[dict(model=model,status='FAILED_CONTROL' if model=='FOLD4' else 'PASS',
       reason='Initial wrong-order fault uncaught; diagnostic repair does not restore admission.' if model=='FOLD4' else '12 complete sets,3 caught faults,4 full truths and full-domain price.') for model in read(R/'SELECTION1061.json')['kept']]
    write(R/'CONTROLS1061.json',dict(status='TWO_PASS_ONE_FAILED_CONTROL',models=statuses,reduced_sets=len(reduced),reduced=reduced,
       faults=faults,caught_faults=len(faults),supplied_truths=truths,truth_characters=sum(t['characters'] for t in truths),
       development=development,prices=prices,binary=pin(G/'engine'),source=pin(ROOT/'scripts/m82_1061_engine.cpp'),
       independence='Forward enumeration of every reduced source word and every canonical key through literal whole-deck arrays; production uses circular deck/inverse locations. Separate literal replay checks full truths and production finalizer. One executor,not human or OS blinding.'))
    write(R/'PILOT_FREEZE1061.json',dict(models=[s['model'] for s in statuses if s['status']=='PASS'],
       code=[pin(ROOT/p) for p in ['scripts/m82_1061_common.py','scripts/m82_1061_models.py','scripts/m82_1061_deck.py','scripts/m82_1061_engine.cpp','scripts/m82_1061_source.py','scripts/m82_1061_oracle.py','scripts/m82_1061_nulls.py','scripts/m82_1061_campaign.py','scripts/m82_1061_readability.py']],
       readability_card=pin(R/'READABILITY_CARD1061.json'),null_sources=[pin(ROOT/p) for p in ['scripts/cl1030_null_kernel.cpp','scripts/cl1030_null_detect.cpp']],
       binary=pin(G/'engine'),controls=pin(R/'CONTROLS1061.json'),sources=pin(R/'SOURCES1061.json'),books=[60001,60010],
       plants_per_model=4,nulls_per_model=4,source_seeds='1061300000+100*m+i',key_seeds='1061310000+100*m+i',null_seeds='1061320000+100*m+i',
       per_call_cap_seconds=60,workers=1,all_key_domain='KEY_CANONICAL1061,all canonical triples',framing=L,alphabet=ALPH,
       selection='Lexicographically first complete legal key; report every legal key/text. No score,crib,source offset or book identity reaches solver.',
       success='4/4 recoveries>=98%,every residual certified legal ciphertext-equivalent,all9 exact reencryption; unique plaintext requires exact.0null legal emissions.',
       source_law='SOURCE_FREEZE1061 unchanged. No source/key redraw; four fixed plants even if a diagnostic fails.',
       seal='All16 output packets across both admitted machines sealed before reopening any evaluator answer. Procedural same-executor separation,not OS-enforced.'))
    clock('stage2_complete',reduced_sets=len(reduced),caught_faults=len(faults),truths=len(truths),prices=prices)
    checkpoint('pass independent complete controls and freeze sealed recovery pilots')
if __name__=='__main__':main()
