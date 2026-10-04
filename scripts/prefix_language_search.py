"""Calibrated unknown-text test of the four compatible 29-leaf grammars.

Letters-only English/Finnish, ordinary shared homophones, no COPY. Calibration
reads public references only. Actual mode requires the same passing calibration,
then creates a fresh STARTED record before reading the pinned first-eight input.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import subprocess

import homophonic_language_search as base

ROOT = Path(__file__).resolve().parents[1]
ESCAPES = ((0, 3), (1, 0), (1, 3), (4, 0))
SHAPES = ((144,150,171,150,196,181,172,177),
          (144,150,170,147,199,180,172,173),
          (141,149,170,147,201,180,175,174),
          (145,152,171,150,200,182,173,174))
INPUT = 'results/breadth_first_eight_v1.json'
INPUT_SHA = 'f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3'
SETTINGS = {'restarts':12, 'proposals':200000, 'temperature_start':20,
            'temperature_end':0.05, 'swap_probability':0.2,
            'cipher_labels':29, 'fit_bodies':6, 'optimizer_holdout_bodies':2,
            'normalization':'NFC uppercase allowed letters; remove spaces before split',
            'calibration_shapes':SHAPES, 'replicates_per_shape':1,
            'base_seed':850104, 'native_timeout_seconds':60}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def authorities(kernel):
    paths = [Path(__file__), Path(base.__file__),
             ROOT/'scripts/homophonic_source_screen.py',
             ROOT/'scripts/homophonic_anneal.cpp', kernel]
    return [{'path':str(p.resolve()), 'sha256':sha(p)} for p in paths]


def model(reference):
    language, spaced_alphabet, relpath, expected, length = reference
    blob = (ROOT/relpath).read_bytes()
    if hashlib.sha256(blob).hexdigest()!=expected or len(blob)!=length:
        raise ValueError('public reference identity changed')
    alphabet=spaced_alphabet[:-1]
    text,deletions=base.normalized(base.pg_body(blob.decode('utf-8')),spaced_alphabet)
    text=text.replace(' ','')
    weights,_,_,split=base.model_and_passages(text,alphabet)
    parts=(text[split['cut1']+4:split['cut2']],text[split['cut2']+4:])
    return {'language':language,'alphabet':alphabet,'weights':weights,
            'plant_partitions':parts,
            'reference':{'path':relpath,'sha256':expected},'split':split,'deletions':deletions}


def passages(m, lengths):
    plain=[]
    for part,part_lengths in zip(m['plant_partitions'],(lengths[:6],lengths[6:])):
        at=0
        for size in part_lengths:
            plain.append(part[at:at+size]); at+=size
        if at>len(part):
            raise ValueError('source partition shorter than fixed passages')
    return plain


def plant(plain, alphabet, seed):
    rng=random.Random(seed)
    counts=Counter(''.join(plain[:6]))
    chars=sorted(counts)
    if len(chars)>29 or not set(''.join(plain[6:]))<=set(chars):
        raise ValueError('fixed plant needs <=29 fitting characters and no unseen heldout character')
    sizes={c:1 for c in chars}
    while sum(sizes.values())<29:
        eligible=[c for c in chars if sizes[c]<counts[c]]
        if not eligible:
            raise ValueError('cannot cover all 29 planted labels')
        c=max(eligible,key=lambda c:(counts[c]/(sizes[c]+1),-ord(c)))
        sizes[c]+=1
    cards=list(range(29)); rng.shuffle(cards)
    key=[0]*83; pools={}; at=0
    for c in chars:
        pools[c]=cards[at:at+sizes[c]]; at+=sizes[c]
        for label in pools[c]:
            key[label]=alphabet.index(c)
    used=Counter(); bodies=[]
    for passage in plain:
        body=[]
        for c in passage:
            least=min(used[label] for label in pools[c])
            label=rng.choice([x for x in pools[c] if used[x]==least])
            body.append(label); used[label]+=1
        bodies.append(body)
    if set(c for b in bodies[:6] for c in b)!=set(range(29)):
        raise ValueError('plant failed declared fitting-label coverage')
    if [''.join(alphabet[key[c]] for c in b) for b in bodies]!=plain:
        raise ValueError('planted key does not decode full source text')
    return bodies,key,sizes


def shuffle(bodies,seed):
    rng=random.Random(seed); output=[]
    for b in bodies:
        out=list(b); rng.shuffle(out); output.append(out)
        if Counter(out)!=Counter(b):
            raise ValueError('shuffle changed counts')
    return output


def search(kernel, m, bodies, seed):
    alphabet=m['alphabet']; weights=m['weights']; size=len(alphabet)
    wire=f'HOMOPHONIC_ANNEAL_V1\n{size}\n{seed} 12 200000\n20 0.05 0.2\n'
    wire+=' '.join(format(w,'.17g') for w in weights)+'\n6 2\n'
    wire+='\n'.join(str(len(b))+' '+' '.join(map(str,b)) for b in bodies)+'\n'
    p=subprocess.run([str(kernel)],input=wire,text=True,capture_output=True,
                     check=True,timeout=SETTINGS['native_timeout_seconds'])
    found=json.loads(p.stdout); key=found['map']
    if len(key)!=83 or any(type(c) is not int or not 0<=c<size for c in key):
        raise ValueError('invalid full native map')
    base.check_snapshot(found,key,bodies[:6],weights,size,'train_')
    base.check_snapshot(found,key,bodies[6:],weights,size,'holdout_')
    if len(found['restart_results'])!=12:
        raise ValueError('missing restart results')
    for r in found['restart_results']:
        base.check_snapshot(r,r['map'],bodies[:6],weights,size,'train_')
    winner=max(found['restart_results'],key=lambda r:r['train_score'])
    if winner['map']!=key:
        raise ValueError('selection was not earliest highest fitting score')
    return found


def parse(body,escape):
    words=[(a,b) for a in range(5) for b in range(5) if (a,b)!=escape]
    words += [escape+(c,) for c in range(5)]
    ids={w:i for i,w in enumerate(words)}
    digits=[d for n in body for d in (n//25,(n//5)%5,n%5)][::-1]
    out=[]; at=0
    while at<len(digits):
        pair=tuple(digits[at:at+2]); at+=2
        word=pair
        if pair==escape:
            word+=tuple(digits[at:at+1]); at+=1
        if word not in ids:
            raise ValueError('incomplete prefix parse')
        out.append(ids[word])
    if at!=len(digits):
        raise ValueError('overrun in prefix parse')
    return out


def codec_controls():
    checked=0
    for escape in ((a,b) for a in range(5) for b in range(5)):
        words=[(a,b) for a in range(5) for b in range(5) if (a,b)!=escape]
        words += [escape+(c,) for c in range(5)]
        for label in range(29):
            # Three copies have a multiple-of-three digit length for both widths.
            stream=list(words[label])*3
            physical=stream[::-1]
            body=[25*physical[i]+5*physical[i+1]+physical[i+2]
                  for i in range(0,len(physical),3)]
            if parse(body,escape)!=[label]*3:
                raise ValueError('prefix whole-stream-reversal roundtrip failed')
            checked+=1
    return {'all_escapes':25,'all_leaf_repeated_word_roundtrips':checked}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--mode',choices=('calibrate','actual'),required=True)
    ap.add_argument('--kernel',type=Path,required=True)
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--calibration',type=Path)
    args=ap.parse_args(); kernel=args.kernel.resolve()
    identity=authorities(kernel)
    calibration=None
    if args.mode=='actual':
        if args.calibration is None:
            raise ValueError('passing calibration is required')
        calibration=json.loads(args.calibration.read_text(encoding='utf-8'))
        if calibration['status']!='RECOVERY_THRESHOLD_MET' or calibration['authorities']!=identity or calibration['settings']!=json.loads(json.dumps(SETTINGS)):
            raise ValueError('same-source, same-binary passing calibration required')
    args.output_dir.mkdir(parents=True,exist_ok=False)
    spec={'mode':args.mode,'settings':SETTINGS,'authorities':identity,
          'escapes':ESCAPES,'whole_digit_stream_reversed':True,'letters_only':True,
          'shared_mapping_across_bodies':True,'COPY':False,
          'winner_rule':'earliest highest fitting score within each configuration; holdout never selects',
          'input':INPUT if args.mode=='actual' else None,
          'input_sha256':INPUT_SHA if args.mode=='actual' else None,
          'calibration_sha256':sha(args.calibration) if calibration else None,
          'calibration_gate':'all 8 language/shape positives: >=95% holdout characters and >=95% fitting-observed key entries',
          'actual_gate':'A candidate requires coherent complete bodies and a frozen complete key/encoder; score alone is not evidence or a language identification.',
          'ninth_read':False,'first_eight_are_reused':True,
          'shuffle':'independent within-body permutation, exact counts, no adjacent-repeat restriction',
          'null_limit':'One shuffle per case is a sanity control; no global p-value or false-positive calibration is claimed.',
          'postselection_limit':'The four grammars were selected for parse compatibility using all eight reused bodies. Last two are only optimizer holdouts.',
          'plant_limitation':'Public-text capability control. Balanced29-label plant does not model physical83-label restriction or an Eye encoder.'}
    save(args.output_dir/'STARTED.json',spec)
    check=base.incremental_check(kernel)
    codec_check=codec_controls()
    rows=None
    if args.mode=='actual':
        blob=(ROOT/INPUT).read_bytes()
        if hashlib.sha256(blob).hexdigest()!=INPUT_SHA:
            raise ValueError('pinned input changed')
        rows=json.loads(blob)['body_rows']
        if len(rows)!=8 or sum(len(b) for _,b in rows)!=914:
            raise ValueError('unexpected first-eight shape')
    cases=[]
    try:
        for language_id,reference in enumerate(base.REFERENCES):
            m=model(reference)
            common={k:v for k,v in m.items() if k not in ('weights','plant_partitions')}
            common['split']=dict(common['split'])
            common['split'].pop('passages')
            jobs=[]
            if args.mode=='calibrate':
                for shape_id,lengths in enumerate(SHAPES):
                    seed=850104+1000*language_id+100*shape_id
                    plain=passages(m,lengths)
                    bodies,key,pools=plant(plain,m['alphabet'],seed)
                    jobs.append(({'shape_id':shape_id,'lengths':lengths,'seed':seed,'planted_key':key,
                                  'pool_sizes':pools,'plaintext':plain,
                                  'passages':[{'partition':'fit' if i<6 else 'holdout',
                                               'offset_in_partition':sum(lengths[:i]) if i<6 else sum(lengths[6:i]),
                                               'length':n} for i,n in enumerate(lengths)]},bodies,key))
            else:
                for escape_id,escape in enumerate(ESCAPES):
                    bodies=[parse(body,escape) for _,body in rows]
                    if tuple(map(len,bodies))!=SHAPES[escape_id]:
                        raise ValueError('parse lengths differ from independently verified grammar')
                    jobs.append(({'escape':escape,'seed':1850104+1000*language_id+100*escape_id,
                                  'body_names':[name for name,_ in rows]},bodies,None))
            for config,bodies,key in jobs:
                for control,cipher in (('positive' if key else 'actual',bodies),
                                       ('count_shuffle',shuffle(bodies,config['seed']+1000000))):
                    found=search(kernel,m,cipher,config['seed']+2000000)
                    assessment=base.recovery(cipher,config['plaintext'],key,found['map'],m['alphabet']) if control=='positive' else None
                    decoded=[''.join(m['alphabet'][found['map'][c]] for c in b) for b in cipher]
                    seen=set(c for b in cipher[:6] for c in b)
                    held=set(c for b in cipher[6:] for c in b)
                    case={**common,**config,'control':control,'ciphertext':cipher,
                          'native':found,'recovery':assessment,'decoded':decoded,
                          'fitting_labels':sorted(seen),'holdout_only_labels':sorted(held-seen)}
                    save(args.output_dir/f'case_{len(cases):02d}.json',case)
                    cases.append(case)
                    print(json.dumps({'event':'case_complete','mode':args.mode,'language':m['language'],
                        'configuration':config.get('shape_id',config.get('escape')),'control':control,
                        'accuracy':assessment['holdout_character_accuracy'] if assessment else None}),flush=True)
    except subprocess.TimeoutExpired:
        save(args.output_dir/'result.json',{'status':'UNKNOWN_TIMEOUT','completed_cases':len(cases),
             'settings':SETTINGS,'authorities':identity,'cases':cases,'scope':spec})
        print('UNKNOWN_TIMEOUT',flush=True)
        return
    positives=[c for c in cases if c['control']=='positive']
    passing=[c for c in positives if c['recovery']['holdout_character_accuracy']>=.95
             and c['recovery']['fit_observed_label_key_accuracy']>=.95]
    status=('RECOVERY_THRESHOLD_MET' if len(positives)==len(passing)==8 else 'RECOVERY_THRESHOLD_NOT_MET') if args.mode=='calibrate' else 'COMPLETE_REQUIRES_PLAINTEXT_REVIEW'
    result={'status':status,'settings':SETTINGS,'authorities':identity,'scope':spec,
            'incremental_control':check,'codec_control':codec_check,
            'positive_cases':len(positives),'passing_cases':len(passing),
            'cases':cases,'plaintext_solution_claimed':False}
    save(args.output_dir/'result.json',result)
    print(json.dumps({'status':status,'cases':len(cases),'passing':len(passing)}),flush=True)


if __name__=='__main__':
    main()
