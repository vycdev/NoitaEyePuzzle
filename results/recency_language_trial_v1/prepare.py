"""Freeze and prepare train-only weights for two isolated recovery controls."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import unicodedata

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
FIXTURE='results/recency_natural_plant_v1/recency_natural_plant_v1_SOLVER_INPUT.json'
FIXTURE_SHA='9af956e5397cad3e852121422a728ddf79d5f05a50160fab0149aca129e38801'
SOURCES=[('case_01','data/reference_texts/kalevala_english_pg5186.txt',
          'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017',
          'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
         ('case_02','data/reference_texts/kalevala_finnish_pg7000.txt',
          '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631',
          'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6')]


def sha(raw):return hashlib.sha256(raw).hexdigest()


def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def normalize(blob,alphabet):
    text=blob.decode('utf-8')
    begins=list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    ends=list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$',text,re.M))
    assert len(begins)==len(ends)==1 and begins[0].end()<ends[0].start()
    inner=text[begins[0].end():ends[0].start()]
    upper=unicodedata.normalize('NFC',unicodedata.normalize('NFC',inner).upper())
    return ''.join(c for c in upper if c in alphabet)


def main():
    assert sys.flags.optimize==0
    save('PREPARE_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
         'source_sha256':sha(Path(__file__).read_bytes()),'expected_reference_inputs':SOURCES,
         'sanitized_fixture':FIXTURE,'expected_fixture_sha256':FIXTURE_SHA,
         'recipe':'Gutenberg inner text; NFC uppercase; filter fixed alphabet. Train only first floor(3N/5) characters. Dense A^4 table weight log(count+1). No windows cross training boundary.',
         'trial_menu':{'seeds':{'case_01':[10061001,10061002,10061003],
                               'case_02':[10061101,10061102,10061103]},
                       'proposals_per_seed':50000,'global_dpll_nodes_per_seed':500000,
                       'wall_seconds_per_process':55,'optimized_bodies':8,
                       'selection':'Highest full-body language objective among completed legal runs; select before known-answer evaluation.',
                       'recovery_acceptance':'Exact full914text and all83observed key entries; no passing threshold lowered.'},
         'limits':'Synthetic natural-text recovery only; all cipher bodies are fitted, not withheld. No Eye corpus or ninth input.'})
    save('PREPARE_EXECUTION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat()})
    probe='*** START OF THE PROJECT GUTENBERG EBOOK TEST ***\nA e\u0308!\n*** END OF THE PROJECT GUTENBERG EBOOK TEST ***'
    assert normalize(probe.encode('utf-8'),'A\u00cb')=='A\u00cb'
    fixture_raw=(ROOT/FIXTURE).read_bytes()
    assert sha(fixture_raw)==FIXTURE_SHA
    fixture=json.loads(fixture_raw)
    assert set(fixture)=={'schema','cases'} and len(fixture['cases'])==2
    rows=[]
    for (case_id,path,expected,alphabet),case in zip(SOURCES,fixture['cases']):
        assert set(case)=={'case_id','alphabet','ciphertext_bodies'}
        assert case['case_id']==case_id and case['alphabet']==alphabet
        assert sum(map(len,case['ciphertext_bodies']))==914
        raw=(ROOT/path).read_bytes()
        assert sha(raw)==expected
        normalized=normalize(raw,alphabet)
        end=3*len(normalized)//5
        training=normalized[:end]
        a=len(alphabet); code={c:i for i,c in enumerate(alphabet)}
        indices=[code[c] for c in training]
        counts=Counter()
        for i in range(len(indices)-3):
            index=0
            for c in indices[i:i+4]:index=index*a+c
            counts[index]+=1
        weights=['0']*(a**4)
        for index,count in counts.items():weights[index]=format(math.log(count+1),'.17g')
        weight_path=OUT/(case_id+'.weights.txt')
        with weight_path.open('x',encoding='ascii',newline='\n') as f:f.write(' '.join(weights)+'\n')
        rows.append({'case_id':case_id,'alphabet':alphabet,'reference_path':path,
                     'reference_sha256':expected,'normalized_length':len(normalized),
                     'training_end_exclusive':end,'training_sha256':sha(training.encode('utf-8')),
                     'training_quad_windows':len(indices)-3,'observed_quad_types':len(counts),
                     'weights_file':weight_path.name,'weights_sha256':sha(weight_path.read_bytes()),
                     'weights_count':a**4,'cipher_events':914})
    save('MODELS.json',{'status':'PASS','cases':rows,'fixture_sha256':FIXTURE_SHA,
                       'training_only_first60percent':True,'target_known_answers_read':False})
    save('PREPARE_COMPLETION.json',{'utc':datetime.now(timezone.utc).isoformat(),
         'status':'PASS','models_sha256':sha((OUT/'MODELS.json').read_bytes())})
    print(json.dumps({'status':'PASS','cases':rows}))


if __name__=='__main__':main()
