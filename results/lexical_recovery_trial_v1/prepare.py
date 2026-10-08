"""Prepare fixed fresh lexical-selection controls. Truth is written separately and never imported by search."""
from collections import Counter
from datetime import datetime, timezone
import hashlib, importlib.util, json, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
FROZEN=ROOT/'results/lexical_selection_diagnostic_v1'
PLANT=ROOT/'results/recency_natural_plant_v1/recency_natural_plant_v1.py'
LENGTHS=[98,102,117,101,136,123,118,119]
SEEDS=[2026100811,2026100812,2026100813,2026100814]
FRACTIONS=[0.65,0.85]
REFS=[('EN','English','data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
      ('FI','Finnish','data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')]

def sha(b): return hashlib.sha256(b).hexdigest()
def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,ensure_ascii=False,sort_keys=True,indent=2); f.write('\n')
def main():
    spec=importlib.util.spec_from_file_location('plant',PLANT); plant=importlib.util.module_from_spec(spec); spec.loader.exec_module(plant)
    model_paths=[FROZEN/'run.py',FROZEN/'en_token_probabilities.json',FROZEN/'fi_token_probabilities.json']
    pins={str(p.relative_to(ROOT)).replace('\\','/'):sha(p.read_bytes()) for p in [Path(__file__),PLANT,*model_paths]}
    save('PREPARE_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,
       'protocol':{'case_order':['EN_065','EN_085','FI_065','FI_085'],'target_fractions':FRACTIONS,'seeds':SEEDS,
       'lengths':LENGTHS,'normalization':'Same pinned Gutenberg inner text, NFC uppercase, alphabet filtering as recency_natural_plant_v1.',
       'allocation_encoder':'Same 83-label capped Hamilton allocation and depth-one recency encoder; no resampling.',
       'training':'Existing frozen token probability artifacts and existing first-60%-character quadgram weights only.',
       'selection':'No known plaintext or true key in solver inputs; freeze all candidate selections before evaluation.'},
       'scope':'Fresh synthetic controls only; no Eye/private/raw/ninth/scratch data.'})
    cases=[]; truths=[]
    for lang_code,name,rel,expected,alphabet in REFS:
        raw=(ROOT/rel).read_bytes(); assert sha(raw)==expected
        normalized,norm=plant.normalize_pg(raw,alphabet)
        for frac in FRACTIONS:
            seed=SEEDS[len(cases)]; offset=int(frac*len(normalized)); target=normalized[offset:offset+sum(LENGTHS)]
            assert len(target)==914
            bodies=[]; at=0
            for n in LENGTHS: bodies.append(target[at:at+n]); at+=n
            counts=Counter(target); body_counts=[Counter(b) for b in bodies]
            present,minima,sizes=plant.allocate(counts,alphabet,body_counts)
            rng=random.Random(seed); labels=list(range(83)); rng.shuffle(labels)
            pools={}; key=[None]*83; at_label=0
            for c in present:
                pool=labels[at_label:at_label+sizes[c]]; at_label+=sizes[c]; pools[c]=pool
                for label in pool: key[label]=c
            assert at_label==83 and all(c is not None for c in key)
            cipher,_,used=plant.encode(bodies,present,sizes,pools,seed+100)
            assert len(used)==83 and [''.join(key[x] for x in b) for b in cipher]==bodies
            cid=f'{lang_code}_{int(frac*100):03d}'
            cases.append({'case_id':cid,'language':name,'alphabet':alphabet,'ciphertext_bodies':cipher,
                          'source_fraction':frac,'normalized_source_offset':offset,'lengths':LENGTHS})
            truths.append({'case_id':cid,'language':name,'plain_bodies':bodies,'key_label_to_plain_character':key,
                           'pool_sizes':{c:sizes[c] for c in present}})
    save('SOLVER_INPUT.json',{'schema':'lexical_recovery_trial_v1_solver_input','cases':cases})
    save('TRUTH_SEPARATE.json',{'schema':'lexical_recovery_trial_v1_truth_separate','cases':truths})
    save('PREPARE_RESULT.json',{'status':'PASS','fixture_sha256':sha((OUT/'SOLVER_INPUT.json').read_bytes()),
       'truth_sha256':sha((OUT/'TRUTH_SEPARATE.json').read_bytes()),'case_ids':[c['case_id'] for c in cases],
       'events_per_case':914,'all_83_labels_covered':True,'resampling':False,'source_pins':pins})
    print(json.dumps({'status':'PASS','cases':[{'case_id':c['case_id'],'cipher_sha256':sha(json.dumps(c['ciphertext_bodies'],separators=(',',':')).encode())} for c in cases]}))
if __name__=='__main__': main()
