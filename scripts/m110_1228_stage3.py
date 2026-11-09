"""Once-only deterministic literal readings, with frozen natural keys."""
from m110_1228_root import *
from m110_1228_readability import features,independent_features
def freeze():
    setup();clock('stage3_freeze');ds=[d for d in designs() if d['route']=='c']
    trials=[]
    for d in ds:
        trials.append(dict(name=d['name'],mechanism=d['mechanism'],nearest=d['nearest_row'],orientation=0,
            natural_key=fixed_sigma(d),key_source='Published header lengths2,5,9,20,24; the49cell E1/W1mask; or the public nine body lengths, exactly as the specified recipe.',
            recipe_file=pin(ROOT/'scripts/m110_1228_models.py'),output_destination='generated/m110_1228/outputs/literal_'+d['name']+'_{Eye,parent0..7}.json',
            interpretation='Invert fixed naming and public atlas. Read floor(slot/3), with reserved81/82 mapped to space. Record every illegal residue/context; never use a fitted letter map or repair. Full1027ranks are scored, and complete physical validity is separate.',paid_bits=0))
    dump('LITERAL1228',dict(utc=utc(),trials=trials,packets=['Eye']+[f'parent{i}' for i in range(8)],calls=36,runner=pin(Path(__file__)),
        sources=pin(R/'PINS1228.json'),A27=pin(R/'A27V3_PRECHECK1228.json'),scorer=pin(ROOT/'scripts/m110_1228_readability.py'),
        output_meaning='Output destinations and deterministic reading rules are frozen before calls; output bytes cannot be known before running them.',
        candidate_rule='AnyA27v3accepted full reading is a candidate even when literal physical mismatches remain. Independently re-encrypt and quote its complete text plainly; a valid decode needs exact ciphertext agreement.',
        null_comparison='Score each literal Eye output against the same trial on all8parents; (1+#parent scores>=Eye)/9 is descriptive, not a newly selected acceptance threshold.',
        once_only=True))
    checkpoint('stage3 freeze four fixed natural-key literal trials')
def main():
    setup();start=clock('stage3_start');pushed('LITERAL1228');assert not (R/'LITERAL_RESULTS1228.json').exists(),'NO_REPEAT_LITERAL_COHORT'
    packets=load_packets();rows=[];controls=[];candidates=[]
    for di,d in enumerate(x for x in designs() if x['route']=='c'):
        # Supplied fixed-key controls are synthetic and never select a key.
        for j in range(2):
            rng=random.Random(1228669000+di*10+j);pt=[[rng.randrange(27) for _ in range(n)] for n in L];sig=fixed_sigma(d);ct=encode(d,0,sig,pt);got,bad=quotient_read(d,ct)
            assert got==pt and not bad and replay(d,0,sig,got)==ct
            controls.append(dict(name=d['name'],case=j,correct=1027,total=1027,independent_reencryption=True))
        rr=[]
        for name,ct in packets:
            clock('literal:'+d['name']+':'+name);disk('literal:'+name);tick=time.monotonic();pt,bad=quotient_read(d,ct);a=features(pt);b=independent_features(pt)
            assert all(abs(a[k]-b[k])<1e-7 for k in a)
            rc=replay(d,0,fixed_sigma(d),pt);mismatches=sum(x!=y for r,s in zip(ct,rc) for x,y in zip(r,s));assert mismatches==len(bad)
            p=G/f'outputs/literal_{d["name"]}_{name}.json';text=[''.join(ABC[a] for a in r) for r in pt]
            write(p,dict(plaintext_ranks=pt,text=text,features=a,illegal_sites=bad,reencryption_mismatches=mismatches))
            out=dict(packet=name,seconds=time.monotonic()-tick,score=a['score'],accepted_v3=a['accepted_v3'],features=a,illegal_sites=len(bad),reencrypts=mismatches==0,artifact=pin(p));rr.append(out)
            if a['accepted_v3']:
                candidates.append(dict(design=d['name'],packet=name,text=text,features=a,reencrypts=mismatches==0,mismatches=mismatches))
                print('A27_CANDIDATE',d['name'],name,'\n'+'\n'.join(text),flush=True)
        rank=(1+sum(x['score']>=rr[0]['score'] for x in rr[1:]))/9
        rows.append(dict(name=d['name'],packets=rr,Eye_parent_upper_rank=rank));print('LITERAL',d['name'],'Eye score',rr[0]['score'],'rank',rank,'accept',rr[0]['accepted_v3'],'illegal',rr[0]['illegal_sites'],flush=True)
    dump('LITERAL_RESULTS1228',dict(utc=utc(),rows=rows,controls=controls,total_calls=36,candidates=candidates,
        accepted=sum(x['accepted_v3'] for r in rows for x in r['packets']),valid=sum(x['reencrypts'] for r in rows for x in r['packets']),readable_Eye=any(x['packet']=='Eye' and x['reencrypts'] for x in candidates),seconds=clock('stage3_complete')-start))
    checkpoint('stage3 complete 36 literal readings and independent A27 replays')
if __name__=='__main__':globals()[sys.argv[1]]()
