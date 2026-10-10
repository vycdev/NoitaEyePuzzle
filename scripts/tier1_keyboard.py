"""Tier 1 A23: fixed QWERTY letter-row navigation, centre selects exact letters.

All nine messages are known. --run is required for actual/null evaluation.
No free key permutation, word fitting, autocorrect, or inferred starting keys.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata

ROOT=Path(__file__).resolve().parents[1]
REPOSITORY=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
HEADER=16
SEED=2026101023
INVALID_LOG=math.log(1e-9)
ALPHABET='abcdefghijklmnopqrstuvwxyz\u00e5\u00e4\u00f6'
LAYOUTS=dict(english=['qwertyuiop','asdfghjkl','zxcvbnm'],
             finnish=['qwertyuiop\u00e5','asdfghjkl\u00f6\u00e4','zxcvbnm'])
MOVES={1:(-1,0),2:(0,1),3:(1,0),4:(0,-1)}
SOURCES=[
    dict(title='Microsoft US keyboard diagram',
         url='https://learn.microsoft.com/en-us/globalization/keyboards/kbdus_7.html'),
    dict(title='Microsoft Finnish keyboard diagram',
         url='https://learn.microsoft.com/en-us/globalization/keyboards/kbdfi.html'),
    dict(title='Unicode CLDR43 English keyboard charts',
         url='https://unicode.org/cldr/charts/43/keyboards/layouts/en.html'),
    dict(title='Unicode CLDR43 Finnish keyboard charts',
         url='https://unicode.org/cldr/charts/43/keyboards/layouts/fi.html')]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',
                    encoding='utf-8',newline='\n')


def menu():
    return [dict(layout=name,start_key=key,boundary=boundary,
                 reading=reading,framing=framing)
            for name,rows in LAYOUTS.items()
            for row in rows for key in row
            for boundary in ['wrap','clamp']
            for reading in ['forward','reverse']
            for framing in ['canonical_body','physical_message','physical_rows']]


def protocol(nulls=199):
    return dict(
        id='A23',tier=1,
        hypothesis='Absolute cardinal eye directions navigate a fixed QWERTY letter grid, and centre eyes press the current key.',
        expected='One common layout/start/boundary/reading/frame setting produces exact selected-letter English or Finnish structure beyond whole-menu common-label controls.',
        sources=SOURCES,source_accessed='2026-10-10',
        source_scope='Official unshifted letter positions only; no source code executed or downloaded.',
        layouts=LAYOUTS,directions=MOVES,centre_select=0,
        start_rule='Every letter key is a fixed candidate. Within a candidate the same key starts every message and physical row fragment; no separately fitted message starts.',
        navigation_settings=len(menu()),corpus_candidates=2,
        letter_grid='Only three letter rows; ragged lengths English10/9/7 and Finnish11/11/7. Columns are zero-based letter indices within rows, aligned at their left edge. This is an exploratory row-grid projection, not a claim about physical stagger distances.',
        wrap_rule='Horizontal: column modulo current row length. Vertical: row modulo3, then column modulo destination row length. Update row/column together. No padding or nearest-key choice.',
        clamp_rule='Clamp destination row into0..2, then clamp column into0..destination-row-length-1. A vertical move into a shorter row may shift to its endpoint.',
        navigation_limit='Ragged wrap and clamp are lossy; opposite moves need not invert each other. Boundary attempts are recorded, not discarded or rescored.',
        selection_rule='Each centre emits one exact lowercase key label, including Finnish \u00e5/\u00e4/\u00f6 unchanged. No shift, punctuation, spaces, multitap, word segmentation or autocorrect.',
        excluded_prefix_canonical_labels=HEADER,
        header_rule='Suppress the first16 canonical trigrams per message. Canonical body uses remaining trigrams digits in order. Physical message concatenates remaining physical cells row-major. Physical rows split at original row ends and suppressed-cell gaps; no gap bridging within that framing.',
        reading_rule='Forward or reverse each entire declared frame before navigation. Both keyboard position and language context reset at frame boundaries.',
        no_press_rule='A nonempty movement frame with no centre produces one UNKNOWN_NOPRESS token, fixed log(1e-9), and one denominator unit. It remains in output/score. A wholly empty selected output is ineligible, never assigned score0.',
        penalty_preflight='Source-only English/Finnish corpus minimum log probability was checked before opening messages for this screen; fixed log(1e-9) is below both minima. No actual score influenced this choice.',
        constant_rule='A candidate selecting fewer than2 distinct letters is assigned fixed log(1e-9). Valid keys or a constant selected letter alone cannot be evidence.',
        primary='Maximum mean log likelihood over all660 navigation settings and2 corpus models. Denominator is selected characters plus UNKNOWN_NOPRESS frames. Starts use unigram; subsequent exact letters use conditional bigram. No-selection and constant candidates cannot win.',
        language_model='Exact named corpora, Unicode NFC lowercase; retain a-z and \u00e5\u00e4\u00f6, delete other characters. Fixed29-letter unigram and conditional bigram with add0.5 smoothing. No key fitting or nearest-word DP.',
        null='Uniform common permutation0..82 across all nine messages/settings. Convert each permuted label into three leading-zero base5 digits and reconstruct original physical coordinates; remove the same header cells and rerun the entire menu.',
        preserved='Canonical label equality/multiplicity, shared label structure, lengths/no adjacent repeats and physical geometry; orientation marginals need not match.',
        null_replicates=nulls,seed=SEED,
        p_rule='(1 + null full-menu maxima >= actual full-menu maximum)/(1 + nulls), with conservative1e-12 tie tolerance.',
        decision='SIGNAL if a nonempty/nonconstant actual winner has primary whole-menu p<=.01; NOTHING otherwise. UNCLEAR if the actual menu has no eligible output.',
        prior_check='Current exact root IDEAS and worktree map list A23 as planned but no completed literal-keyboard screen. A13 used the fixed3x3 numeric/telephone keypad and T9 or multi-tap; QWERTY direct exact-key selection is a distinct twist.',
        dependency='Python3.12 standard library only. Root music streams and owned keypad definitions were read; geometry is standalone with validation.',
        command='python scripts/tier1_keyboard.py --run --nulls '+str(nulls),
        limits=[
            'Finite literal letter-row menu, not a keyboard cipher-family exclusion.',
            'Letter-only row-index geometry omits physical stagger, punctuation, numeric and function keys.',
            'Ragged boundary moves are intentionally lossy; no claim of reversible navigation.',
            'No fitted layout, message-specific start, reading phase, free direction assignment, word solver, autocorrect or keyboard variants.',
            'Mean likelihood and one-token no-press penalty are cheap ranking heuristics, not a full encoder likelihood.',
            'All nine inputs are exposed; no blind or held-out test.',
            'Common-label null changes orientation counts and selected-character counts.'])


def frames(packet,relabel):
    physical,canonical,message_frames=[],[],[]
    for message in packet['messages'].values():
        rows=[[None]*len(row) for row in message['rows']]
        flat,occupied=[],set()
        for index,trigram in enumerate(message['trigrams']):
            assert index==trigram['index']
            assert trigram['value']==message['values'][index]
            assert trigram['digits']==[trigram['value']//25,trigram['value']//5%5,trigram['value']%5]
            value=relabel[trigram['value']]
            digits=[value//25,value//5%5,value%5]
            assert len(trigram['coordinates'])==3
            for (row,column),original,digit in zip(trigram['coordinates'],trigram['digits'],digits):
                assert message['rows'][row][column]==original
                assert (row,column) not in occupied
                occupied.add((row,column))
                if index>=HEADER:
                    rows[row][column]=digit
            if index>=HEADER:
                flat.extend(digits)
        assert len(occupied)==sum(map(len,message['rows']))
        canonical.append(flat)
        message_frames.append([digit for row in rows for digit in row if digit is not None])
        for row in rows:
            fragment=[]
            for digit in row:
                if digit is None:
                    if fragment:
                        physical.append(fragment)
                        fragment=[]
                else:
                    fragment.append(digit)
            if fragment:
                physical.append(fragment)
    return dict(canonical_body=canonical,physical_message=message_frames,physical_rows=physical)


def keyboard_tables(rows,boundary):
    positions=[(r,c) for r,row in enumerate(rows) for c in range(len(row))]
    indices={position:index for index,position in enumerate(positions)}
    characters=''.join(rows)
    transition=[]
    off_grid=[]
    for r,c in positions:
        target=[indices[r,c]]*5
        invalid=[0]*5
        for direction,(dr,dc) in MOVES.items():
            nr,nc=r+dr,c+dc
            outside=not(0<=nr<len(rows) and 0<=nc<len(rows[nr]))
            invalid[direction]=int(outside)
            if boundary=='wrap':
                nr%=len(rows)
                nc%=len(rows[nr])
            else:
                nr=min(max(nr,0),len(rows)-1)
                nc=min(max(nc,0),len(rows[nr])-1)
            target[direction]=indices[nr,nc]
        transition.append(target)
        off_grid.append(invalid)
    return dict(characters=characters,transition=transition,off_grid=off_grid,
                starts={c:i for i,c in enumerate(characters)})


def navigate(frame,table,start):
    state=table['starts'][start]
    selected=[]
    off_grid=0
    for direction in frame:
        if direction==0:
            selected.append(table['characters'][state])
        else:
            off_grid+=table['off_grid'][state][direction]
            state=table['transition'][state][direction]
    return ''.join(selected),off_grid


def language_model(text):
    clean=''.join(c for c in unicodedata.normalize('NFC',text.lower()) if c in ALPHABET)
    counts=Counter(clean)
    pairs=Counter(zip(clean,clean[1:]))
    outgoing=Counter(clean[:-1])
    half=.5*len(ALPHABET)
    unigram={c:math.log((counts[c]+.5)/(len(clean)+half)) for c in ALPHABET}
    bigram={(a,b):math.log((pairs[a,b]+.5)/(outgoing[a]+half))
            for a in ALPHABET for b in ALPHABET}
    return unigram,bigram,dict(letters=len(clean),alphabet=ALPHABET,
                              normalized_sha256=sha(clean.encode()),
                              minimum_model_log_probability=min([*unigram.values(),*bigram.values()]))


def frame_log_likelihood(selected,model):
    unigram,bigram,_=model
    if not selected:
        return INVALID_LOG
    return unigram[selected[0]]+sum(bigram[a,b] for a,b in zip(selected,selected[1:]))


def evaluate(packet,relabel,models,tables,keep=False):
    source=frames(packet,relabel)
    readings={(framing,reading):
              [list(reversed(frame)) if reading=='reverse' else frame for frame in seqs]
              for framing,seqs in source.items() for reading in ['forward','reverse']}
    best=(-float('inf'),None)
    results=[]
    cache={name:{} for name in models}
    eligible_settings=0
    for setting in menu():
        table=tables[setting['layout'],setting['boundary']]
        selected=[]
        off_grid=0
        for frame in readings[setting['framing'],setting['reading']]:
            output,invalid=navigate(frame,table,setting['start_key'])
            selected.append(output)
            off_grid+=invalid
        count=sum(map(len,selected))
        empty=sum(not s for s in selected)
        distinct=len(set(''.join(selected)))
        denominator=count+empty
        eligible=bool(count and distinct>=2)
        eligible_settings+=eligible
        detail=setting | dict(selected_characters=count,unknown_no_press_frames=empty,
                              denominator=denominator,distinct_selected_letters=distinct,
                              off_grid_move_attempts=off_grid,eligible=eligible)
        for name,model in models.items():
            score_sum=0.
            for output in selected:
                if output not in cache[name]:
                    cache[name][output]=frame_log_likelihood(output,model)
                score_sum+=cache[name][output]
            score=score_sum/denominator if eligible and denominator else INVALID_LOG
            item=detail | dict(corpus=name,mean_log_likelihood=score)
            if score>best[0]:
                best=(score,item | dict(preview_frames=[s if s else '<UNKNOWN_NOPRESS>' for s in selected[:8]]))
            if keep:
                results.append(item)
    return best,results,eligible_settings


def self_test():
    english=LAYOUTS['english']
    wrap=keyboard_tables(english,'wrap')
    clamp=keyboard_tables(english,'clamp')
    assert navigate([0,2,0,3,0],wrap,'q')[0]=='qws'
    assert navigate([3,0,1,0],wrap,'p')[0]=='aq'
    assert navigate([3,0,1,0],clamp,'p')[0]=='lo'
    assert navigate([4,0],wrap,'q')[0]=='p'
    assert navigate([4,0],clamp,'q')[0]=='q'
    assert navigate([1,0],wrap,'q')[0]=='z'
    assert navigate([1,0],clamp,'q')[0]=='q'
    assert navigate([2,3,4],wrap,'q')[0]==''
    finnish=keyboard_tables(LAYOUTS['finnish'],'clamp')
    assert navigate([0,3,0],finnish,'\u00e5')[0]=='\u00e5\u00e4'
    assert navigate([0,2,0],finnish,'\u00f6')[0]=='\u00f6\u00e4'
    model=language_model('qws qws \u00e4\u00f6\u00e5')
    assert frame_log_likelihood('',model)==INVALID_LOG
    assert abs(frame_log_likelihood('qw',model)-(model[0]['q']+model[1]['q','w']))<1e-12
    assert '\u00e4' in model[0] and len(model[0])==29
    assert len(menu())==660
    def fixture(digits):
        rows=[[0,0,0] for _ in range(16)]+[digits]
        values=[sum(d*5**(2-i) for i,d in enumerate(row)) for row in rows]
        trigrams=[dict(index=i,value=values[i],digits=row,
                       coordinates=[[i,j] for j in range(3)]) for i,row in enumerate(rows)]
        return dict(messages=dict(fixture=dict(rows=rows,values=values,trigrams=trigrams)))
    tables={(name,boundary):keyboard_tables(rows,boundary)
            for name,rows in LAYOUTS.items() for boundary in ['wrap','clamp']}
    no_press,_,eligible=evaluate(fixture([1,1,1]),list(range(83)),dict(synthetic=model),tables)
    assert eligible==0 and no_press[0]==INVALID_LOG
    assert no_press[1]['selected_characters']==0 and no_press[1]['unknown_no_press_frames']>0
    constant,_,eligible=evaluate(fixture([0,0,0]),list(range(83)),dict(synthetic=model),tables)
    assert eligible==0 and constant[0]==INVALID_LOG
    assert constant[1]['selected_characters']==3 and constant[1]['distinct_selected_letters']==1
    for name,rows in LAYOUTS.items():
        for boundary in ['wrap','clamp']:
            table=keyboard_tables(rows,boundary)
            assert len(table['characters'])==sum(map(len,rows))
            assert all(0<=x<len(table['characters']) for row in table['transition'] for x in row)
    return dict(ragged_rows=True,lossy_vertical_boundary_fixtures=True,
                exact_finnish_keys=True,no_press_penalty=True,
                direction_and_centre=True,all_transitions_valid=True,
                empty_menu_ineligible=True,constant_output_ineligible=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--nulls',type=int,default=199)
    parser.add_argument('--out',type=Path,default=Path('results/tier1_keyboard_20261010'))
    args=parser.parse_args()
    if args.self_test:
        print(json.dumps(self_test(),ensure_ascii=True))
        return
    if not args.run:
        print(json.dumps(protocol(args.nulls),indent=2,ensure_ascii=True))
        return
    if args.nulls<199:
        raise ValueError('at least199 matched nulls')
    started=time.monotonic()
    checks=self_test()
    path=ROOT/'data/derived/messages.json'
    raw=path.read_bytes()
    packet=json.loads(raw)
    assert packet['orientation_labels']==['center','up','right','down','left']
    assert set(v for m in packet['messages'].values() for v in m['values'])==set(range(83))
    corpus_paths=dict(english=ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
                      finnish=ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt')
    models={name:language_model(p.read_text('utf-8-sig')) for name,p in corpus_paths.items()}
    assert all(INVALID_LOG<=model[2]['minimum_model_log_probability'] for model in models.values())
    tables={(name,boundary):keyboard_tables(rows,boundary)
            for name,rows in LAYOUTS.items() for boundary in ['wrap','clamp']}
    identity=list(range(83))
    actual,settings,eligible=evaluate(packet,identity,models,tables,True)
    nulls=[]
    rng=random.Random(SEED)
    for trial in range(args.nulls):
        relabel=identity.copy()
        rng.shuffle(relabel)
        maximum,_,_=evaluate(packet,relabel,models,tables)
        nulls.append(maximum[0])
        if (trial+1)%25==0:
            print('A23 nulls %d/%d' % (trial+1,args.nulls),flush=True)
    exceed=sum(x>=actual[0]-1e-12 for x in nulls)
    p=(1+exceed)/(1+args.nulls)
    status=('UNCLEAR' if not eligible else 'SIGNAL' if p<=.01 else 'NOTHING')
    framed=frames(packet,identity)
    result=dict(id='A23',date='2026-10-10',tier=1,status=status,
                primary_maximum=actual[0],primary_max_null_p=p,
                primary_exceedances=exceed,primary_winner=actual[1],
                null_replicates=args.nulls,null_maximum=max(nulls),null_mean=sum(nulls)/args.nulls,
                navigation_settings=len(menu()),corpus_candidates=len(models),
                eligible_navigation_settings=eligible,
                retained_cells=sum(map(len,framed['canonical_body'])),
                framing_counts={name:len(seqs) for name,seqs in framed.items()},
                elapsed_seconds=time.monotonic()-started,self_tests=checks,
                limits=protocol(args.nulls)['limits'])
    out=ROOT/args.out
    generated=out/'generated'
    write_json(generated/'setting_scores.json',settings)
    write_json(generated/'null_maxima.json',dict(primary=nulls))
    manifest=[]
    for pth in [generated/'setting_scores.json',generated/'null_maxima.json']:
        data=pth.read_bytes()
        manifest.append(dict(path=pth.relative_to(out).as_posix(),bytes=len(data),sha256=sha(data)))
    prior=[REPOSITORY/'notes/IDEAS.md',ROOT/'data/research-map.json']
    definitions=[ROOT/'scripts/tier1_keypad.py',REPOSITORY/'scripts/tier1_music.py']
    inputs=dict(
        messages=dict(path='data/derived/messages.json',bytes=len(raw),sha256=sha(raw),
                      names=list(packet['messages']),all_nine_previously_exposed=True),
        corpora={name:dict(path=p.relative_to(ROOT).as_posix(),bytes=len(p.read_bytes()),
                           sha256=sha(p.read_bytes()),model=models[name][2])
                 for name,p in corpus_paths.items()},
        prior_sources=[dict(path=str(p),bytes=len(p.read_bytes()),sha256=sha(p.read_bytes())) for p in prior],
        helper_definitions=[dict(path=str(p),sha256=sha(p.read_bytes()),use='Read definitions only; standalone implementation, no import or main execution.') for p in definitions],
        script_sha256=sha(Path(__file__).read_bytes()),
        protocol=protocol(args.nulls),generated_manifest=manifest)
    write_json(out/'INPUTS.json',inputs)
    write_json(out/'RESULT.json',result)
    print(json.dumps(result,indent=2,ensure_ascii=True))


if __name__=='__main__':
    main()
