"""A06 relative-heading Morse and A07 fixed pulse/gap timing screens.

python scripts/tier1_relative_morse.py --run --nulls 199
Python standard library; one matched physical-reconstruction bank per null.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import time

ROOT=Path(__file__).resolve().parents[1]
MAIN=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT=ROOT/'results/tier1_relative_morse_20261010'
PRIOR=MAIN/'scripts/tier1_morse.py'
SEED=202610100806
ALLOWED=[ROOT/'data/derived/messages.json',ROOT/'data/research-map.json',MAIN/'notes/IDEAS.md',
         ROOT/'data/reference_texts/kalevala_english_pg5186.txt',ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt',
         PRIOR,MAIN/'results/tier1_morse_20261010/MENU.json',MAIN/'results/tier1_morse_20261010/INPUTS.json',
         MAIN/'results/tier1_morse_20261010/RESULT.json']
spec=importlib.util.spec_from_file_location('prior_morse_definitions',PRIOR)
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)  # Definitions only; no A01 execution or input access.


def receipt(path):
    raw=path.read_bytes()
    normalized=raw.decode('utf-8').replace('\r\n','\n').replace('\r','\n').encode('utf-8')
    return {'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
            'normalized_utf8_lf_sha256':hashlib.sha256(normalized).hexdigest()}


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def menu(screen):
    if screen=='A06':
        return [{'turn_dot_mask':mask,'centre_heading_rule':memory,'reading':reading,'framing':framing}
                for mask in range(1,15) for memory in ['keep','reset']
                for reading in ['forward','reverse'] for framing in ['rows','message']]
    return [{'pulse_class':polarity,'unit':unit,'quantization':quantization,'reading':reading,'framing':framing}
            for polarity in ['noncentre','centre'] for unit in [1,2,3] for quantization in ['exact','nearest']
            for reading in ['forward','reverse'] for framing in ['rows','message']]


def relative_frame(frame,mask,memory):
    prev=None
    code=[]
    output=[]
    had_heading=False
    omitted_initializers=0
    def flush():
        nonlocal code,had_heading
        if had_heading:
            output.append(base.MORSE.get(''.join(code),'?'))
        code=[]
        had_heading=False
    for direction in frame:
        if direction==0:
            flush()
            if memory=='reset':
                prev=None
            continue
        heading=direction-1
        had_heading=True
        if prev is None:
            omitted_initializers+=1
        else:
            turn=(heading-prev)%4
            code.append('.' if mask&(1<<turn) else '-')
        prev=heading
    flush()
    return ''.join(output),{'initializers':omitted_initializers}


def runs(bits):
    out=[]
    for bit in bits:
        if out and out[-1][0]==bit:
            out[-1]=(bit,out[-1][1]+1)
        else:
            out.append((bit,1))
    return out


def timing_frame(frame,polarity,unit,quantization):
    on=runs([int((d!=0) if polarity=='noncentre' else (d==0)) for d in frame])
    leading=trailing=0
    if on and on[0][0]==0:
        leading=on.pop(0)[1]
    if on and on[-1][0]==0:
        trailing=on.pop()[1]
    code=[]
    out=[]
    valid=0
    count=0
    timing_invalid=False
    for bit,length in on:
        nominal=[unit,3*unit] if bit else [unit,3*unit,7*unit]
        count+=1
        matches=length in nominal
        valid+=matches
        timing_invalid|=not matches
        if bit:
            # Thresholds are fixed midpoints of1/3 and1/3/7, never fitted.
            code.append('.' if length<2*unit else '-')
        else:
            if length>=2*unit:
                if code:
                    out.append(base.MORSE.get(''.join(code),'?'))
                    code=[]
                if length>=5*unit:
                    out.append(' ')
    if code:
        out.append(base.MORSE.get(''.join(code),'?'))
    text=''.join(out).strip()
    if quantization=='exact' and timing_invalid:
        # Reject the entire frame; no salvage of selected well-timed fragments.
        text='?'
    return text,{'duration_runs':count,'nominal_duration_runs':valid,'invalid_timing_frame':timing_invalid,
                 'leading_gap':leading,'trailing_gap':trailing}


def likelihood(decoded,unigram,bigram):
    # A01's exact token score. A07 word gaps reset context, like frame boundaries.
    words=[word for frame in decoded for word in frame.split(' ') if word]
    return base.likelihood(words,unigram,bigram)


def evaluate(messages,models,screen,keep=False):
    cached={(framing,reading):base.frames(messages,framing,reading)
            for framing in ['rows','message'] for reading in ['forward','reverse']}
    best=(-math.inf,None)
    syntax=(-math.inf,None)
    duration=(-math.inf,None)
    records=[]
    for setting in menu(screen):
        decoded=[]
        counters=Counter()
        frames=cached[setting['framing'],setting['reading']]
        for frame in frames:
            if screen=='A06':
                text,meta=relative_frame(frame,setting['turn_dot_mask'],setting['centre_heading_rule'])
            else:
                text,meta=timing_frame(frame,setting['pulse_class'],setting['unit'],setting['quantization'])
            decoded.append(text)
            counters.update(meta)
        n=sum(c!=' ' for frame in decoded for c in frame)
        valid=sum(c!='?' and c!=' ' for frame in decoded for c in frame)
        letters=sum(c in base.LETTERS for frame in decoded for c in frame)
        valid_fraction=valid/n if n else 0
        timing_fraction=counters['nominal_duration_runs']/counters['duration_runs'] if counters['duration_runs'] else 0
        detail={**setting,'tokens':n,'valid_tokens':valid,'letter_tokens':letters,'valid_fraction':valid_fraction,
                'nominal_duration_fraction':timing_fraction,'counters':dict(counters)}
        if valid_fraction>syntax[0]:
            syntax=(valid_fraction,detail)
        if timing_fraction>duration[0]:
            duration=(timing_fraction,detail)
        for corpus,(uni,bi,_) in models.items():
            score=likelihood(decoded,uni,bi)
            item={**detail,'corpus':corpus,'score':score}
            if score>best[0]:
                best=(score,{**item,'preview_frames':decoded[:12]})
            if keep:
                records.append(item)
    return best,syntax,duration,records


def parser_controls():
    # turn0/1/2/3 mask2 maps clockwise turns dot and the rest dash.
    assert relative_frame([1,2,1,0,2,3,4],2,'keep')[0]=='as'
    assert relative_frame([1,2,1,0,2,3,4],2,'reset')[0]=='ai'
    assert relative_frame([1,0,2],2,'reset')[0]=='??'
    # Exact standard timing: on1/off1/on3/off7/on1/off1/on1 -> A I.
    sequence=[1,0,1,1,1,0,0,0,0,0,0,0,1,0,1]
    assert timing_frame(sequence,'noncentre',1,'exact')[0]=='a i'
    assert timing_frame([1,1,0,1],'noncentre',1,'exact')[0]=='?'
    assert timing_frame([1,1,0,1],'noncentre',1,'nearest')[0]=='n'
    assert timing_frame([0,0]+sequence+[0,0],'noncentre',1,'exact')[0]=='a i'
    return {'relative_keep_control':'[up,right,up,centre,right,down,left] -> AS',
            'relative_reset_control':'Same sequence -> AI; singleton heading segments remain?',
            'timing_control':'on1/off1/on3/off7/on1/off1/on1 -> A I',
            'invalid_duration':'on2 causes entire exact frame?, nearest fixed midpoint parsesNEAREST N',
            'scope':'Literal parser controls, not independent or planted-key validation.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--nulls',type=int,default=199)
    args=parser.parse_args()
    if not args.run:
        print(json.dumps({'A06':menu('A06'),'A07':menu('A07')},indent=2));return
    if args.nulls<199:
        raise ValueError('At least199 matched nulls required.')
    started=time.perf_counter()
    controls=parser_controls()
    prior=json.loads(ALLOWED[-1].read_text(encoding='utf-8'))
    protocol={'date':'2026-10-10','tier':1,'ids':['A06','A07'],'source':receipt(Path(__file__)),
        'owned_paths':['scripts/tier1_relative_morse.py','results/tier1_relative_morse_20261010/**'],
        'input_allowlist':[receipt(p) for p in ALLOWED],
        'prior_scope':'A01 uses absolute directiondot/dash partitions, centreletter delimiters andfixedrows/message/forward/reverse frames. A06 uses previousheading differences; A07 runlengths change element/letter/word framing. No old turtle universalclosure test repeated.',
        'hypotheses':{'A06':'Modulo4 relative heading turns carry Morse with centres as letterseparators.',
                      'A07':'Centre/noncentre pulse andgap durations carry Morse timing.'},
        'expected':{'A06':'Relative turn decoding has language structure beyond matchednull and improves on the reported absolute A01 score.',
                    'A07':'A fixed nominal timing interpretation yields code/word/letter structure andlanguage beyond matchednull.'},
        'menus':{screen:menu(screen) for screen in ['A06','A07']},
        'mapping_counts':{'A06':112,'A07':48},'corpus_count':2,'nulls':args.nulls,'seed':SEED,
        'prefix_exclusion':16,'prefix_policy':'Same exact physical cells from first16canonical trigrams removed before traversal, preserving remainingroworder.',
        'A06_rule':'Firstnoncentre eye initializes heading but does not emit an element; every subsequent noncentre eye emits its modulo4 clockwise headingdifference through one fixed14-partition mask. Centre endsletter and either retains or resets heading. Singletoninitializingsegments emit?; none silently discarded.',
        'A07_rule':'Collapse centre/noncentre classes to pulse/gap runs with2polarities. Unitclock1/2/3. Exact policy rejects entireframe for any nonnominal pulse1u/3u orinternalgap1u/3u/7u. Nearest policy fixedthresholds2u and5u; tieslonger. Leading/trailing gaps arepadding, recorded andignored. EOF flushesfinalcode; wordgaps resetlanguagecontext.',
        'standard_source':{'url':'https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1677-1-200910-I!!PDF-E.pdf','standard':'ITU-R M.1677-1 (10/2009)','table_pdf_page':3,'timing_pdf_page':4,'facts':'Internationalletters/digits; pulse1/3 units, intraelement/letter/word gaps1/3/7units.'},
        'score':'Unchanged A01 ASCII26letter unigram/conditionalbigram add0.5 loglikelihood pertoken; digits/invalidcodes get log(1e-6) andcontext reset. Wordgaps are contextboundaries, not scoredsymbols. No new corpusnormalization/scorer fitting.',
        'null':'One shareduniform permutation0..82, reconstructed through originalphysicaltrigrams into rows, followed bysameprefixremoval andentiremenu.',
        'decision':'SIGNAL if the screenprimary fullmenu empiricalp<=.01. Syntax/timing andreported A01 scoregain are diagnostics, not separatepositive gates.',
        'all_nine_previously_exposed':True,'blind_claim':False,'reserved_access':False,
        'limits':['Finite declaredturn/duration menu, not familyexclusion ordecodedcontent.',
                  'No worddictionary/extendedletters/punctuation/prosigns/arbitrary optimizedmaps/clockfitting.',
                  'Commonlabel null preserves canonicalstructure but changes raworientationfrequencies.',
                  'A01 reportedscore comparison is descriptive: newtokenization changes thenumber/framing oftokens.',
                  'Exacttiming rejects anentireframedsequence; nearesttiming is anexplicit exploratory jitterhypothesis.'],
        'regenerate':f'python scripts/tier1_relative_morse.py --run --nulls {args.nulls}',
        'dependencies':'Python3.12 standardlibrary; A01 exact definitionfile listed asinput.'}
    write(OUT/'INPUTS.json',protocol)
    packet=json.loads(ALLOWED[0].read_text(encoding='utf-8'))
    models={language:base.language_model(path.read_text(encoding='utf-8'))
            for language,path in [('english',ALLOWED[3]),('finnish',ALLOWED[4])]}
    identity=list(range(83))
    assert base.reconstructed_rows(packet,identity,0)==[m['rows'] for m in packet['messages'].values()]
    actual=base.reconstructed_rows(packet,identity)
    target={screen:evaluate(actual,models,screen,True) for screen in ['A06','A07']}
    nulls={screen:{'primary':[],'syntax':[],'duration':[]} for screen in ['A06','A07']}
    rng=random.Random(SEED)
    for i in range(args.nulls):
        mapping=identity.copy();rng.shuffle(mapping)
        random_rows=base.reconstructed_rows(packet,mapping)
        for screen in ['A06','A07']:
            p,s,d,_=evaluate(random_rows,models,screen)
            for key,value in [('primary',p[0]),('syntax',s[0]),('duration',d[0])]:
                nulls[screen][key].append(value)
        if (i+1)%50==0:
            print('null',i+1,'elapsed',round(time.perf_counter()-started,1),flush=True)
    results={}
    for screen in ['A06','A07']:
        p,s,d,records=target[screen]
        ge=sum(value>=p[0]-1e-12 for value in nulls[screen]['primary'])
        pv=(1+ge)/(args.nulls+1)
        result={'status':'SIGNAL' if pv<=.01 else 'NOTHING','primary_maximum':p[0],
                'primary_max_null_p':pv,'null_primary_ge_count':ge,'primary_winner':p[1],
                'mapping_settings':len(menu(screen)),'corpus_settings':2,
                'syntax_maximum':s[0],'syntax_null_p':(1+sum(v>=s[0]-1e-12 for v in nulls[screen]['syntax']))/(args.nulls+1),
                'syntax_winner':s[1],'duration_maximum':d[0],
                'duration_null_p':(1+sum(v>=d[0]-1e-12 for v in nulls[screen]['duration']))/(args.nulls+1),
                'duration_winner':d[1], 'primary_null_mean':sum(nulls[screen]['primary'])/args.nulls,
                'reported_A01_absolute_score':prior['primary_maximum'],'gain_over_reported_A01_score':p[0]-prior['primary_maximum'],
                'target_records':records,'null_scores':nulls[screen]}
        results[screen]=result
        print(screen,result['status'],'p',pv,'ge',ge,'score',p[0],flush=True)
    write(OUT/'RESULT.json',{'date':'2026-10-10','tier':1,'results':results,'nulls':args.nulls,'seed':SEED,
        'source':protocol['source'],'models':{key:value[2] for key,value in models.items()},'controls':controls,
        'retained_physical_cells':sum(len(r) for rows in actual for r in rows),
        'elapsed_seconds':time.perf_counter()-started,'regenerate':protocol['regenerate'],'limits':protocol['limits']})


if __name__=='__main__':main()
