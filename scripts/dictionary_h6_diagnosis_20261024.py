"""Synthetic-only diagnosis; never opens Eye ciphertext or changes old receipts."""
import json, math, time
from pathlib import Path
import dictionary_followup_20261024 as run
import dictionary_key_sweep as base
import dictionary_h6 as h6
from dictionary_cipher_core import np

def independent(text, models, language):
    a=b=30;s=0.
    for ch in text.upper():
        c=base.CHARS.index(ch);s+=models[language,a,b,c];a,b=b,c
    return s/max(1,len(text))

def diagnose():
    run.guard();start=run.utc();functions=h6.old();units=h6.units()
    words=h6.keys();assert len(words)==1258589 and len(set(words))==len(words)
    wf,wo=base.pack(words);flat,offset=h6.arrays();cases=[];compares=reencryptions=0
    for mode,key in [('spaced','AMBIDEXTROUSLY'),('unspaced',base.load('H6_UNSPACED_DECLARATION.json')['fresh_key'])]:
        run.guard();models=np.load(base.GEN/('ngrams.npy' if mode=='spaced' else 'h6_unspaced_ngrams.npy'))
        k=functions['key4'](key);original=h6.old
        h6.old=lambda:dict(encode=functions['encode'],key4=lambda ignored:k)
        try: messages=h6.synthetic()
        finally: h6.old=original
        wires,lens,positions,counts=h6.packet(messages)
        target,ok=h6.score(np.array(list(map(ord,key)),np.int64),wires,lens,positions,counts,flat,offset,models)
        assert ok
        before=time.time();tops,above,equal,supported=h6.screen(wf,wo,wires,lens,positions,counts,flat,offset,models,target)
        assert (above+1,equal)==((148347,1) if mode=='spaced' else (487,3))
        winner=words[max(tops)[1]];examples=[]
        # Independent original Python inverse enumeration and character scoring.
        # Compare both languages, all retained paths, every one of nine openings.
        for word in [key,winner,'NOITA','KOLMISILM\u00c4','BLACK_HOLE']:
            rk=functions['key4'](word);language_sums=[0.,0.];preview={}
            for i,name in enumerate(messages):
                wire=wires[i,:lens[i]].tolist();paths=functions['inverses'](wire,rk,cap=None)
                assert paths['total_paths']==int(counts[i])
                best=[(-1e100,None),(-1e100,None)]
                for path in paths['paths']:
                    text=''.join(units[p] for p in path['plain']).upper()
                    assert functions['encode'](path['plain'],rk)==wire
                    reencryptions+=1
                    for lang in range(2):
                        score=independent(text,models,lang)
                        port=h6.pathscore(np.array(wire,np.int64),np.array(rk,np.int64),path['mask'],positions[i],flat,offset,models,lang)
                        assert abs(score-port)<1e-12;compares+=1
                        if score>best[lang][0]:best[lang]=(score,text)
                for lang in range(2):language_sums[lang]+=best[lang][0]
                if i==0:preview=dict(best_english_text=best[0][1],best_finnish_text=best[1][1],inverse_paths=paths['total_paths'])
            score=max(language_sums)/9
            observed,_=h6.score(np.array(list(map(ord,word)),np.int64),wires,lens,positions,counts,flat,offset,models)
            assert abs(score-observed)<1e-12
            examples.append(dict(key=word,residues=rk,score=score,language_means=[x/9 for x in language_sums],first_opening=preview))
        cases.append(dict(training=mode,planted_key=key,rank=above+1,tied_score_keys=equal,supported_keys=supported,enumerated_keys=len(words),score=target,wall_seconds=time.time()-before,opening_inverse_path_counts=counts.tolist(),examples=examples,top_keys=[dict(key=words[i],score=s) for s,i in sorted(tops,reverse=True)[:10]]))
    crossed=[]
    for case in cases:
        run.guard();key=case['planted_key'];mode='unspaced' if case['training']=='spaced' else 'spaced'
        models=np.load(base.GEN/('ngrams.npy' if mode=='spaced' else 'h6_unspaced_ngrams.npy'))
        k=functions['key4'](key);original=h6.old
        h6.old=lambda:dict(encode=functions['encode'],key4=lambda ignored:k)
        try: messages=h6.synthetic()
        finally: h6.old=original
        wires,lens,positions,counts=h6.packet(messages)
        target,ok=h6.score(np.array(list(map(ord,key)),np.int64),wires,lens,positions,counts,flat,offset,models);assert ok
        _,above,equal,supported=h6.screen(wf,wo,wires,lens,positions,counts,flat,offset,models,target)
        crossed.append(dict(planted_key=key,training=mode,rank=above+1,tied_score_keys=equal,supported_keys=supported,score=target,Eye_reads=0,purpose='Same two existing plants and identical synthetic ciphertext; isolate normalization from the earlier simultaneous key change. No new plant, resampling or release credit.'))
    record=dict(started_utc=start,finished_utc=run.utc(),Eye_reads=0,gate_credit=0,original_key_gate_changed=False,full_dictionary_controls=cases,crossed_normalization_controls=crossed,independent_path_score_comparisons=compares,source_reencryptions=reencryptions,original_source_sha256=run.sha(base.ROOT/'scripts/tier1_h6_literal_syllables.py'),compiled_h6_sha256=run.sha(Path(h6.__file__)),table_sha256=run.sha(h6.TABLE),diagnosis='Both original ranks reproduce. Encoder, inverse branch enumeration, key residues and every independently rescored tested path agree. Original spaced model mismatches a syllable table without SPACE; the prior unspaced control still ranks486 incorrect dictionary spellings above the plant. Crossed controls isolate the normalization change without selecting new plants. The remaining failure is a language-ranking capability failure, not an encoder/inverse harness bug. Changing cipher units, key rule, reset, branch choices or selecting a friendlier plant is not authorized.',action='No further cipher/harness change is justified by this audit. Retain both failed controls; no H6 Eye sweep released.',script_sha256=run.sha(Path(__file__)))
    run.save('H6_DIAGNOSIS.json',record)
    print(json.dumps(record),flush=True)

if __name__=='__main__': diagnose()
