"""Fixed synthetic correctness controls for the independent packed matcher."""
import json,random,time,unicodedata
from pathlib import Path
from screen import SourceIndex,find_offsets,direct_match,index_tape,operation,normalize

SEED=2026100611
CASES=300

def simulate(initial,values,phase):
    state=tuple(initial); out=[]
    for i,v in enumerate(values):
        for op in (v//25,(v//5)%5,v%5): state=operation(state,op)
        out.append(state[18 if (i+phase)%3==1 else 2])
    return tuple(out)

def run():
    rng=random.Random(SEED); checked=0
    for k in range(CASES):
        alpha='ABCDE'; text=''.join(rng.choice(alpha) for _ in range(rng.randint(5,50)))
        width=rng.randint(1,min(16,len(text))); labels=[rng.randrange(8) for _ in range(width)]
        index=SourceIndex(text); got=find_offsets(labels,index,cap=10000)
        expected=direct_match(labels,text)
        gm=[x['offset'] for x in got['matches']]
        if got['status']!='COMPLETE' or gm!=expected: raise AssertionError(f'offset mismatch case {k}')
        for row in got['matches']:
            if any(text[row['offset']+i]!=row['mapping'][lab] for i,lab in enumerate(labels)): raise AssertionError('bad returned map')
        checked+=1
    # Guaranteed exact pattern at the final legal offset, with both equality and inequality constraints.
    labels=[0,1,0,2,1,3,2,0,3,4,1,2,5]
    key={0:'A',1:'B',2:'C',3:'D',4:'E',5:'F'}; plant=''.join(key[x] for x in labels); source='ZYXWVUTSRQ'+plant
    got=find_offsets(labels,SourceIndex(source)); expected=direct_match(labels,source)
    if got['status']!='COMPLETE' or expected[-1]!=len(source)-len(labels) or [x['offset'] for x in got['matches']]!=expected: raise AssertionError('final offset planted case failed')
    if got['matches'][-1]['mapping']!={k:v for k,v in key.items() if k in labels}: raise AssertionError('planted injective map failed')
    cap=find_offsets([0],SourceIndex('AAAA'),cap=1)
    if cap['status']!='UNKNOWN_MATCH_CAP' or cap.get('match_count_at_least')!=2: raise AssertionError('match cap not UNKNOWN')
    try: normalize('no envelope','letters_only')
    except ValueError: pass
    else: raise AssertionError('invalid envelope accepted')
    sample='*** START OF THE PROJECT GUTENBERG EBOOK T ***\nA\u0308! b\tC\n*** END OF THE PROJECT GUTENBERG EBOOK T ***'
    if normalize(sample,'letters_only')!='ÄBC' or normalize(sample,'letters_collapsed_space')!='Ä B C': raise AssertionError('normalization case')
    # Direct-state/origin-index identity on independent arbitrary unique resets.
    trigrams=0
    alphabet='ABCDEFGHIJKLMNOPQRSTUVWXY'
    for _ in range(128):
        values=[rng.randrange(83) for _ in range(18)]
        initial=tuple(rng.sample(alphabet,25))
        for phase in range(3):
            indices=index_tape(values,phase); emitted=simulate(initial,values,phase)
            if emitted!=tuple(initial[i] for i in indices): raise AssertionError('state/index mismatch')
            trigrams+=len(values)
    return {'status':'PASS_INDEPENDENT_MATCHER_CONTROLS','seed':SEED,'direct_match_cases':checked,'final_offset':'PASS','cap_unknown':'PASS','normalization':'PASS','invalid_envelope':'REJECTED','direct_state_trigrams_checked':trigrams,'actual_or_corpus_access':False}

if __name__=='__main__':
    result=run();print(json.dumps(result));(Path(__file__).parent/'controls_result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
